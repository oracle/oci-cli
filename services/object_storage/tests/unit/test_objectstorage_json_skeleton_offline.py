# coding: utf-8
# Copyright (c) 2016, 2026, Oracle and/or its affiliates.
#
# This software is dual-licensed to you under the Universal Permissive License
# (UPL) 1.0 as shown at https://oss.oracle.com/licenses/upl and Apache License
# 2.0 as shown at https://www.apache.org/licenses/LICENSE-2.0. You may choose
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

"""JSON examples must work without credentials or an Object Storage client."""
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from click.testing import CliRunner
import oci_cli
from oci_cli import dynamic_loader, final_command_processor
from services.object_storage.src.oci_cli_object_storage import objectstorage_cli_extended as extended


class OfflineSkeletonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        dynamic_loader.load_service('os')
        final_command_processor.process()

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root_options = ['--config-file', str(Path(directory.name) / 'missing-config'),
                             '--cli-rc-file', str(Path(directory.name) / 'missing-rc')]

    def test_all_complex_parameters_generate_without_an_api_client(self):
        # Respect the existing coverage exclusions for unsupported command models.
        root = Path(__file__).resolve().parents[4]
        ignored = {tuple(line.strip().split(', ')) for line in
                   (root / 'tests/resources/json_ignore_command_list.txt').read_text().splitlines()}

        def parameters(command, path):
            if tuple(path) in ignored:
                return
            if hasattr(command, 'commands'):
                for name, child in command.commands.items():
                    yield from parameters(child, path + [name])
            else:
                for parameter in command.params:
                    if str(parameter.type) == 'COMPLEX_TYPE':
                        yield path + ['--generate-param-json-input', parameter.name.replace('_', '-')]

        commands = list(parameters(oci_cli.cli.commands['os'], ['os']))
        self.assertTrue(commands)
        with patch.object(extended, 'build_client', side_effect=AssertionError('Unexpected API client')) as client:
            for command in commands:
                with self.subTest(command=command):
                    result = CliRunner().invoke(oci_cli.cli, self.root_options + command, input='n\n')
                    self.assertEqual(result.exit_code, 0, (result.output, repr(result.exception)))
                    json.loads(result.output)
            client.assert_not_called()

    def test_full_command_generates_without_an_api_client(self):
        with patch.object(extended, 'build_client', side_effect=AssertionError('Unexpected API client')) as client:
            result = CliRunner().invoke(oci_cli.cli, self.root_options + [
                'os', 'bucket', 'create', '--generate-full-command-json-input'
            ], input='n\n')
            self.assertEqual(result.exit_code, 0, (result.output, repr(result.exception)))
            self.assertIn('namespace', json.loads(result.output))
            client.assert_not_called()

    def test_normal_command_still_discovers_namespace(self):
        with patch.object(extended, 'build_client') as client:
            client.return_value.get_namespace.return_value.data = 'testnamespace'
            self.assertEqual(extended.cli_util_func(SimpleNamespace(obj={}), 'namespace'), 'testnamespace')
            client.return_value.get_namespace.assert_called_once_with()
