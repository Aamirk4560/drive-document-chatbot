from types import SimpleNamespace

import pytest

import drive

FILE_ID = "1AbCdEfGhIjKlMnOp"


@pytest.mark.parametrize(
    "link",
    [
        f"https://drive.google.com/file/d/{FILE_ID}/view?usp=sharing",
        f"https://drive.google.com/open?id={FILE_ID}",
        f"https://drive.google.com/uc?export=download&id={FILE_ID}",
    ],
)
def test_file_id(link):
    assert drive.file_id(link) == FILE_ID


def test_other_links_are_rejected():
    with pytest.raises(drive.DriveError):
        drive.file_id("https://example.com/file.pdf")


@pytest.mark.parametrize("content, valid", [(b"%PDF-1.7 ...", True), (b"<html>Sign in</html>", False)])
def test_download_checks_for_a_pdf(monkeypatch, content, valid):
    response = SimpleNamespace(ok=True, content=content)
    monkeypatch.setattr(drive.requests, "get", lambda *args, **kwargs: response)
    link = f"https://drive.google.com/file/d/{FILE_ID}/view"
    if valid:
        assert drive.download_pdf(link) == content
    else:
        with pytest.raises(drive.DriveError, match="No PDF"):
            drive.download_pdf(link)
