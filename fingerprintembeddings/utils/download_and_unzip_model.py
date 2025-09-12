import os
import tempfile
import zipfile

from treeutil.config import Config

from fingerprintembeddings.utils.minio_service import MinioStorageClient, MinioFileManager


def download_and_unzip_fingerprint_model():
    bucket_name = Config.get_instance().get("default", "bucket.name")
    model_path = Config.get_instance().get("default", "fingerprint.embeddings.model.path")
    minio_client = MinioFileManager(MinioStorageClient())
    model_download_path = tempfile.gettempdir()
    if os.path.exists("/tmp/content"):
        return "/tmp/content/fingerprint_embeddings_model.pth", "/tmp/content/fingerprint_inference_config.yaml"
    minio_client.download(bucket_name, model_path, model_download_path)
    zip_file_path = os.path.join(model_download_path, model_path)
    if not os.path.exists(zip_file_path):
        raise FileNotFoundError(f"Downloaded zip file not found at {zip_file_path}")

    unzip_dir = os.path.join(model_download_path, "content")
    os.makedirs(unzip_dir, exist_ok=True)

    with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
        zip_ref.extractall(unzip_dir)

    return unzip_dir + "/fingerprint_embeddings_model.pth", unzip_dir + "/fingerprint_inference_config.yaml"
