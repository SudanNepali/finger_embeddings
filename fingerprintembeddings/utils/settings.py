import os

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
# CONTENT_DIR = os.path.join(ROOT_DIR, "models")



import os

class Settings:
    def __init__(self, content_dir):
        self.content_dir = content_dir

    def get_code_former_dir(self):
        return os.path.join(self.content_dir, "CodeFormer")

    def get_gfpgan_dir(self):
        return os.path.join(self.content_dir, "GFPGAN")

    def get_swinir_dir(self):
        return os.path.join(self.content_dir, "SwinIR")

    def get_restorer_dir(self):
        return os.path.join(self.content_dir, "Restormer")

    def get_temp_input_dir(self):
        return os.path.join(self.content_dir, "temp_inputs")

    def get_restorer_model_paths(self):
        return [
    os.path.join(self.get_restorer_dir(), "Denoising/pretrained_models/real_denoising.pt"),
    os.path.join(self.get_restorer_dir(), "Defocus_Deblurring/pretrained_models/single_image_defocus_deblurring.pt"),
    os.path.join(self.get_restorer_dir(), "Motion_Deblurring/pretrained_models/motion_deblurring.pt"),
    os.path.join(self.get_restorer_dir(), "Deraining/pretrained_models/deraining.pt")
]
    def get_swinir_model_path(self):
        return os.path.join(self.get_swinir_dir(), "experiments/pretrained_models/003_realSR_BSRGAN_DFO_s64w8_SwinIR-M_x2_GAN.pth")


GOOD_QUALITY_BLUR_THRESHOLD = 100.0
GOOD_QUALITY_NOISE_THRESHOLD = 10.0
BLUR_THRESHOLD = 50.0
NOISE_THRESHOLD = 20.0
MAX_IMAGE_DIM = 1024
TILE_SIZE = 256
TILE_OVERLAP = 8
SWINIR_SCALE = 2
CODEFORMER_W = 0.5
GFPGAN_SCALE = 2