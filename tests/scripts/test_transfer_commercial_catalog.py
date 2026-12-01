import hashlib
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest
from botocore.response import StreamingBody
from urllib3.response import HTTPResponse

from scripts import transfer_commercial_catalog as catalog


@pytest.mark.parametrize(
    ("release_overrides", "error"),
    [
        ({}, None),
        ({"file_size": 0}, "R2 size mismatch"),
        ({"sha256_hash": "0" * 64}, "R2 SHA-256 mismatch"),
    ],
    ids=["matching-release", "wrong-size", "wrong-sha256"],
)
def test_verify_storage_reads_and_closes_streaming_body(
    monkeypatch, release_overrides, error
):
    chunk_size = 1024 * 1024
    payload = b"a" * chunk_size + b"second chunk"
    raw_response = HTTPResponse(body=BytesIO(payload), preload_content=False)
    read = Mock(wraps=raw_response.read)
    monkeypatch.setattr(raw_response, "read", read)
    close = Mock(wraps=raw_response.close)
    monkeypatch.setattr(raw_response, "close", close)
    body = StreamingBody(raw_response, len(payload))
    client = Mock(spec=["get_object"])
    client.get_object.return_value = {"Body": body, "ContentLength": len(payload)}
    release = {
        "original_filename": "release.zip",
        "storage_key": "releases/test-release",
        "file_size": len(payload),
        "sha256_hash": hashlib.sha256(payload).hexdigest(),
        **release_overrides,
    }
    monkeypatch.setattr(catalog, "release_rows", lambda: iter([release]))
    monkeypatch.setattr(
        catalog, "R2StorageService", lambda: SimpleNamespace(client=client)
    )
    monkeypatch.setattr(catalog.settings, "R2_BUCKET_NAME", "test-bucket")

    if error is None:
        catalog.verify_storage()
    else:
        with pytest.raises(catalog.TransferError, match=error):
            catalog.verify_storage()

    client.get_object.assert_called_once_with(
        Bucket="test-bucket", Key=release["storage_key"]
    )
    assert read.call_args_list == [call(chunk_size)] * 3
    close.assert_called_once_with()
