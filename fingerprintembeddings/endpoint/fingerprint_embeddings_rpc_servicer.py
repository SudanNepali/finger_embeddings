from irispb.fingerprint_embeddings.fingerprint_embeddings_req_res_pb2 import FingerPrintEmbeddingsBaseRequest, \
    FingerPrintEmbeddingsBaseResponse
from irispb.fingerprint_embeddings.fingerprint_embeddings_rpc_pb2_grpc import FingerPrintEmbeddingsRpcServicer
from treeutil.logging import TreeLogger


class FingerPrintEmbeddingsServicerImpl(FingerPrintEmbeddingsRpcServicer):
    def __init__(self, fingerprint_embeddings_service):
        super().__init__()
        self.logger = TreeLogger(__name__)
        self.fingerprint_embeddings_service = fingerprint_embeddings_service

    def embedFingerPrint(self, request: FingerPrintEmbeddingsBaseRequest, context) -> FingerPrintEmbeddingsBaseResponse:

        try:
            response = self.fingerprint_embeddings_service.process_embeddings_request(request)
            return response
        except Exception as e:
            self.logger.error(e)
            response = FingerPrintEmbeddingsBaseResponse(error=True, success=False,
                                                         errorMessage="Error getting embeddings")
            self.logger.debug("FingerPrint Embeddings: FPEBR: %s", response)
            return response
