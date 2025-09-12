import os
import sys

import cv2
import numpy as np
import requests
import torch
import torchvision.transforms as T
from PIL import ImageOps, Image
from irispb.fingerprint_embeddings.fingerprint_embeddings_req_res_pb2 import *
from treeutil.logging.logger import TreeLogger

from fingerprintembeddings.utils.minio_service import MinioFileManager, MinioStorageClient


class FingerprintEmbeddingExtractor:
    def __init__(self, model_path, config_path):
        """
        Initialize the FingerprintEmbeddingExtractor with model and configuration paths.

        Args:
            model_path (str): Path to the pre-trained model weights
            config_path (str): Path to the model configuration file
        """
        self.logger = TreeLogger(__name__)
        self.model_path = model_path
        self.config_path = config_path

        # Add necessary paths to sys.path
        this_dir = os.path.dirname(__file__)
        lib_path = os.path.join(this_dir, '..', 'lib')
        if lib_path not in sys.path:
            sys.path.insert(0, lib_path)
        if os.path.join(this_dir, '..') not in sys.path:
            sys.path.insert(0, os.path.join(this_dir, '..'))

        # Import model building and config
        from fingerprintembeddings.lib.config import config, _update_config_from_file
        from fingerprintembeddings.lib.models import build_model

        self.config = config
        self.build_model = build_model

        # Update configuration
        _update_config_from_file(self.config, self.config_path)

        # Preload model
        self.model = self.build_model(self.config)
        state_dict = torch.load(self.model_path, map_location="cpu")
        self.model.load_state_dict(state_dict, strict=True)
        self.model.eval()

        # Initialize transforms
        self.transform = self._get_transforms()
        self.minio_storage = MinioFileManager(MinioStorageClient())

    def _get_transforms(self):
        """Get the appropriate image transforms based on config."""
        if hasattr(self.config.DATASET, 'TRANSFORMS') and self.config.DATASET.TRANSFORMS is not None:
            return self.config.DATASET.TRANSFORMS
        else:
            return T.Compose([
                T.Resize(
                    (self.config.DATASET.IMG_SIZE, self.config.DATASET.IMG_SIZE)
                    if hasattr(self.config.DATASET, 'IMG_SIZE') else (256, 256)
                ),
                T.ToTensor(),
                T.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5])
            ])

    def process_image(self, image_url):
        """
        Process a fingerprint image and return embeddings.

        Args:
            image_url (str): url to the fingerprint image

        Returns:
            embeddings:List of floats
        """
        # Read and enhance fingerprint image
        response = requests.get(image_url, stream=True).raw
        image = Image.open(response)
        image = ImageOps.exif_transpose(image)
        image = np.array(image)
        # Convert to RGB PIL Image for model input
        rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        img = Image.fromarray(rgb)
        # Apply transforms
        img_tensor = self.transform(img).unsqueeze(0).to(torch.device('cpu'))

        # Forward pass through the model
        with torch.no_grad():
            results = self.model(img_tensor)

        # Convert results to NumPy
        output = {}
        for key, value in results.items():
            if isinstance(value, torch.Tensor):
                output[key] = value.cpu().numpy()
            else:
                output[key] = value

        # Return embeddings along with processed images for reference
        return output["kd_global"]

    def process_embeddings_request(self,
                                   finger_embeddings_request: FingerPrintEmbeddingsBaseRequest) -> FingerPrintEmbeddingsBaseResponse:
        try:
            if not finger_embeddings_request:
                self.logger.error("Received null or empty request")
                return FingerPrintEmbeddingsBaseResponse(
                    error=True,
                    success=False,
                    errorMessage="Request cannot be null or empty",
                    fingerPrintEmbeddingsOutput=[]
                )

            if not finger_embeddings_request.fingerPrintEmbeddingsInput:
                self.logger.error("No fingerprint inputs provided in request")
                return FingerPrintEmbeddingsBaseResponse(
                    error=True,
                    success=False,
                    errorMessage="No fingerprint inputs provided",
                    fingerPrintEmbeddingsOutput=[]
                )

            processed_fingerprint_outputs = []

            for finger_input in finger_embeddings_request.fingerPrintEmbeddingsInput:
                try:
                    # Validate required fields
                    if not finger_input.fingerId:
                        self.logger.warning(f"Skipping input missing fingerId: {finger_input}")
                        continue

                    if not finger_input.imageUrl:
                        self.logger.warning(f"Skipping input missing imageUrl for fingerId: {finger_input.fingerId}")
                        continue

                    self.logger.info(f"Processing fingerprint {finger_input.fingerId}")

                    # Process the image
                    fingerprint_embeddings = self.process_image(finger_input.imageUrl)

                    if fingerprint_embeddings is None:
                        self.logger.error(f"Failed to generate embeddings for fingerId {finger_input.fingerId}")
                        continue

                    # Successfully processed
                    processed_fingerprint_outputs.append(
                        FingerPrintEmbeddingsOutput(
                            fingerId=finger_input.fingerId,
                            fingerEmbeddings=fingerprint_embeddings
                        )
                    )
                    self.logger.info(f"Successfully processed fingerprint {finger_input.fingerId}")

                except Exception as e:
                    self.logger.error(
                        f"Error processing fingerprint {getattr(finger_input, 'fingerId', 'unknown')}: {str(e)}")
                    # Continue with next fingerprint even if one fails

            # Check if any fingerprints were successfully processed
            if not processed_fingerprint_outputs:
                self.logger.error("All fingerprint processing failed")
                return FingerPrintEmbeddingsBaseResponse(
                    error=True,
                    success=False,
                    errorMessage="Failed to process any fingerprints",
                    fingerPrintEmbeddingsOutput=[]
                )

            return FingerPrintEmbeddingsBaseResponse(
                error=False,
                success=True,
                fingerPrintEmbeddingsOutput=processed_fingerprint_outputs
            )

        except Exception as e:
            self.logger.error(f"Unexpected error in process_embeddings_request: {str(e)}")
            return FingerPrintEmbeddingsBaseResponse(
                error=True,
                success=False,
                errorMessage=f"Internal server error: {str(e)}",
                fingerPrintEmbeddingsOutput=[]
            )
