"""Tests for the download and the data fingerprints (D64).

A broken connection must never leave a half file that looks complete, and a raw
file that differs from the published fingerprints must stop the run.
Run from the project root:
    .venv\\Scripts\\python -m pytest
"""
import http.server
import threading

import pandas as pd
import pytest

import sbdata

BODY = b'[{"id": 1}]' * 1000


def serve(send_all: bool):
    """A local web server that sends BODY, or promises it all and closes after a part."""

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Length", str(len(BODY)))
            self.end_headers()
            self.wfile.write(BODY if send_all else BODY[:500])
            self.wfile.flush()
            self.close_connection = True

        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}"


def test_a_cut_off_download_is_not_kept(tmp_path, monkeypatch):
    # Python's urlopen does not raise when the server closes early (D64), so the size must be checked.
    monkeypatch.setattr(sbdata, "RETRY_WAITS", (0, 0))
    server, url = serve(send_all=False)
    try:
        with pytest.raises(ConnectionError):
            sbdata.download_file("events/1.json", raw_dir=tmp_path, base_url=url)
    finally:
        server.shutdown()
    assert not (tmp_path / "events/1.json").exists()


def test_a_whole_download_is_kept(tmp_path):
    server, url = serve(send_all=True)
    try:
        assert sbdata.download_file("events/1.json", raw_dir=tmp_path, base_url=url)
    finally:
        server.shutdown()
    assert (tmp_path / "events/1.json").read_bytes() == BODY


def test_the_manifest_stops_on_a_changed_file(tmp_path):
    raw, out = tmp_path / "raw", tmp_path / "manifest.csv"
    (raw / "events").mkdir(parents=True)
    (raw / "events/1.json").write_bytes(b"[1]")
    sbdata.write_manifest(raw, out)

    (raw / "events/2.json").write_bytes(b"[2]")  # a new file (a new league) is allowed
    assert len(sbdata.write_manifest(raw, out)) == 2

    published = out.read_bytes()
    (raw / "events/1.json").write_bytes(b"[")  # cut off
    with pytest.raises(ValueError, match="events/1.json"):
        sbdata.write_manifest(raw, out)
    assert out.read_bytes() == published  # the published fingerprints are not overwritten
    assert list(pd.read_csv(out)["path"]) == ["events/1.json", "events/2.json"]
