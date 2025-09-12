"""
-- Created by Pravesh Budhathoki
-- Treeleaf Technologies Pvt. Ltd.
-- Created on 2023-09-26
"""
import os.path

from minio import Minio
from treeutil.config import Config
from treeutil.ex import TreeleafError
from treeutil.logging import TreeLogger
from treeutil.singleton import Singleton

logger = TreeLogger(__name__)


class MinioStorageClient(metaclass=Singleton):
    def __init__(self):
        self.minio_host = Config.get_instance().get("default", "minio.host.url")
        self.access_key = Config.get_instance().get("default", "bucket.access.key")
        self.secret_key = Config.get_instance().get("default", "bucket.secret.key")
        try:
            self.minio_host = self.minio_host
            self._client = Minio(
                self.minio_host,
                access_key=self.access_key,
                secret_key=self.secret_key,
                secure=True,
            )
        except Exception as e:
            raise TreeleafError(f"Error while creating the client: {e}")

    def get_client(self):
        return self._client


class MinioFileManager:
    def __init__(self, minio_storage_client):
        self.storage_client = minio_storage_client
        # bucket_name = bucket_name
        self.minio_host = minio_storage_client.minio_host

    def upload(self, bucket_name, source_filename, destination_filename):
        """Uploads a file to the bucket and make it public."""
        try:
            if not os.path.isfile(source_filename):
                logger.error(f"{source_filename} file doesn't exist.")
                return None
            import urllib.parse  # To encode the URL
            logger.info(f"Start uploading file to bucket.{self.storage_client.get_client()}")
            bucket = self.storage_client.get_client().bucket_exists(bucket_name)
            if not bucket:
                logger.info(f"Creating bucket {bucket_name}.")
                self.storage_client.get_client().make_bucket(bucket_name)
            self.storage_client.get_client().fput_object(bucket_name, destination_filename, source_filename)
            object_url = f"https://{self.minio_host}/{bucket_name}/{destination_filename}"
            return object_url
        except Exception as e:
            logger.error("Error uploading file to bucket: {}".format(e))
            return None

    def download(self, bucket_name, object_path, destination_path):
        try:
            logger.info(f"Start downloading file {object_path} from bucket.")
            bucket = self.storage_client.get_client().bucket_exists(bucket_name)
            if not bucket:
                logger.error(f"Bucket {bucket_name} doesn't exist.")
            destination_path = os.path.join(destination_path, object_path)
            res = self.storage_client.get_client().fget_object(bucket_name, object_path, destination_path)
            if res.metadata:
                return True
        except Exception as e:
            logger.exception("Exception occurred while downloading model.", str(e))
        return False


if __name__ == '__main__':
    m = MinioFileManager(MinioStorageClient())
    m.download("fingerprint", "fingerprint_resources/fingerprint_model.zip", "/home/user/.identeq/finger_models/")
    # m = MinioFileManager(MinioStorageClient())
    # print(m.upload("fingerprint", "/home/user/Downloads/OneDrive_1_7-4-2025/fingerprint_model.zip", "fingerprint_resources/fingerprint_model.zip"))