# coding: utf-8
# Copyright (c) 2026, Oracle and/or its affiliates. All rights reserved.
# This software is dual-licensed to you under the Universal Permissive License (UPL) 1.0 as shown at https://oss.oracle.com/licenses/upl or Apache License 2.0 as shown at http://www.apache.org/licenses/LICENSE-2.0. You may choose either license.

from click.testing import CliRunner
from oci_cli import cli


def test_session_authenticate_expiration_help():
    result = CliRunner().invoke(cli, [
        '--cli-rc-file', 'tests/resources/default_files/use_click_help',
        'session', 'authenticate', '--help'
    ], env={'OCI_CLI_CONFIG_FILE': None})
    assert result.exit_code == 0, result.exception
    help_text = ' '.join(result.output.split())
    assert 'For --no-browser, the UPST service supports 5 to 60 minutes in all realms (default: 60).' in help_text
    assert 'IAM policies and tenancy settings cannot override the 60-minute limit.' in help_text
