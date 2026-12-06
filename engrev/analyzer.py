"""Static APK analysis with safe ZIP inspection and optional Apktool decoding."""
from __future__ import annotations

import re
import shutil
import subprocess
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ANDROID = "{http://schemas.android.com/apk/res/android}"
URL_RE = re.compile(rb"https?://[A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=%-]+", re.IGNORECASE)
SECRET_RE = re.compile(rb"(?i)(api[_-]?key|access[_-]?token|client[_-]?secret)[\\\"' :=]{1,8}[A-Za-z0-9_./+\\-]{12,}")


class APKAnalysisError(Exception):
    """Invalid APK or analysis failure."""

def decode_with_apktool(apk: Path, output: Path) -> tuple[bool, str]:
    exe = shutil.which("apktool")
    if not exe:
        return False, "Apktool não instalado; análise ZIP limitada."
    proc = subprocess.run([exe, "d", "-f", str(apk), "-o", str(output)],
                          capture_output=True, text=True, timeout=180, check=False)
    return proc.returncode == 0, (proc.stderr or proc.stdout)[-2000:]

def analyze_apk(apk_path: str | Path, work_dir: str | Path) -> dict:
    apk, work = Path(apk_path), Path(work_dir)
    if not apk.is_file() or apk.suffix.lower() != ".apk" or not zipfile.is_zipfile(apk):
        raise APKAnalysisError("Informe um APK válido.")
    work.mkdir(parents=True, exist_ok=True)
    decoded = work / "decoded"
    apktool_ok, apktool_log = decode_with_apktool(apk, decoded)
    manifest = decoded / "AndroidManifest.xml"
    permissions, components, urls, findings = set(), [], set(), []
    secret_files = []
    try:
        with zipfile.ZipFile(apk) as z:
            names = z.namelist()
            for name in names:
                if name.endswith((".dex", ".xml", ".json", ".properties", ".txt", ".js", ".html", ".so")):
                    data = z.read(name)
                    urls.update(x.decode("utf-8", "ignore").rstrip(".,);]") for x in URL_RE.findall(data))
                    if SECRET_RE.search(data) or b"-----BEGIN PRIVATE KEY-----" in data:
                        secret_files.append(name)
    except (OSError, zipfile.BadZipFile) as exc:
        raise APKAnalysisError(str(exc)) from exc
    if manifest.is_file():
        try:
            root = ET.parse(manifest).getroot()
            permissions.update(n.get(ANDROID + "name") for n in root.findall("uses-permission") if n.get(ANDROID + "name"))
            app = root.find("application")
            if app is not None:
                for attr, title, severity in [
                    ("debuggable", "Aplicativo em modo debug", "high"),
                    ("allowBackup", "Backup de dados permitido", "low"),
                    ("usesCleartextTraffic", "Tráfego HTTP sem TLS permitido", "medium")]:
                    if app.get(ANDROID + attr) == "true":
                        findings.append({"severity": severity, "title": title, "evidence": attr + "=true"})
                for tag in ("activity", "activity-alias", "service", "receiver", "provider"):
                    for node in app.findall(tag):
                        name, exported = node.get(ANDROID + "name", "sem nome"), node.get(ANDROID + "exported")
                        components.append({"type": tag, "name": name, "exported": exported})
                        if exported == "true":
                            findings.append({"severity": "medium", "title": "Componente exportado", "evidence": f"{tag}: {name}"})
        except ET.ParseError:
            findings.append({"severity": "info", "title": "Manifest não interpretável", "evidence": "XML inválido"})
    else:
        findings.append({"severity": "info", "title": "Manifest binário não decodificado", "evidence": "Instale Apktool"})
    sensitive = ("READ_SMS", "SEND_SMS", "RECORD_AUDIO", "CAMERA", "READ_CONTACTS", "ACCESS_FINE_LOCATION")
    for permission in sorted(permissions):
        if any(p in permission for p in sensitive):
            findings.append({"severity": "medium", "title": "Permissão sensível declarada", "evidence": permission})
    for name in secret_files:
        findings.append({"severity": "high", "title": "Possível segredo embutido", "evidence": name})
    return {"file": apk.name, "size_bytes": apk.stat().st_size,
            "apktool": {"success": apktool_ok, "log": apktool_log},
            "permissions": sorted(permissions), "components": components, "urls": sorted(urls),
            "findings": findings,
            "summary": {level: sum(f["severity"] == level for f in findings) for level in ("high", "medium", "low") } | {"total": len(findings)}}
