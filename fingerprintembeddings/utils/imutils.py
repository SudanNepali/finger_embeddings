import PIL
import cv2
import numpy as np
import pyheif
import requests
from PIL import ImageOps, Image
import numpy.typing as npt
from treeutil.logging import TreeLogger

logger = TreeLogger(__name__)


def avif_to_pil_img(data: bytes | str) -> PIL.Image.Image:
    heif_file = pyheif.read(data)
    image = Image.frombytes(
        heif_file.mode,
        heif_file.size,
        heif_file.data,
        "raw",
        heif_file.mode,
        heif_file.stride,
    )
    return image


def image_read(image_url: str, bgr=False) -> npt.NDArray | None:
    """
    returns: numpy array of image in RGB format
    """
    try:
        img_ext = image_url.split(".")[-1]

        is_avif = False
        if img_ext == "avif":
            is_avif = True

        if ("http" or "https") in image_url:
            if is_avif:
                response = requests.get(image_url, stream=True, verify=False)
                image = avif_to_pil_img(response.content)
            else:
                response = requests.get(image_url, stream=True).raw
                image = Image.open(response)
            image = ImageOps.exif_transpose(image)
            image = np.array(image)
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        else:
            if is_avif:
                image = avif_to_pil_img(image_url)
                image = np.array(image)
                image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            else:
                image = cv2.imread(image_url)
        if bgr:
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        return image
    except Exception as e:
        logger.debug(str(e))
        return None


def draw_img_bbox(image, bbox, color=None, thickness=0.1):
    t, l, b, r = list(map(int, bbox))

    face_width = abs(r - l)
    face_height = abs(b - t)

    if color is None:
        color = (0, 255, 0)

    thickness = max(int(max(face_width, face_height) * thickness), 1)

    draw_img = cv2.rectangle(image, (t, l), (b, r), color, thickness)
    return draw_img