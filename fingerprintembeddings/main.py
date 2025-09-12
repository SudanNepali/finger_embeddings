import argparse
import os
import sys

sys.path.append(os.path.abspath('./'))

from concurrent import futures

import grpc

from irispb.commons.health_pb2_grpc import add_HealthServicer_to_server
from irispb.fingerprint_embeddings.fingerprint_embeddings_rpc_pb2_grpc import \
    add_FingerPrintEmbeddingsRpcServicer_to_server
from treeutil.config import Config
from treeutil.grpc import TreeleafServiceRunner, Bootstrap
from treeutil.logging import TreeLogger

from fingerprintembeddings.endpoint.fingerprint_embeddings_rpc_servicer import FingerPrintEmbeddingsServicerImpl
from fingerprintembeddings.utils.download_and_unzip_model import download_and_unzip_fingerprint_model
from fingerprintembeddings.service.fingerprint_embeddings_service import FingerprintEmbeddingExtractor
from fingerprintembeddings.zrpc.health_rpc_servicer import HealthRpcServicer
from fingerprintembeddings.zrpc.health_service import HealthService

logger = TreeLogger(__name__)


class FingerprintEmbeddingsServiceRunner(TreeleafServiceRunner):
    """
    Video Embedding service runner class
    """

    def __init__(self, port):
        super().__init__()
        self.port = port
        self.finger_embeddings_service = None

    def add_health_service(self, server, health_check):
        add_HealthServicer_to_server(HealthRpcServicer(health_service=HealthService(health_check=health_check)), server)

    def configure(self):
        self.server = grpc.server(futures.ThreadPoolExecutor(max_workers=2), interceptors=self.get_interceptors())
        model_path, config_path = download_and_unzip_fingerprint_model()
        self.finger_embeddings_service = FingerprintEmbeddingExtractor(model_path=model_path, config_path=config_path)
        finger_embeddings_rpc = FingerPrintEmbeddingsServicerImpl(
            fingerprint_embeddings_service=self.finger_embeddings_service)
        add_FingerPrintEmbeddingsRpcServicer_to_server(servicer=finger_embeddings_rpc, server=self.server)
        self.server.add_insecure_port("[::]:" + str(self.port))
        self.logger.info("Service port: %s", self.port)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(__name__)
    parser.add_argument('-c', '--config', type=str,
                        help='Config file path', default="config.ini")
    parser.add_argument('-l', '--logging', type=str,
                        help='Logging file path', default="logging.ini")
    args = parser.parse_args()
    try:
        runner = FingerprintEmbeddingsServiceRunner(port=Config().get_instance().
                                                    get("default", "service.port", fallback=9090))
        bootstrap = Bootstrap()
        bootstrap.run(runner)
        logger.debug("Server exited!")
    except KeyboardInterrupt:
        sys.exit(0)
