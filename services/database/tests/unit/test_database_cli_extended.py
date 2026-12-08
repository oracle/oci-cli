# coding: utf-8
# Copyright (c) 2016, 2021, Oracle and/or its affiliates.  All rights reserved.
# This software is dual-licensed to you under the Universal Permissive License (UPL) 1.0 as shown at https://oss.oracle.com/licenses/upl or Apache License 2.0 as shown at http://www.apache.org/licenses/LICENSE-2.0. You may choose either license.

import json
import unittest
from unittest.mock import Mock, patch

import oci
import pytest

from tests import util


class TestDatabase(unittest.TestCase):
    def setUp(self):
        pass

    def test_update_database(self):
        result = util.invoke_command(['db', 'database', 'update', '--backup-destination'])
        assert 'backup-destination' in result.output
        result = util.invoke_command(['db', 'database', 'update', '--backup-destination', 'dummy'])
        assert 'Error: Missing option(s)' in result.output
        assert 'database-id' in result.output


@pytest.mark.parametrize('resource', ['cloud-vm-cluster', 'vm-cluster'])
@pytest.mark.parametrize('action', ['PRECHECK', 'ROLLING_APPLY'])
def test_custom_gi_image_uses_update_details_api_field(resource, action):
    config = {
        'region': 'us-phoenix-1',
        'user': 'ocid1.user.oc1..test',
        'tenancy': 'ocid1.tenancy.oc1..test',
        'fingerprint': ':'.join(['00'] * 16),
        'key_file': 'unused',
    }
    client = oci.database.DatabaseClient(config, signer=Mock(), service_endpoint='https://database.example.invalid')
    response = oci.Response(200, {}, {}, None)
    image_id = 'ocid1.databasesoftwareimage.oc1.phx.test'
    with patch('oci_cli.cli_util.build_client', return_value=client), \
            patch.object(client.base_client, 'request', return_value=response) as request:
        result = util.invoke_command([
            'db', resource, 'update', '--' + resource + '-id', 'test-cluster', '--force',
            '--update-action', action, '--gi-image-id', image_id,
        ])

    assert result.exit_code == 0, result.output
    request.assert_called_once()
    body = json.loads(request.call_args[0][0].body)
    assert body['updateDetails'] == {'updateAction': action, 'giSoftwareImageId': image_id}
