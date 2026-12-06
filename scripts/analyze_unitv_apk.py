#!/usr/bin/env python3
"""Static inventory for an APK; optionally run JADX and Apktool.

This script does not execute the APK, contact extracted hosts, or bypass app controls.
"""
from __future__ import annotations
import argparse, collections, hashlib, json, re, shutil, subprocess, zipfile
from pathlib import Path

TEXT_EXTS = {".dex", ".xml", ".json", ".txt", ".js", ".html", ".css", ".properties", ".cfg", ".conf"}
APP_PACKAGE = "com.gxgx.daqiandy"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def run_tool(command: list[str], log: Path, timeout: int = 3600) -> dict:
    try:
        proc = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, errors="replace", timeout=timeout, check=False)
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text(proc.stdout, encoding="utf-8")
        return {"available": True, "returncode": proc.returncode, "log": str(log)}
    except FileNotFoundError:
        return {"available": False, "reason": f"Executável não encontrado: {command[0]}"}
    except subprocess.TimeoutExpired as exc:
        log.parent.mkdir(parents=True, exist_ok=True)
        output = exc.stdout or ""
        if isinstance(output, bytes):
            output = output.decode("utf-8", "replace")
        log.write_text(output, encoding="utf-8")
        return {"available": True, "timeout": True, "log": str(log)}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("apk", type=Path)
    p.add_argument("--out", type=Path, default=Path("reports/unitv"))
    p.add_argument("--skip-tools", action="store_true", help="Não executar JADX/Apktool")
    args = p.parse_args()
    apk, out = args.apk.resolve(), args.out.resolve()
    if not apk.is_file():
        p.error(f"APK não encontrado: {apk}")
    out.mkdir(parents=True, exist_ok=True)

    try:
        zf = zipfile.ZipFile(apk)
        bad = zf.testzip()
        if bad:
            raise ValueError(f"Entrada ZIP corrompida: {bad}")
    except (zipfile.BadZipFile, ValueError) as exc:
        p.error(f"APK inválido: {exc}")

    names = zf.namelist()
    counts = collections.Counter()
    assets = []
    fonts = []
    native = []
    dex_strings = []
    package_classes = set()
    urls = set()
    api_paths = set()

    for name in names:
        if name.startswith("res/"):
            counts["res" + (Path(name).suffix.lower() or "[sem extensão]")] += 1
        elif name.startswith("assets/"):
            counts["assets" + (Path(name).suffix.lower() or "[sem extensão]")] += 1
            if Path(name).suffix.lower() in {".json", ".xml", ".svga", ".html", ".htm", ".js", ".css"}:
                assets.append(name)
        elif name.startswith("lib/") and name.endswith(".so"):
            native.append(name)
        if re.search(r"\.(ttf|otf)$", name, re.I):
            fonts.append(name)

    for name in names:
        if Path(name).suffix.lower() not in TEXT_EXTS:
            continue
        try:
            data = zf.read(name)
        except Exception:
            continue
        if name.endswith(".dex"):
            for raw in re.findall(rb"[\x20-\x7e]{5,}", data):
                s = raw.decode("latin-1", "ignore")
                if APP_PACKAGE in s:
                    package_classes.add(s)
                if "http" in s.lower() or "/film-api/" in s or "/v2/open/" in s:
                    dex_strings.append(s)
        else:
            for match in re.findall(rb"https?://[A-Za-z0-9._:/?=&%+-]{5,}", data):
                urls.add(match.decode("latin-1", "ignore"))

    for s in dex_strings:
        for match in re.findall(r"https?://[A-Za-z0-9.-]+(?::\d+)?(?:/[^\\s'\\"<>]*)?", s):
            urls.add(match)
        if "/film-api/" in s or "/v2/open/" in s:
            api_paths.add(s.lstrip("!#$%&'()*+,-./0123456789:;<> "))

    report = {
        "apk": apk.name, "size_bytes": apk.stat().st_size, "sha256": sha256(apk),
        "zip_entries": len(names), "zip_test": "passed",
        "package_hint": APP_PACKAGE, "dex_files": [n for n in names if re.fullmatch(r"classes\\d*\\.dex", n)],
        "resource_counts": dict(sorted(counts.items())), "assets_index": sorted(assets),
        "fonts": sorted(fonts), "native_libraries": sorted(native),
        "app_package_string_samples": sorted(package_classes)[:300],
        "api_path_strings": sorted(api_paths), "url_strings": sorted(urls),
    }
    (out / "inventory.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    tool_results = {}
    if not args.skip_tools:
        apktool_out = out / "apktool"
        jadx_out = out / "jadx"
        tool_results["apktool"] = run_tool(
            ["apktool", "d", "-f", str(apk), "-o", str(apktool_out)],
            out / "apktool.log")
        tool_results["jadx"] = run_tool(
            ["jadx", "--show-bad-code", "-d", str(jadx_out), str(apk)],
            out / "jadx.log")
    report["tool_runs"] = tool_results
    (out / "inventory.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = [
        f"# Inventário: {apk.name}", "",
        f"- SHA-256: `{report['sha256']}`",
        f"- Tamanho: {report['size_bytes']:,} bytes",
        f"- Entradas ZIP: {report['zip_entries']}",
        f"- Pacote indicado: `{APP_PACKAGE}`", "",
        "## Contagens", "",
        "| Categoria | Quantidade |", "|---|---:|",
    ]
    lines += [f"| {k} | {v} |" for k, v in report["resource_counts"].items()]
    lines += ["", "## Fontes", ""] + [f"- `{x}`" for x in report["fonts"]]
    lines += ["", "## Bibliotecas nativas", ""] + [f"- `{x}`" for x in report["native_libraries"]]
    lines += ["", "## Rotas encontradas em strings DEX", ""] + [f"- `{x}`" for x in report["api_path_strings"]]
    lines += ["", "## Execução de ferramentas", "", "```json",
              json.dumps(tool_results, indent=2, ensure_ascii=False), "```", ""]
    (out / "inventory.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Relatórios gravados em: {out}")
    print(json.dumps(tool_results, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
