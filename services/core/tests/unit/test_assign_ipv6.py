# coding: utf-8
# Copyright (c) 2026, Oracle and/or its affiliates. All rights reserved.
# This software is dual-licensed to you under the Universal Permissive License (UPL) 1.0 as shown at https://oss.oracle.com/licenses/upl or Apache License 2.0 as shown at http://www.apache.org/licenses/LICENSE-2.0. You may choose either license.

import unittest
from types import SimpleNamespace
from unittest.mock import ANY, Mock, patch

from click.testing import CliRunner
from oci_cli import cli_util
from services.core.src.oci_cli_virtual_network import virtualnetwork_cli_extended


class TestAssignIpv6(unittest.TestCase):
    vnic_id = 'target-vnic'
    subnet_id = 'target-subnet'
    ip_address = '2001:db8::1001'
    ipv6_id = 'assigned-ipv6'

    def setUp(self):
        self.client = Mock()
        self.client.get_vnic.return_value = SimpleNamespace(data=SimpleNamespace(subnet_id=self.subnet_id))
        self.client.list_ipv6s.return_value = SimpleNamespace(data=[])
        assigned_ipv6 = SimpleNamespace(data=SimpleNamespace(id=self.ipv6_id))
        self.client.create_ipv6.return_value = assigned_ipv6
        self.client.update_ipv6.return_value = assigned_ipv6
        build_client_patch = patch.object(cli_util, 'build_client', return_value=self.client)
        self.build_client = build_client_patch.start()
        self.addCleanup(build_client_patch.stop)
        render_response_patch = patch.object(cli_util, 'render_response')
        self.render_response = render_response_patch.start()
        self.addCleanup(render_response_patch.stop)

    def invoke(self, extra_args=None):
        return CliRunner().invoke(
            virtualnetwork_cli_extended.assign_ipv6,
            ['--vnic-id', self.vnic_id, '--ip-address', self.ip_address] + (extra_args or []),
            obj={
                'debug': True,
                'generate_full_command_json_input': False,
                'generate_param_json_input': None,
                'default_values_from_file': {},
                'parameter_aliases': {},
            },
        )

    def assert_success(self, result):
        self.assertEqual(result.exit_code, 0, '{}\n{}'.format(result.output, result.exception))
        self.build_client.assert_called_once_with('core', 'virtual_network', ANY)
        self.client.get_vnic.assert_called_once_with(self.vnic_id)
        self.client.list_ipv6s.assert_called_once_with(ip_address=self.ip_address, subnet_id=self.subnet_id)
        self.client.get_ipv6.assert_called_once_with(self.ipv6_id)
        self.render_response.assert_called_once_with(self.client.get_ipv6.return_value, ANY)

    def assert_create(self, extra_args, expected_body):
        self.assert_success(self.invoke(extra_args))
        self.client.create_ipv6.assert_called_once_with(expected_body)
        self.client.update_ipv6.assert_not_called()

    def assert_reassign(self, extra_args, expected_body):
        self.client.list_ipv6s.return_value.data = [SimpleNamespace(id=self.ipv6_id, vnic_id='other-vnic')]
        self.assert_success(self.invoke(['--unassign-if-already-assigned'] + extra_args))
        self.client.update_ipv6.assert_called_once_with(self.ipv6_id, expected_body)
        self.client.create_ipv6.assert_not_called()

    def test_create_with_hostname(self):
        self.assert_create(['--hostname', 'test'], {
            'vnicId': self.vnic_id,
            'ipAddress': self.ip_address,
            'subnetId': self.subnet_id,
            'hostname': 'test',
        })

    def test_create_without_hostname(self):
        self.assert_create([], {
            'vnicId': self.vnic_id,
            'ipAddress': self.ip_address,
            'subnetId': self.subnet_id,
        })

    def test_reassign_with_hostname(self):
        self.assert_reassign(['--hostname', 'test'], {'vnicId': self.vnic_id, 'hostname': 'test'})

    def test_reassign_without_hostname(self):
        self.assert_reassign([], {'vnicId': self.vnic_id})

    def test_already_assigned_to_target_remains_noop(self):
        self.client.list_ipv6s.return_value.data = [SimpleNamespace(id=self.ipv6_id, vnic_id=self.vnic_id)]
        result = self.invoke(['--hostname', 'test'])
        self.assertEqual(result.exit_code, 0, '{}\n{}'.format(result.output, result.exception))
        self.assertIn('already assigned to VNIC {}'.format(self.vnic_id), result.output)
        self.client.create_ipv6.assert_not_called()
        self.client.update_ipv6.assert_not_called()
        self.client.get_ipv6.assert_not_called()
        self.render_response.assert_not_called()

    def test_reassignment_requires_explicit_authorization(self):
        self.client.list_ipv6s.return_value.data = [SimpleNamespace(id=self.ipv6_id, vnic_id='other-vnic')]
        result = self.invoke(['--hostname', 'test'])
        self.assertEqual(result.exit_code, 1, '{}\n{}'.format(result.output, result.exception))
        self.assertIn('already assigned to a different VNIC: other-vnic', result.output, str(result.exception))
        self.assertIn('--unassign-if-already-assigned', result.output)
        self.client.create_ipv6.assert_not_called()
        self.client.update_ipv6.assert_not_called()
        self.client.get_ipv6.assert_not_called()
        self.render_response.assert_not_called()
