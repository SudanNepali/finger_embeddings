"""
-- Created by: Ashok Kumar Pant
-- Created on: 7/22/20
"""
from irispb.commons.health_pb2 import HealthCheckRequest, HealthCheckResponse
from treeutil.grpc.grpc_service_register import GrpcServiceRegister
from treeutil.logging import TreeLogger

logger = TreeLogger(__name__)


class HealthService:
    def __init__(self, health_check):
        self.health_check = health_check

    def check(self, request: HealthCheckRequest) -> HealthCheckResponse:
        status = HealthCheckResponse.ServingStatus.UNKNOWN
        if request.service is not None:
            if self.health_check is not None:
                hc = self.health_check.perform_check()
            else:
                hc = True
            hc = GrpcServiceRegister.check(request.service) and hc
            if hc:
                status = HealthCheckResponse.ServingStatus.SERVING
            else:
                status = HealthCheckResponse.ServingStatus.NOT_SERVING
        return HealthCheckResponse(status=status)