"""Download of publicly shared PDF files from Google Drive."""

import re

import requests

DOWNLOAD_URL = "https://drive.usercontent.google.com/download"


class DriveError(RuntimeError):
    """Raised when a file cannot be downloaded."""


def file_id(link: str) -> str:
    match = re.search(r"/d/([\w-]{10,})|[?&]id=([\w-]{10,})", link)
    if not match:
        raise DriveError("This is not a Google Drive file link.")
    return match[1] or match[2]


def download_pdf(link: str) -> bytes:
    params = {"id": file_id(link), "export": "download", "confirm": "t"}
    try:
        response = requests.get(DOWNLOAD_URL, params=params, timeout=60)
    except requests.RequestException as error:
        raise DriveError("Google Drive could not be reached.") from error
    # Google answers with a web page when a file is private, deleted or not a file.
    if not response.ok or b"%PDF" not in response.content[:1024]:
        raise DriveError("No PDF found. Check that anyone with the link can view the file.")
    return response.content
