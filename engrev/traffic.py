"""mitmproxy addon writing observed HTTP flow metadata to JSONL."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path

class EngRevCapture:
    def __init__(self, output=None):
        self.output = Path(output or os.environ.get("ENGREV_TRAFFIC_OUTPUT", "reports/traffic.jsonl"))
        self.output.parent.mkdir(parents=True, exist_ok=True)
    def response(self, flow):
        req, resp = flow.request, flow.response
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "method": req.method, "scheme": req.scheme, "host": req.host,
            "port": req.port, "path": req.path, "url": req.pretty_url,
            "request_headers": {k: ("[REDACTED]" if k.lower() in {"authorization", "proxy-authorization", "cookie", "set-cookie"} else v) for k, v in req.headers.items()},
            "request_size": len(req.raw_content or b""),
            "status_code": resp.status_code if resp else None,
            "response_content_type": resp.headers.get("content-type") if resp else None,
            "response_size": len(resp.raw_content or b"") if resp else 0
        }
        with self.output.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")

addons = [EngRevCapture()]
