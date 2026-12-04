"""Local web app. Files are written to a temp file, analysed, and deleted. Nothing is stored."""
from __future__ import annotations
import os, tempfile
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from . import __version__
from .analyze import analyze_file, analyze_text, kind_of

MAX_BYTES = 50 * 1024 * 1024
WEB = os.path.join(os.path.dirname(__file__), "web")
app = FastAPI(title="RealOrRender", version=__version__)


@app.get("/api/health")
def health():
    return {"ok": True, "version": __version__}


@app.post("/api/analyze")
async def analyze(file: UploadFile = File(None), text: str = Form(None), c2pa_only: bool = Form(False)):
    try:
        if text is not None and text.strip():
            return analyze_text(text).to_dict()
        if file is None:
            raise HTTPException(400, "Send a file or text.")
        name = os.path.basename(file.filename or "upload")
        if kind_of(name) == "unknown":
            raise HTTPException(415, "Unsupported file type. Use image, text, PDF, DOCX or video.")
        suffix = os.path.splitext(name)[1]
        fd, tmp = tempfile.mkstemp(suffix=suffix, prefix="ror_")
        try:
            size = 0
            with os.fdopen(fd, "wb") as out:
                while chunk := await file.read(1024 * 1024):
                    size += len(chunk)
                    if size > MAX_BYTES:
                        raise HTTPException(413, "File too large (50 MB limit).")
                    out.write(chunk)
            res = analyze_file(tmp, c2pa_only=c2pa_only)
            res.filename = name
            return res.to_dict()
        finally:
            try: os.remove(tmp)
            except OSError: pass
    except HTTPException:
        raise
    except RuntimeError as e:
        return JSONResponse({"error": str(e)}, status_code=503)
    except Exception as e:
        return JSONResponse({"error": f"Could not analyse this file: {type(e).__name__}"}, status_code=500)


@app.get("/")
def index():
    return FileResponse(os.path.join(WEB, "index.html"))


app.mount("/", StaticFiles(directory=WEB), name="web")
