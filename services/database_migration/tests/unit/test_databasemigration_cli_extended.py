# coding: utf-8
# Copyright (c) 2026, Oracle and/or its affiliates.

import unittest

from click.testing import CliRunner
from oci_cli.cli_root import cli


class TestDatabaseMigrationCliExtended(unittest.TestCase):
    def test_data_verification_group(self):
        result = CliRunner().invoke(cli, ['database-migration', 'migration', 'data-verification', '--help'])

        assert result.exit_code == 0
        assert 'get-detail' in result.output
        assert 'list-object-statuses' in result.output
        assert 'list-object-type-counts' in result.output
        assert 'list-table-row-counts' in result.output
        assert 'run' in result.output
        assert 'run-default' in result.output

    def test_create_oracle_connection_closes_wallet_file(self):
        import base64
        import gc
        import inspect
        import os
        import tempfile
        import warnings
        from unittest import mock
        from services.database_migration.src.oci_cli_database_migration import databasemigration_cli_extended

        fn = inspect.unwrap(
            databasemigration_cli_extended.create_connection_create_oracle_connection_details_extended.callback
        )
        with tempfile.NamedTemporaryFile(delete=False) as tf:
            tf.write(b'sample-wallet-bytes')
            wallet_path = tf.name
        try:
            ctx = mock.MagicMock()
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter('always', ResourceWarning)
                fn(ctx, sshkey_file=None, wallet=wallet_path)
                gc.collect()
            resource_warnings = [w for w in caught if issubclass(w.category, ResourceWarning)]
            assert len(resource_warnings) == 0
            assert ctx.invoke.call_args[1]['wallet'] == base64.b64encode(b'sample-wallet-bytes').decode('utf-8')
        finally:
            os.unlink(wallet_path)
