import os, pytest
from realorrender.report import band, Result, DISCLAIMER
from realorrender.analyze import kind_of, analyze_file

def test_bands():
    assert band(None) == "not scored"
    assert band(0.1) == "low" and band(0.45) == "inconclusive" and band(0.9) == "elevated"

def test_kind_of():
    assert kind_of("a.PNG") == "image" and kind_of("a.pdf") == "pdf" and kind_of("a.mp4") == "video" and kind_of("a.xyz") == "unknown"

def test_result_text_has_honesty_lines():
    t = Result(kind="image", ai_likelihood=0.2).finalize().to_text()
    assert "can be wrong" in t and "Benchmark" in t and "accuse" in DISCLAIMER

def test_unknown_type():
    r = analyze_file(__file__.replace("test_basic.py", "__init__.py")) if os.path.exists(__file__.replace("test_basic.py", "__init__.py")) else None
    assert r is None or r.kind in ("unknown",)

def test_c2pa_absent_is_not_ai(tmp_path):
    from PIL import Image
    from realorrender.provenance import check_c2pa
    p = tmp_path / "x.jpg"; Image.new("RGB", (32, 32), "red").save(p)
    pr = check_c2pa(str(p))
    assert not pr.present and not pr.declares_ai and "no provenance" in pr.summary.lower()

def test_short_text_not_scored():
    pytest.importorskip("transformers")
    from realorrender.analyze import analyze_text
    r = analyze_text("too short")
    assert r.ai_likelihood is None and r.band == "not scored"

def test_server_health_and_rejects_unknown():
    pytest.importorskip("fastapi"); pytest.importorskip("httpx")
    from fastapi.testclient import TestClient
    from realorrender.server import app
    c = TestClient(app)
    assert c.get("/api/health").json()["ok"] is True
    assert c.post("/api/analyze", files={"file": ("a.exe", b"x")}).status_code == 415
    assert c.get("/manifest.webmanifest").status_code == 200


def test_missing_file_is_one_clean_line(capsys):
    from realorrender.cli import main
    assert main(["check", "/nope/does-not-exist.jpg"]) == 2
    err = capsys.readouterr().err
    assert "No such file" in err and "Traceback" not in err


def test_short_text_band():
    from realorrender.report import band
    assert band(0.99, "text", 75) == "not enough text to tell"
    assert band(0.99, "text", 200) == "elevated"
    assert band(0.99, "image") == "elevated"
