"""FastAPI web interface for APK analysis."""
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse

from .analyzer import APKAnalysisError, analyze_apk

app = FastAPI(title="EngRev", version="0.1.0")
MAX_UPLOAD = 250 * 1024 * 1024


@app.get("/", response_class=HTMLResponse)
def home():
    return HTMLResponse("""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>EngRev</title><style>body{font:16px system-ui;background:#101827;color:#e8eef8;max-width:900px;margin:40px auto;padding:20px}main{background:#1c293b;padding:28px;border-radius:16px}button{background:#4f8cff;color:white;border:0;padding:12px 20px;border-radius:8px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#0b1220;padding:16px;border-radius:8px}</style>
<h1>EngRev — Android RE Toolkit</h1><main><h2>Análise estática de APK</h2><p>Envie um APK próprio ou autorizado para análise.</p>
<form id="f"><input type="file" name="file" accept=".apk" required><br><button>Analisar APK</button></form><pre id="out">Aguardando arquivo…</pre></main>
<script>document.querySelector('#f').onsubmit=async e=>{e.preventDefault();let o=document.querySelector('#out');o.textContent='Analisando…';try{let r=await fetch('/api/analyze',{method:'POST',body:new FormData(e.target)});o.textContent=JSON.stringify(await r.json(),null,2)}catch(x){o.textContent=String(x)}};</script></html>""")

@app.get("/health")
def health():
    return {"status": "ok", "service": "engrev"}

@app.post("/api/analyze")
async def analyze(file: UploadFile = File(...)):  # noqa: B008
    if not file.filename or not file.filename.lower().endswith(".apk"):
        raise HTTPException(400, "Envie um arquivo .apk.")
    data = await file.read(MAX_UPLOAD + 1)
    if len(data) > MAX_UPLOAD:
        raise HTTPException(413, "APK excede 250 MB.")
    if not data.startswith(b"PK"):
        raise HTTPException(400, "Arquivo não parece ser um APK válido.")
    with tempfile.TemporaryDirectory(prefix="engrev-") as tmp:
        apk = Path(tmp) / "upload.apk"
        apk.write_bytes(data)
        try:
            return analyze_apk(apk, Path(tmp) / "work")
        except APKAnalysisError as exc:
            raise HTTPException(422, str(exc)) from exc
