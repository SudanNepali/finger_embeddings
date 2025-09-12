"""
-- Created by: Ashok Kumar Pant
-- Created on: 7/30/20
"""
from irispb.commons.commons_pb2 import Debug
from treeutil.grpc.grpc_constants import GrpcConstants


class GrpcUtils:
    @staticmethod
    def inject_trace_id(debug: Debug, context=None, metadata=None):
        if debug is None or not debug.IsInitialized():
            return debug
        if metadata is not None:
            trace_id = metadata.get(GrpcConstants.TRACE_ID_KEY, None)
        elif context is not None:
            _metadata = GrpcUtils.parse_metadata(context)
            trace_id = _metadata.get(GrpcConstants.TRACE_ID_KEY, None)
        else:
            trace_id = None
        if trace_id is not None:
            debug.traceId = trace_id
        return debug

    @staticmethod
    def parse_metadata(context) -> dict:
        metadata = context.invocation_metadata()
        metadata_dict = {}
        for c in metadata:
            metadata_dict[c.key] = c.value
        return metadata_dict