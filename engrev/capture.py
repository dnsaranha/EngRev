"""Authorized device proxy configuration and mitmdump lifecycle."""
import os
import shutil
import subprocess
from pathlib import Path


class CaptureError(RuntimeError):
    pass

def adb_devices():
    adb = shutil.which("adb")
    if not adb:
        return []
    p = subprocess.run([adb, "devices"], capture_output=True, text=True, timeout=10, check=False)
    return [line.split("\t")[0] for line in p.stdout.splitlines()[1:] if "\tdevice" in line]

def set_device_proxy(device_id: str, proxy: str):
    adb = shutil.which("adb")
    if not adb:
        raise CaptureError("ADB não encontrado.")
    subprocess.run([adb, "-s", device_id, "shell", "settings", "put", "global", "http_proxy", proxy],
                   capture_output=True, text=True, timeout=15, check=True)

def clear_device_proxy(device_id: str):
    adb = shutil.which("adb")
    if not adb:
        raise CaptureError("ADB não encontrado.")
    subprocess.run([adb, "-s", device_id, "shell", "settings", "put", "global", "http_proxy", ":0"],
                   capture_output=True, text=True, timeout=15, check=True)

def start_capture(output="reports/traffic.jsonl", port=8080):
    exe = shutil.which("mitmdump")
    if not exe:
        raise CaptureError("mitmdump não encontrado; instale o extra traffic.")
    output_path = Path(output).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    addon = Path(__file__).with_name("traffic.py")
    env = os.environ.copy()
    env["ENGREV_TRAFFIC_OUTPUT"] = str(output_path)
    return subprocess.Popen([exe, "--listen-host", "0.0.0.0", "--listen-port", str(port),
                             "-s", str(addon), "--set", f"confdir={Path('artifacts/mitmproxy').resolve()}"],
                            env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def stop_capture(process):
    if process and process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
