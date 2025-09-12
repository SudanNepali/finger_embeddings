import os
import tempfile
import requests
from urllib.parse import urlparse

def download_image(path_or_url: str) -> str:
    """
    If path_or_url is a local file path, return it.
    If it's a URL, download the file to temp dir and return the temp path.
    """
    # Case 1: Local file path
    if os.path.exists(path_or_url):
        return os.path.abspath(path_or_url)

    # Case 2: Remote URL
    parsed = urlparse(path_or_url)
    if parsed.scheme in ("http", "https"):
        filename = os.path.basename(parsed.path) or "downloaded_file"

        temp_dir = tempfile.gettempdir()
        file_path = os.path.join(temp_dir, filename)

        response = requests.get(path_or_url, stream=True)
        response.raise_for_status()

        with open(file_path, "wb") as f:
            for chunk in response.iter_content(8192):
                f.write(chunk)

        return file_path

    raise ValueError(f"Invalid path or URL: {path_or_url}")