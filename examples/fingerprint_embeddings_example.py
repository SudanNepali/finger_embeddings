from fingerprintembeddings.adaptor.fingerprint_embeddings_service_client import FingerprintEmbeddingsGrpcServiceClient
from irispb.fingerprint_embeddings.fingerprint_embeddings_req_res_pb2 import FingerPrintInput, FingerPrintEmbeddingsBaseRequest

if __name__ == '__main__':
    finger_input = FingerPrintInput(fingerId="23", imageUrl="/home/user/Downloads/1db45d00b79f467f8b34cafaf333dd59.png")
    request = FingerPrintEmbeddingsBaseRequest(fingerPrintEmbeddingsInput=[finger_input])
    response = FingerprintEmbeddingsGrpcServiceClient().get_service().embedFingerPrint(request)
    print(response)