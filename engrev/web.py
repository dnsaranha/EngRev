"""FastAPI web interface for APK analysis."""
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse

from .analyzer import APKAnalysisError, analyze_apk

app = FastAPI(title="EngRev", version="0.2.0")
MAX_UPLOAD = 250 * 1024 * 1024


@app.get("/", response_class=HTMLResponse)
def home():
    return HTMLResponse("""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>EngRev</title>
<style>
body{font:16px system-ui;background:#101827;color:#e8eef8;max-width:900px;margin:40px auto;padding:20px}
main{background:#1c293b;padding:28px;border-radius:16px}
button{background:#4f8cff;color:white;border:0;padding:12px 20px;border-radius:8px;cursor:pointer}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#0b1220;padding:16px;border-radius:8px}
#error{color:#ff9b9b}
</style></head>
<body><h1>EngRev — Android RE Toolkit</h1><main>
<h2>Análise estática de APK</h2><p>Envie um APK próprio ou autorizado para análise.</p>
<form id="f"><input type="file" name="file" accept=".apk" required><br><br><button id="submit">Analisar APK</button></form>
<p id="error" role="alert"></p><pre id="out">Aguardando arquivo…</pre>
</main>
<script>
const form=document.querySelector('#f'),out=document.querySelector('#out'),error=document.querySelector('#error'),button=document.querySelector('#submit');
form.addEventListener('submit',async event=>{
 event.preventDefault(); error.textContent='';out.textContent='Analisando…';button.disabled=true;
 try{
  const response=await fetch('/api/analyze',{method:'POST',body:new FormData(form)});
  const body=await response.text();
  const type=response.headers.get('content-type')||'';
  let payload;
  if(type.includes('application/json')){try{payload=JSON.parse(body)}catch{throw new Error('O servidor declarou JSON, mas retornou conteúdo inválido.')}} 
  else {const excerpt=body.replace(/<[^>]*>/g,' ').replace(/\\s+/g,' ').trim().slice(0,350);throw new Error('O servidor retornou HTML ou outro formato em vez de JSON (HTTP '+response.status+'). '+excerpt)}
  if(!response.ok)throw new Error(payload.detail||('Falha HTTP '+response.status));
  out.textContent=JSON.stringify(payload,null,2);
 }catch(err){error.textContent=err.message||String(err);out.textContent='A análise não foi concluída. Verifique a mensagem acima e os logs do servidor.'}
 finally{button.disabled=false}
});
</script></body></html>""")


@app.get("/health")
def health():
    return {"status": "ok", "service": "engrev", "version": app.version}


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
