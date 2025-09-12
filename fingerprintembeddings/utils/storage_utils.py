"""
-- Created by Pravesh Budhathoki
-- Treeleaf Technologies Pvt. Ltd.
-- Created on 2023-10-09
"""
from treeutil.logging import TreeLogger

from faceenhancer.utils.minio_service import MinioStorageClient, MinioFileManager

logger = TreeLogger()
MINIO_FILE_MANAGER = None


def _build_minio_file_manager():
    try:
        minio_client = MinioStorageClient()
        _minio_file_manager = MinioFileManager(minio_client)
        return _minio_file_manager
    except Exception as e:
        logger.exception(e)
        logger.info("Failed to load minio file manager")
        return None


def get_minio_file_manager():
    global MINIO_FILE_MANAGER
    if MINIO_FILE_MANAGER is None:
        MINIO_FILE_MANAGER = _build_minio_file_manager()
    return MINIO_FILE_MANAGER
