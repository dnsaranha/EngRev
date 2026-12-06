import express, { type Request, type Response } from "express";
import multer from "multer";
import { APKAnalysisError, analyzeApk } from "./src/analyzer.js";

const app = express();
const PORT = Number(process.env.PORT) || 3000;
const MAX_UPLOAD = 250 * 1024 * 1024;

const upload = multer({
  storage: multer.memoryStorage(),
  limits: { fileSize: MAX_UPLOAD },
}).single("file");

const HOME_HTML = `<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>EngRev</title><style>body{font:16px system-ui;background:#101827;color:#e8eef8;max-width:900px;margin:40px auto;padding:20px}main{background:#1c293b;padding:28px;border-radius:16px}button{background:#4f8cff;color:white;border:0;padding:12px 20px;border-radius:8px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#0b1220;padding:16px;border-radius:8px}</style>
<h1>EngRev — Android RE Toolkit</h1><main><h2>Análise estática de APK</h2><p>Envie um APK próprio ou autorizado para análise.</p>
<form id="f"><input type="file" name="file" accept=".apk" required><br><button>Analisar APK</button></form><pre id="out">Aguardando arquivo…</pre></main>
<script>document.querySelector('#f').onsubmit=async e=>{e.preventDefault();let o=document.querySelector('#out');o.textContent='Analisando…';try{let r=await fetch('/api/analyze',{method:'POST',body:new FormData(e.target)});o.textContent=JSON.stringify(await r.json(),null,2)}catch(x){o.textContent=String(x)}};</script></html>`;

app.get("/", (_req: Request, res: Response) => {
  res.type("html").send(HOME_HTML);
});

app.get("/health", (_req: Request, res: Response) => {
  res.json({ status: "ok", service: "engrev" });
});

app.post("/api/analyze", (req: Request, res: Response) => {
  upload(req, res, (err: unknown) => {
    if (err instanceof multer.MulterError) {
      if (err.code === "LIMIT_FILE_SIZE") {
        return res.status(413).json({ detail: "APK excede 250 MB." });
      }
      return res.status(400).json({ detail: err.message });
    }
    if (err) {
      return res.status(400).json({ detail: "Erro ao receber arquivo." });
    }

    const file = req.file;
    if (!file || !file.originalname || !file.originalname.toLowerCase().endsWith(".apk")) {
      return res.status(400).json({ detail: "Envie um arquivo .apk." });
    }

    if (file.buffer.length < 2 || file.buffer[0] !== 0x50 || file.buffer[1] !== 0x4b) {
      return res.status(400).json({ detail: "Arquivo não parece ser um APK válido." });
    }

    try {
      const result = analyzeApk(file.buffer, file.originalname);
      return res.json(result);
    } catch (exc) {
      if (exc instanceof APKAnalysisError) {
        return res.status(422).json({ detail: exc.message });
      }
      return res.status(500).json({ detail: "Erro interno ao analisar APK." });
    }
  });
});

app.listen(PORT, "0.0.0.0", () => {
  console.log(`EngRev listening on http://0.0.0.0:${PORT}`);
});
