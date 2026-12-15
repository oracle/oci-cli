# coding: utf-8
# Copyright (c) 2016, 2021, Oracle and/or its affiliates.  All rights reserved.
# This software is dual-licensed to you under the Universal Permissive License (UPL) 1.0 as shown at https://oss.oracle.com/licenses/upl or Apache License 2.0 as shown at http://www.apache.org/licenses/LICENSE-2.0. You may choose either license.

import re
import unittest
from unittest.mock import patch
from oci.response import Response
from oci_cli import cli_util
from services.core.src.oci_cli_compute import compute_cli_extended
from tests import util


class TestCompute(unittest.TestCase):
    def setUp(self):
        pass

    @patch.object(cli_util, 'build_client')
    def test_diagnostic_reboot_acknowledgement(self, build_client):
        build_client.return_value.instance_action.return_value = Response(200, {}, {}, None)
        result = util.invoke_command([
            'compute', 'instance', 'action', '--action', 'DIAGNOSTICREBOOT',
            '--instance-id', 'instance_id', '--nvme-data-loss-acknowledgement'])
        assert result.exit_code == 0, result.output
        build_client.return_value.instance_action.assert_called_once_with(
            instance_id='instance_id', action='DIAGNOSTICREBOOT',
            instance_power_action_details={
                'actionType': 'diagnosticReboot', 'isLocalNvmeDataLossAcknowledged': True})

    @patch.object(cli_util, 'build_client')
    def test_diagnostic_reboot_without_acknowledgement(self, build_client):
        build_client.return_value.instance_action.return_value = Response(200, {}, {}, None)
        result = util.invoke_command([
            'compute', 'instance', 'action', '--action', 'DIAGNOSTICREBOOT',
            '--instance-id', 'instance_id'])
        assert result.exit_code == 0, result.output
        build_client.return_value.instance_action.assert_called_once_with(
            instance_id='instance_id', action='DIAGNOSTICREBOOT',
            instance_power_action_details=None)

    @patch.object(cli_util, 'build_client')
    def test_nvme_acknowledgement_rejects_other_actions(self, build_client):
        result = util.invoke_command([
            'compute', 'instance', 'action', '--action', 'START',
            '--instance-id', 'instance_id', '--nvme-data-loss-acknowledgement'])
        assert result.exit_code != 0
        assert 'Parameter --nvme-data-loss-acknowledgement is for DIAGNOSTICREBOOT actions only' in result.output
        build_client.assert_not_called()

    def test_launch_instance(self):
        result = util.invoke_command(['compute', 'instance', 'launch', '--nsg-ids', 'dummy'])
        assert 'Error: Missing option(s)' in result.output
        assert 'availability-domain' in result.output
        assert 'compartment-id' in result.output
        assert 'subnet-id' in result.output

        result = util.invoke_command(['compute', 'instance', 'launch', '--availability-domain', 'dummy', '--compartment-id', 'dummy', '--shape', 'dummy', '--subnet-id', 'dummy'])
        assert 'source-details' in result.output
        assert 'image-id' in result.output

    def test_attach_vnic(self):
        result = util.invoke_command(['compute', 'instance', 'attach-vnic', '--nsg-ids', 'dummy'])
        assert 'Error: Missing option(s)' in result.output
        assert 'instance-id' in result.output

        result = util.invoke_command(['compute', 'instance', 'attach-vnic', '--instance-id', 'dummy',
                                      '--subnet-id', 'dummy',
                                      '--vlan-id', 'dummy'])
        assert 'UsageError' in result.output
        assert 'This command accepts ONLY one option' in result.output
        assert '--subnet-id' in result.output
        assert '--vlan-id' in result.output

        result = util.invoke_command(['compute', 'instance', 'attach-vnic', '--instance-id', 'dummy'])
        assert 'UsageError' in result.output
        assert 'At least one of the options' in result.output
        assert '--subnet-id' in result.output
        assert '--vlan-id' in result.output

        result = util.invoke_command(['compute', 'instance', 'attach-vnic', '--instance-id', 'dummy',
                                      '--subnet-id', 'dummy'])
        assert 'UsageError' not in result.output
        assert 'Error: Missing option(s)' not in result.output

    def test_volume_attachment(self):
        result = util.invoke_command(['compute', 'volume-attachment', 'attach-paravirtualized-volume'])
        assert 'Error: Missing option(s)' in result.output

        result = util.invoke_command(['compute', 'volume-attachment', 'attach'])
        assert 'Error: Missing option(s)' in result.output

        result = util.invoke_command(['compute', 'volume-attachment', 'attach', '--type', 'x'])
        assert "Error: Invalid value for '--type':" in result.output
        assert '(choose from service_determined, emulated, iscsi, paravirtualized, nvme)' in result.output

        type_param = cli_util.get_param(compute_cli_extended.compute_cli.attach_volume, 'type')
        assert type_param.type.choices == ['service_determined', 'emulated', 'iscsi', 'paravirtualized', 'nvme']

        result = util.invoke_command(['compute', 'volume-attachment', 'attach', '--type', 'service_determined'])
        assert 'Error: Missing option(s)' in result.output
        result = util.invoke_command(['compute', 'volume-attachment', 'attach', '--type', 'emulated'])
        assert 'Error: Missing option(s)' in result.output
        result = util.invoke_command(['compute', 'volume-attachment', 'attach', '--type', 'iscsi'])
        assert 'Error: Missing option(s)' in result.output
        result = util.invoke_command(['compute', 'volume-attachment', 'attach', '--type', 'paravirtualized'])
        assert 'Error: Missing option(s)' in result.output

    def test_attach_iscsi_volume(self):
        result = util.invoke_command(['compute', 'volume-attachment'])
        assert 'attach-iscsi-volume' in result.output

        result = util.invoke_command(['compute', 'volume-attachment', 'attach-iscsi-volume'])
        assert 'Error: Missing option(s) --instance-id, --volume-id.' in result.output

    def test_attach_nvme_volume(self):
        result = util.invoke_command(['compute', 'volume-attachment'])
        assert 'attach-nvme-volume' in result.output
        assert 'attach-volume-attach-nvme-volume-details' not in result.output

        result = util.invoke_command(['compute', 'volume-attachment', 'attach-nvme-volume', '--help'])
        assert result.exit_code == 0

    # verify if change-compartment takes --wait-for-state option
    def test_change_compartment(self):
        result = util.invoke_command(['compute', 'instance'])
        assert 'change-compartment' in result.output
        result = util.invoke_command(['compute', 'instance', 'change-compartment', '--instance-id', 'dummy',
                                      '--compartment-id', 'dummy', '--wait-for-state', 'ACCEPTED'])
        assert 'ServiceError' in result.output

    def test_dedicated_vm_host_commands(self):
        result = util.invoke_command(['compute'])
        assert 'dedicated-vm-host' in result.output
        result = util.invoke_command(['compute', 'dedicated-vm-host'])

        assert 'host-shape' in result.output
        assert 'instance-shape' in result.output

        result = util.invoke_command(['compute', 'dedicated-vm-host', 'host-shape', 'list'])
        assert 'Error: Missing option(s)' in result.output

        result = util.invoke_command(['compute', 'dedicated-vm-host', 'instance-shape', 'list'])
        assert 'Error: Missing option(s)' in result.output

    def test_list_volume_attachment(self):
        result = util.invoke_command(['compute', 'volume-attachment', 'list'])
        assert 'UsageError' in result.output
        assert '--compartment-id' in result.output
        assert '--instance-id' in result.output

        result = util.invoke_command(['compute', 'volume-attachment', 'list', '--compartment-id', 'dummy',
                                      '--instance-id', 'dummy'])
        assert 'ServiceError' in result.output

    def test_list_vnics(self):
        result = util.invoke_command(['compute', 'instance', 'list-vnics'])
        assert 'UsageError' in result.output
        assert '--compartment-id' in result.output
        assert '--instance-id' in result.output

    def test_image_import(self):
        result = util.invoke_command(['compute', 'image', 'import', 'from-object', '--operating-system'])
        assert 'Error: Option \'--operating-system\' requires' in result.output

        result = util.invoke_command(['compute', 'image', 'import', 'from-object', '--operating-system-version'])
        assert 'Error: Option \'--operating-system-version\' requires' in result.output

        result = util.invoke_command(['compute', 'image', 'import', 'from-object-uri', '--operating-system'])
        assert 'Error: Option \'--operating-system\' requires' in result.output

        result = util.invoke_command(['compute', 'image', 'import', 'from-object-uri', '--operating-system-version'])
        assert 'Error: Option \'--operating-system-version\' requires' in result.output

    def test_image_export(self):
        result = util.invoke_command(['compute', 'image', 'export', 'to-object', '--export-format'])
        assert 'Error: Option \'--export-format\' requires' in result.output

        result = util.invoke_command(['compute', 'image', 'export', 'to-object-uri', '--export-format'])
        assert 'Error: Option \'--export-format\' requires' in result.output

    def test_instance_console_connection_string_regex(self):
        regex = compute_cli_extended.INSTANCE_CONSOLE_CONNECTION_STRING_INTERMEDIATE_HOST_REGEX
        m1 = re.search(regex, "ssh -N -p 443 -o ProxyCommand='ssh -W %h:%p instance-console.us-ashburn-1.oraclecloud.com'")
        assert m1 is not None
        assert m1.group(0) == "instance-console.us-ashburn-1.oraclecloud.com"

        m2 = re.search(regex, "instance-console.us-phoenix-1.oracleiaas.com")
        assert m2 is not None
        assert m2.group(0) == "instance-console.us-phoenix-1.oracleiaas.com"

        m3 = re.search(regex, "invalid-host.example.com")
        assert m3 is None
