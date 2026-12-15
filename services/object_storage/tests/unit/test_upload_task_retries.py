# Copyright (c) 2026, Oracle and/or its affiliates. All rights reserved.
# This software is dual-licensed to you under the Universal Permissive License (UPL) 1.0 as shown at https://oss.oracle.com/licenses/upl or Apache License 2.0 as shown at http://www.apache.org/licenses/LICENSE-2.0. You may choose either license.

from collections import Counter
import io
from multiprocessing.dummy import Pool
import socket
from types import SimpleNamespace
from unittest import mock

import oci
import pytest

from services.object_storage.src.oci_cli_object_storage.object_storage_transfer_manager.multipart_upload_tasks import MultipartUploadProcessorTask
from services.object_storage.src.oci_cli_object_storage.object_storage_transfer_manager.transfer_manager_config import TransferManagerConfig
from services.object_storage.src.oci_cli_object_storage.object_storage_transfer_manager.upload_empty_object_task import SingleEmptyObjectUploadTask
from services.object_storage.src.oci_cli_object_storage.object_storage_transfer_manager.upload_tasks import SimpleSingleUploadTask


def retry_strategy(attempts):
    return oci.retry.RetryStrategyBuilder().add_max_attempts(attempts).get_retry_strategy()


@pytest.fixture(autouse=True)
def offline_retries(monkeypatch):
    # Skip only retry backoff, not sleeps in unrelated SDK background threads.
    for strategy in vars(oci.retry.retry).values():
        if isinstance(strategy, type) and issubclass(strategy, oci.retry.retry.ExponentialBackoffRetryStrategyBase):
            monkeypatch.setattr(strategy, 'do_sleep', lambda self, *args: None)
    monkeypatch.setattr(oci.base_client, 'get_preferred_custom_cert_refresh_interval', lambda: 0, raising=False)

    def forbid_network(*args, **kwargs):
        raise AssertionError('Unit tests must not access the network')

    monkeypatch.setattr(socket.socket, 'connect', forbid_network)


@pytest.fixture
def client_factory(monkeypatch):
    clients = []

    def create(strategy, handler):
        client = oci.object_storage.ObjectStorageClient(
            {'region': 'us-ashburn-1'},
            signer=mock.Mock(spec=oci.auth.signers.SecurityTokenSigner),
            service_endpoint='https://objectstorage.example.invalid',
            retry_strategy=strategy)
        clients.append(client)

        # Preserve this name so SDK retry handling exercises file-body rewinding.
        def call_api(**kwargs):
            return handler(**kwargs)

        monkeypatch.setattr(client.base_client, 'call_api', call_api)
        return client

    yield create
    for client in clients:
        client.base_client.session.close()


def service_error(status=503):
    return oci.exceptions.ServiceError(status, 'InternalServerError' if status == 503 else 'InvalidParameter', {}, 'simulated failure')


def response(data=None):
    return oci.response.Response(200, {'etag': 'etag', 'opc-content-md5': 'checksum'}, data, None)


def multipart_task(client, file_path, pool, attempts, progress):
    kwargs = {'multipart_part_completion_callback': progress} if progress else {}
    return MultipartUploadProcessorTask(
        client, 'namespace', 'bucket', 'object', str(file_path), None, pool,
        part_size=32, verify_checksum=False, max_retries=attempts, **kwargs)


@pytest.mark.parametrize('with_progress', [False, True])
@pytest.mark.parametrize('attempts', [1, 2, 5])
def test_each_of_ten_parts_has_an_independent_retry_budget(tmp_path, client_factory, with_progress, attempts):
    parts = [bytes([number]) * 32 for number in range(10)]
    file_path = tmp_path / 'ten-parts.bin'
    file_path.write_bytes(b''.join(parts))
    counts = Counter()
    commits = []
    progress = mock.Mock() if with_progress else None

    def handler(**kwargs):
        operation = kwargs['operation_name']
        if operation == 'create_multipart_upload':
            return response(SimpleNamespace(upload_id='upload'))
        if operation == 'upload_part':
            number = kwargs['query_params']['uploadPartNum']
            counts[number] += 1
            # Consume the body before failing. A retry must resend this part.
            assert bytes(kwargs['body'].read(32)) == parts[number - 1]
            assert not kwargs['body'].read(32)
            if counts[number] < attempts:
                raise service_error()
            return response()
        assert operation == 'commit_multipart_upload'
        commits.append(kwargs['body'])
        return response()

    strategy = retry_strategy(attempts)
    client = client_factory(strategy, handler)
    with Pool(3) as pool:
        multipart_task(client, file_path, pool, attempts, progress).do_work_hook()

    assert counts == {number: attempts for number in range(1, 11)}
    assert len(commits) == 1
    assert len(commits[0].parts_to_commit) == 10
    assert client.retry_strategy is strategy
    if progress:
        assert progress.call_count == 10
        progress.assert_has_calls([mock.call(32)] * 10)


@pytest.mark.parametrize('with_progress', [False, True])
@pytest.mark.parametrize('mode,expected', [('disabled', 1), ('custom', 5), ('default', 60)])
def test_failed_part_stops_at_its_limit(tmp_path, client_factory, with_progress, mode, expected):
    file_path = tmp_path / 'part.bin'
    file_path.write_bytes(b'part')
    counts = Counter()
    strategy = (oci.retry.NoneRetryStrategy() if mode == 'disabled' else
                retry_strategy(5) if mode == 'custom' else oci.retry.DEFAULT_RETRY_STRATEGY)
    attempts = 5 if mode == 'custom' else TransferManagerConfig.DEFAULT_MULTIPART_MAX_RETRIES
    progress = mock.Mock() if with_progress else None

    def handler(**kwargs):
        operation = kwargs['operation_name']
        counts[operation] += 1
        if operation == 'create_multipart_upload':
            return response(SimpleNamespace(upload_id='upload'))
        assert operation == 'upload_part'
        raise service_error()

    client = client_factory(strategy, handler)
    with Pool(1) as pool, pytest.raises(oci.exceptions.ServiceError):
        multipart_task(client, file_path, pool, attempts, progress).do_work_hook()
    assert counts['upload_part'] == expected
    assert counts['commit_multipart_upload'] == 0
    assert client.retry_strategy is strategy
    if progress:
        progress.assert_not_called()


@pytest.mark.parametrize('operation', ['create_multipart_upload', 'upload_part', 'commit_multipart_upload'])
@pytest.mark.parametrize('disabled', [False, True])
def test_nonretryable_errors_stop_immediately(tmp_path, client_factory, operation, disabled):
    file_path = tmp_path / 'part.bin'
    file_path.write_bytes(b'part')
    counts = Counter()

    def handler(**kwargs):
        current = kwargs['operation_name']
        counts[current] += 1
        if current == operation:
            raise service_error(400)
        return response(SimpleNamespace(upload_id='upload'))

    client = client_factory(oci.retry.NoneRetryStrategy() if disabled else retry_strategy(5), handler)
    with Pool(1) as pool, pytest.raises(oci.exceptions.ServiceError):
        multipart_task(client, file_path, pool, 5, None).do_work_hook()
    assert counts[operation] == 1


@pytest.mark.parametrize('operation', ['create_multipart_upload', 'commit_multipart_upload'])
@pytest.mark.parametrize('disabled,expected', [(False, 3), (True, 1)])
def test_create_and_commit_keep_client_retry_policy(tmp_path, client_factory, operation, disabled, expected):
    file_path = tmp_path / 'part.bin'
    file_path.write_bytes(b'part')
    counts = Counter()

    def handler(**kwargs):
        current = kwargs['operation_name']
        counts[current] += 1
        if current == operation:
            raise service_error()
        return response(SimpleNamespace(upload_id='upload'))

    strategy = oci.retry.NoneRetryStrategy() if disabled else retry_strategy(3)
    client = client_factory(strategy, handler)
    with Pool(1) as pool, pytest.raises(oci.exceptions.ServiceError):
        multipart_task(client, file_path, pool, 5, None).do_work_hook()
    assert counts[operation] == expected
    assert client.retry_strategy is strategy


@pytest.mark.parametrize('empty', [False, True])
@pytest.mark.parametrize('mode,expected', [('disabled', 1), ('custom', 3), ('default', 8)])
def test_single_and_empty_uploads_honor_client_retry_policy(tmp_path, client_factory, empty, mode, expected):
    counts = Counter()

    def handler(**kwargs):
        operation = kwargs['operation_name']
        counts[operation] += 1
        if operation == 'put_object':
            raise service_error()
        return response(SimpleNamespace(upload_id='upload'))

    strategy = (oci.retry.NoneRetryStrategy() if mode == 'disabled' else
                retry_strategy(3) if mode == 'custom' else oci.retry.DEFAULT_RETRY_STRATEGY)
    client = client_factory(strategy, handler)
    if empty:
        task = SingleEmptyObjectUploadTask(client, 'namespace', 'bucket', 'object', io.StringIO(), None, False)
    else:
        file_path = tmp_path / 'small.txt'
        file_path.write_bytes(b'small')
        task = SimpleSingleUploadTask(client, 'namespace', 'bucket', 'object', str(file_path), None, False)
    with pytest.raises(oci.exceptions.ServiceError):
        task.do_work_hook()
    assert counts['put_object'] == expected
