# coding: utf-8
# Copyright (c) 2016, 2020, Oracle and/or its affiliates.  All rights reserved.
# This software is dual-licensed to you under the Universal Permissive License (UPL) 1.0 as shown at https://oss.oracle.com/licenses/upl or Apache License 2.0 as shown at http://www.apache.org/licenses/LICENSE-2.0. You may choose either license.

import click  # noqa: F401
import json  # noqa: F401
from services.capacity_management.src.oci_cli_demand_signal.generated import demandsignal_cli
from oci_cli import cli_util  # noqa: F401
from oci_cli import custom_types  # noqa: F401
from oci_cli import json_skeleton_utils  # noqa: F401


@cli_util.copy_params_from_generated_command(demandsignal_cli.create_occm_demand_signal_item, params_to_exclude=['region_parameterconflict'])
@demandsignal_cli.occm_demand_signal_item_group.command(name=demandsignal_cli.create_occm_demand_signal_item.name, help=demandsignal_cli.create_occm_demand_signal_item.help)
@cli_util.option('--target-region', required=True, help=u"""The name of region for which you want to request the OCI resource. [required]""")
@click.pass_context
@json_skeleton_utils.json_skeleton_generation_handler(input_params_to_complex_types={'resource-properties': {'module': 'capacity_management', 'class': 'dict(str, string)'}, 'freeform-tags': {'module': 'capacity_management', 'class': 'dict(str, string)'}, 'defined-tags': {'module': 'capacity_management', 'class': 'dict(str, dict(str, object))'}}, output_type={'module': 'capacity_management', 'class': 'OccmDemandSignalItem'})
@cli_util.wrap_exceptions
def create_occm_demand_signal_item_extended(ctx, **kwargs):

    if 'target_region' in kwargs:
        kwargs['region_parameterconflict'] = kwargs['target_region']
        kwargs.pop('target_region')

    ctx.invoke(demandsignal_cli.create_occm_demand_signal_item, **kwargs)


@cli_util.copy_params_from_generated_command(demandsignal_cli.update_occm_demand_signal_item, params_to_exclude=['region_parameterconflict'])
@demandsignal_cli.occm_demand_signal_item_group.command(name=demandsignal_cli.update_occm_demand_signal_item.name, help=demandsignal_cli.update_occm_demand_signal_item.help)
@cli_util.option('--target-region', help=u"""The region for which you want to request the resource for.""")
@click.pass_context
@json_skeleton_utils.json_skeleton_generation_handler(input_params_to_complex_types={'resource-properties': {'module': 'capacity_management', 'class': 'dict(str, string)'}, 'freeform-tags': {'module': 'capacity_management', 'class': 'dict(str, string)'}, 'defined-tags': {'module': 'capacity_management', 'class': 'dict(str, dict(str, object))'}}, output_type={'module': 'capacity_management', 'class': 'OccmDemandSignalItem'})
@cli_util.wrap_exceptions
def update_occm_demand_signal_item_extended(ctx, **kwargs):

    if 'target_region' in kwargs:
        kwargs['region_parameterconflict'] = kwargs['target_region']
        kwargs.pop('target_region')

    ctx.invoke(demandsignal_cli.update_occm_demand_signal_item, **kwargs)


# oci capacity-management demand-signal occm-customer-group-config-collection get-occm-customer-group-config -> oci capacity-management demand-signal occm-customer-group-config-collection get
cli_util.rename_command(demandsignal_cli, demandsignal_cli.occm_customer_group_config_collection_group, demandsignal_cli.get_occm_customer_group_config, "get")


# oci capacity-management demand-signal occm-customer-group-config-collection -> oci capacity-management demand-signal customer-group-config
cli_util.rename_command(demandsignal_cli, demandsignal_cli.demand_signal_root_group, demandsignal_cli.occm_customer_group_config_collection_group, "customer-group-config")


# oci capacity-management demand-signal occm-demand-signal-notification-conf -> oci capacity-management demand-signal notification-config
cli_util.rename_command(demandsignal_cli, demandsignal_cli.demand_signal_root_group, demandsignal_cli.occm_demand_signal_notification_conf_group, "notification-config")


@cli_util.copy_params_from_generated_command(demandsignal_cli.create_occm_demand_signal_notification_conf, params_to_exclude=['region_parameterconflict'])
@demandsignal_cli.occm_demand_signal_notification_conf_group.command(name=demandsignal_cli.create_occm_demand_signal_notification_conf.name, help=demandsignal_cli.create_occm_demand_signal_notification_conf.help)
@cli_util.option('--topic-region', required=True, help=u"""Customer topic region [required]""")
@click.pass_context
@json_skeleton_utils.json_skeleton_generation_handler(input_params_to_complex_types={'freeform-tags': {'module': 'capacity_management', 'class': 'dict(str, string)'}, 'defined-tags': {'module': 'capacity_management', 'class': 'dict(str, dict(str, object))'}}, output_type={'module': 'capacity_management', 'class': 'OccmDemandSignalNotificationConf'})
@cli_util.wrap_exceptions
def create_occm_demand_signal_notification_conf_extended(ctx, **kwargs):

    if 'topic_region' in kwargs:
        kwargs['region_parameterconflict'] = kwargs['topic_region']
        kwargs.pop('topic_region')

    ctx.invoke(demandsignal_cli.create_occm_demand_signal_notification_conf, **kwargs)


@cli_util.copy_params_from_generated_command(demandsignal_cli.update_occm_demand_signal_notification_conf, params_to_exclude=['region_parameterconflict', 'occm_demand_signal_notification_conf_id'])
@demandsignal_cli.occm_demand_signal_notification_conf_group.command(name=demandsignal_cli.update_occm_demand_signal_notification_conf.name, help=demandsignal_cli.update_occm_demand_signal_notification_conf.help)
@cli_util.option('--notification-config-id', required=True, help="""The OCID of the demand signal notification configuration. [required]""")
@cli_util.option('--topic-region', help=u"""Use this field to update customer topic region in the demand signal notification configuration.""")
@click.pass_context
@json_skeleton_utils.json_skeleton_generation_handler(input_params_to_complex_types={'freeform-tags': {'module': 'capacity_management', 'class': 'dict(str, string)'}, 'defined-tags': {'module': 'capacity_management', 'class': 'dict(str, dict(str, object))'}}, output_type={'module': 'capacity_management', 'class': 'OccmDemandSignalNotificationConf'})
@cli_util.wrap_exceptions
def update_occm_demand_signal_notification_conf_extended(ctx, **kwargs):

    if 'notification_config_id' in kwargs:
        kwargs['occm_demand_signal_notification_conf_id'] = kwargs['notification_config_id']
        kwargs.pop('notification_config_id')

    if 'topic_region' in kwargs:
        kwargs['region_parameterconflict'] = kwargs['topic_region']
        kwargs.pop('topic_region')

    ctx.invoke(demandsignal_cli.update_occm_demand_signal_notification_conf, **kwargs)


@cli_util.copy_params_from_generated_command(demandsignal_cli.get_occm_demand_signal_notification_conf, params_to_exclude=['occm_demand_signal_notification_conf_id'])
@demandsignal_cli.occm_demand_signal_notification_conf_group.command(name=demandsignal_cli.get_occm_demand_signal_notification_conf.name, help=demandsignal_cli.get_occm_demand_signal_notification_conf.help)
@cli_util.option('--notification-config-id', required=True, help=u"""The OCID of the demand signal notification configuration. [required]""")
@click.pass_context
@json_skeleton_utils.json_skeleton_generation_handler(input_params_to_complex_types={}, output_type={'module': 'capacity_management', 'class': 'OccmDemandSignalNotificationConf'})
@cli_util.wrap_exceptions
def get_occm_demand_signal_notification_conf_extended(ctx, **kwargs):

    if 'notification_config_id' in kwargs:
        kwargs['occm_demand_signal_notification_conf_id'] = kwargs['notification_config_id']
        kwargs.pop('notification_config_id')

    ctx.invoke(demandsignal_cli.get_occm_demand_signal_notification_conf, **kwargs)


@cli_util.copy_params_from_generated_command(demandsignal_cli.delete_occm_demand_signal_notification_conf, params_to_exclude=['occm_demand_signal_notification_conf_id'])
@demandsignal_cli.occm_demand_signal_notification_conf_group.command(name=demandsignal_cli.delete_occm_demand_signal_notification_conf.name, help=demandsignal_cli.delete_occm_demand_signal_notification_conf.help)
@cli_util.option('--notification-config-id', required=True, help=u"""The OCID of the demand signal notification configuration. [required]""")
@click.pass_context
@json_skeleton_utils.json_skeleton_generation_handler(input_params_to_complex_types={})
@cli_util.wrap_exceptions
def delete_occm_demand_signal_notification_conf_extended(ctx, **kwargs):

    if 'notification_config_id' in kwargs:
        kwargs['occm_demand_signal_notification_conf_id'] = kwargs['notification_config_id']
        kwargs.pop('notification_config_id')

    ctx.invoke(demandsignal_cli.delete_occm_demand_signal_notification_conf, **kwargs)


@cli_util.copy_params_from_generated_command(demandsignal_cli.send_test_notification, params_to_exclude=['occm_demand_signal_notification_conf_id'])
@demandsignal_cli.test_notification_group.command(name=demandsignal_cli.send_test_notification.name, help=demandsignal_cli.send_test_notification.help)
@cli_util.option('--notification-config-id', required=True, help=u"""Notification configuration OCID [required]""")
@click.pass_context
@json_skeleton_utils.json_skeleton_generation_handler(input_params_to_complex_types={}, output_type={'module': 'capacity_management', 'class': 'TestNotification'})
@cli_util.wrap_exceptions
def send_test_notification_extended(ctx, **kwargs):

    if 'notification_config_id' in kwargs:
        kwargs['occm_demand_signal_notification_conf_id'] = kwargs['notification_config_id']
        kwargs.pop('notification_config_id')

    ctx.invoke(demandsignal_cli.send_test_notification, **kwargs)
