# coding: utf-8
# Copyright (c) 2016, 2021, Oracle and/or its affiliates.  All rights reserved.
# This software is dual-licensed to you under the Universal Permissive License (UPL) 1.0 as shown at https://oss.oracle.com/licenses/upl or Apache License 2.0 as shown at http://www.apache.org/licenses/LICENSE-2.0. You may choose either license.

from oci.object_storage.transfer.internal.multipart_object_assembler import MultipartObjectAssembler
from oci.retry import NoneRetryStrategy


# A version of MultipartObjectAssember which accepts an explicit pool to use to do parallel requests
class PooledMultipartObjectAssembler(MultipartObjectAssembler, object):
    def __init__(self, object_storage_client, namespace_name, bucket_name, object_name, object_storage_request_pool, **kwargs):
        super(PooledMultipartObjectAssembler, self).__init__(object_storage_client, namespace_name, bucket_name, object_name, **kwargs)
        self.object_storage_request_pool = object_storage_request_pool

    def _upload_part_call(self, object_storage_client, **kwargs):
        # Retry at the assembler level, where each attempt opens a fresh reader.
        # Override only this request, leaving the shared client's policy intact
        # for other operations such as creating and committing the upload.
        kwargs['new_kwargs'] = dict(kwargs['new_kwargs'], retry_strategy=NoneRetryStrategy())
        return super(PooledMultipartObjectAssembler, self)._upload_part_call(object_storage_client, **kwargs)

    def upload(self, **kwargs):
        if self.manifest["uploadId"] is None:
            raise RuntimeError('Cannot call upload before initializing an upload using new_upload.')

        self.object_storage_request_pool.map(lambda part_tuple: self._upload_part(part_num=part_tuple[0] + 1, part=part_tuple[1], **kwargs), enumerate(self.manifest["parts"]))
