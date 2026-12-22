# coding: utf-8
# Copyright (c) 2016, 2026, Oracle and/or its affiliates.
#
# This software is dual-licensed to you under the Universal Permissive License
# (UPL) 1.0 as shown at https://oss.oracle.com/licenses/upl and Apache License
# 2.0 as shown at http://www.apache.org/licenses/LICENSE-2.0. You may choose
# either license.
#
# If you elect to accept the software under the Apache License, Version 2.0,
# the following applies:
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import json
from unittest.mock import Mock

import pytest
import requests
from click.testing import CliRunner

from oci_cli import cli_util, dynamic_loader
from oci_cli.cli_root import cli


dynamic_loader.load_service('dif')


COMMANDS = {
    'create': ('create_stack', 'create_stack_details'),
    'add': ('add_service', 'add_service_details'),
    'update': ('update_stack', 'update_stack_details'),
    'deploy-artifacts': ('deploy_artifacts', 'deploy_artifacts_details')
}
NEW_SERVICES = ['CACHE', 'POSTGRESQL', 'MANAGEDKAFKA', 'DATAINTEGRATION', 'ENTERPRISEAI', 'OPENSEARCH']
COMPLEX_PARAMS = {
    'create': ['cache', 'postgresql', 'managedkafka', 'dataintegration', 'enterpriseai', 'opensearch'],
    'add': ['cache', 'postgresql', 'managedkafka', 'dataintegration', 'enterpriseai', 'opensearch'],
    'update': ['cache', 'postgresql', 'managedkafka', 'enterpriseai', 'opensearch', 'oke', 'omk'],
    'deploy-artifacts': ['postgresql', 'managedkafka', 'dataintegration', 'enterpriseai', 'aidataplatform']
}


@pytest.fixture(autouse=True)
def no_http(monkeypatch):
    def reject_request(*args, **kwargs):
        raise AssertionError('Unit tests must not make HTTP requests')

    monkeypatch.setattr(requests.sessions.Session, 'request', reject_request)


@pytest.fixture
def client(monkeypatch):
    result = Mock()
    monkeypatch.setattr(cli_util, 'build_client', lambda *args, **kwargs: result)
    monkeypatch.setattr(cli_util, 'render_response', lambda *args, **kwargs: None)
    return result


def command_args(command):
    args = ['dif', 'stack', command]
    if command == 'create':
        args.extend(['--compartment-id', 'test-compartment', '--display-name', 'test-stack'])
    else:
        args.extend(['--stack-id', 'test-stack'])
    return args


@pytest.mark.parametrize('command', COMMANDS)
@pytest.mark.parametrize('service', NEW_SERVICES)
def test_new_service_choices(command, service, client):
    args = command_args(command) + ['--services', service, '--stack-templates', 'DATALAKE']
    if command == 'update':
        args.append('--force')
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 0, result.output
    operation, body_name = COMMANDS[command]
    body = getattr(client, operation).call_args[1][body_name]
    assert list(body['services']) == [service]


@pytest.mark.parametrize('command', COMMANDS)
def test_repeated_services_and_templates(command, client):
    args = command_args(command) + [
        '--services', 'CACHE', '--services', 'POSTGRESQL',
        '--stack-templates', 'DATALAKE', '--stack-templates', 'DEVOPSTOOLKIT'
    ]
    if command == 'update':
        args.append('--force')
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 0, result.output
    operation, body_name = COMMANDS[command]
    body = getattr(client, operation).call_args[1][body_name]
    assert list(body['services']) == ['CACHE', 'POSTGRESQL']
    assert list(body['stackTemplates']) == ['DATALAKE', 'DEVOPSTOOLKIT']


@pytest.mark.parametrize('service', ['AIDATAPLATFORM', 'OMK', 'OKE'])
def test_existing_update_service_choices(service, client):
    result = CliRunner().invoke(cli, command_args('update') + ['--services', service, '--force'])
    assert result.exit_code == 0, result.output
    assert list(client.update_stack.call_args[1]['update_stack_details']['services']) == [service]


@pytest.mark.parametrize('command,param', [
    (command, param) for command, params in COMPLEX_PARAMS.items() for param in params
])
def test_generate_param_json_input(command, param):
    result = CliRunner().invoke(cli, ['dif', 'stack', command, '--generate-param-json-input', param])
    assert result.exit_code == 0, result.output
    skeleton = json.loads(result.output)
    assert isinstance(skeleton, list)
    assert isinstance(skeleton[0], dict)
    expected_key = 'clusters' if param == 'cache' else 'instanceId'
    assert expected_key in skeleton[0]


@pytest.mark.parametrize('command', COMMANDS)
def test_generate_full_command_json_input(command):
    result = CliRunner().invoke(cli, ['dif', 'stack', command, '--generate-full-command-json-input'])
    assert result.exit_code == 0, result.output
    skeleton = json.loads(result.output)
    for param in COMPLEX_PARAMS[command]:
        assert param in skeleton


def test_retry_stack(client):
    result = CliRunner().invoke(cli, [
        'dif', 'stack', 'retry', '--stack-id', 'test-stack', '--if-match', 'test-etag'
    ])
    assert result.exit_code == 0, result.output
    assert client.retry_stack.call_args[1]['stack_id'] == 'test-stack'
    assert client.retry_stack.call_args[1]['if_match'] == 'test-etag'


@pytest.mark.parametrize('command', ['create', 'add', 'update'])
def test_cache_and_postgresql_body_forwarding(command, client):
    cache = [{'clusters': [{'instanceId': 'cache-one'}]}]
    postgresql = [{'instanceId': 'pg-one'}]
    args = command_args(command) + [
        '--services', 'CACHE', '--services', 'POSTGRESQL',
        '--stack-templates', 'DATALAKE',
        '--cache', json.dumps(cache), '--postgresql', json.dumps(postgresql)
    ]
    if command == 'update':
        args.append('--force')
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 0, result.output
    operation, body_name = COMMANDS[command]
    body = getattr(client, operation).call_args[1][body_name]
    assert body['cache'] == cache
    assert body['postgresql'] == postgresql


def test_postgresql_artifact_body_forwarding(client):
    artifacts = [{'instanceId': 'pg-one', 'artifactObjectStoragePath': 'bucket/artifacts.zip'}]
    result = CliRunner().invoke(cli, command_args('deploy-artifacts') + [
        '--services', 'POSTGRESQL', '--stack-templates', 'DATALAKE',
        '--postgresql', json.dumps(artifacts)
    ])
    assert result.exit_code == 0, result.output
    assert client.deploy_artifacts.call_args[1]['deploy_artifacts_details']['postgresql'] == artifacts
