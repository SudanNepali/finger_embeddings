"""
-- Created by: Ashok Kumar Pant
-- Created on: 7/22/20
"""
from irispb.commons import health_pb2_grpc


class HealthRpcServicer(health_pb2_grpc.HealthServicer):
    def __init__(self, health_service):
        self.health_service = health_service

    def Check(self, request, context):
        return self.health_service.check(request)