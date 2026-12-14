import json, os, socket
from pathlib import Path

class BlenderClient:
    def __init__(self, host="127.0.0.1", port=None, timeout=600):
        if host not in ("127.0.0.1", "localhost"):
            raise ValueError("FaceFit only supports a local Blender instance")
        host = "127.0.0.1"
        if port is None:
            port = int(os.environ.get("FACEFIT_PORT", "9886"))
        self.token_path = Path(os.environ.get("FACEFIT_TOKEN_FILE") or
                               Path.home() / ".facefit" / f"bridge-{port}.token")
        self.addr, self.timeout, self.sock, self.f = (host, port), timeout, None, None

    def _conn(self):
        if self.sock is None:
            self.sock = socket.create_connection(self.addr, timeout=self.timeout)
            self.f = self.sock.makefile("rwb")
        return self.f

    def call(self, cmd, **args):
        token = self.token_path.read_text(encoding="ascii").strip()
        f = self._conn()
        f.write((json.dumps({"cmd": cmd, "args": args, "token": token}) + "\n").encode()); f.flush()
        line = f.readline()
        if not line:
            self.sock = None; raise ConnectionError("Blender closed the connection")
        r = json.loads(line)
        if not r["ok"]:
            raise RuntimeError(r["error"] + "\n" + r.get("trace", ""))
        return r["result"]

    def shutdown(self):
        try:
            self.call("shutdown")
        finally:
            if self.f:
                self.f.close()
            if self.sock:
                self.sock.close()
            self.f = self.sock = None
