from irispb.fingerprint_embeddings.fingerprint_embeddings_rpc_pb2_grpc import FingerPrintEmbeddingsRpcStub
from treeutil.config import Config
from treeutil.grpc import GrpcServiceClientBase


class FingerprintEmbeddingsGrpcServiceClient(GrpcServiceClientBase):
    def __init__(self, host="localhost", port=9090):
        super(FingerprintEmbeddingsGrpcServiceClient, self).__init__(
            Config.get_instance().get(section="default", option="service.host", fallback=host),
            Config.get_instance().get(section="default", option="service.port", fallback=port),
            "FingerprintEmbeddingsGrpcServiceClient")
        self.start()

    def init_stub(self):
        self.stub = FingerPrintEmbeddingsRpcStub(self.channel)
