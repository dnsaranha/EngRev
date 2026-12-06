import zipfile

import pytest

from engrev.analyzer import APKAnalysisError, analyze_apk


def make_apk(path):
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("AndroidManifest.xml", b"binary manifest placeholder")
        z.writestr("classes.dex", b"https://api.example.test/v1")
    return path

def test_analyze_apk_extracts_urls_and_manifest(tmp_path, monkeypatch):
    monkeypatch.setattr("engrev.analyzer.decode_with_apktool", lambda apk, out: (True, "ok"))
    apk = make_apk(tmp_path / "sample.apk")
    decoded = tmp_path / "work" / "decoded"
    decoded.mkdir(parents=True)
    (decoded / "AndroidManifest.xml").write_text('''<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.CAMERA"/>
    <application android:debuggable="true"><activity android:name=".Main" android:exported="true"/></application>
    </manifest>''')
    result = analyze_apk(apk, tmp_path / "work")
    assert result["urls"] == ["https://api.example.test/v1"]
    assert "android.permission.CAMERA" in result["permissions"]
    assert result["summary"]["high"] == 1
    assert result["summary"]["medium"] >= 2

def test_rejects_invalid_apk(tmp_path):
    path = tmp_path / "invalid.apk"
    path.write_text("not a zip")
    with pytest.raises(APKAnalysisError):
        analyze_apk(path, tmp_path / "work")
