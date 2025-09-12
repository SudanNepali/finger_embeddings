"""
-- Created by: Ashok Kumar Pant
-- Created on: 8/14/20
"""

from typing import Type

from google.protobuf.message import Message
from irispb.commons.errors_pb2 import NPE, INVALID, DUPLICATE, NOTFOUND, FAILED, PERMISSION_ERROR, AUTH_ERROR, EXCEPTION
from treeutil import strutil
from treeutil.ex import AuthError, PermissionErr, TreeleafError
from treeutil.grpc import GrpcServiceBase

T = Type[Message]


class GrpcAbstractService(GrpcServiceBase):

    def __init__(self, auth_service_client, response_class: Type[T]):
        super().__init__(auth_service_client)
        self._response_class = response_class

    def npe(self, msg):
        return self.error(NPE, msg)

    def invalid(self, msg):
        return self.error(INVALID, msg)

    def duplicate(self, msg):
        return self.error(DUPLICATE, msg)

    def notfound(self, msg):
        return self.error(NOTFOUND, msg)

    def failed(self, msg):
        return self.error(FAILED, msg)

    def error(self, error_code, msg):
        return self._response_class(error=True, success=False, errorCode=error_code, msg=msg)

    def parse_exception(self, ex, logger, debug):
        response = self._response_class()
        response.error = True
        response.success = False
        if isinstance(ex, PermissionErr):
            response.msg = "Permission denied!"
            response.errorCode = PERMISSION_ERROR
        elif isinstance(ex, AuthError):
            response.msg = "Authorization failed!"
            response.errorCode = AUTH_ERROR
        elif isinstance(ex, TreeleafError):
            response.msg = str(ex.args[0])
            logger.exception1(debug, response.msg)
            if len(ex.args) > 1:
                response.errorCode = ex.args[1]
            else:
                response.errorCode = FAILED
        else:
            msg = str(ex).strip()
            if strutil.is_empty(msg):
                msg = "Server exception!"
            response.msg = msg
            response.errorCode = EXCEPTION
        if logger is not None and isinstance(ex, AuthError):
            logger.exception("Exception in server!", ex)
        return response

    def exception(self, ex, logger, debug):
        return self.parse_exception(ex, logger, debug)

    def authorize(self, authorization, permission: str):
        raise NotImplemented