"""Minimal W3C WebDriver client for Ladybird (no external deps)."""
import base64
import json
import urllib.request
import urllib.error


class WebDriverError(Exception):
    pass


class LadybirdWebDriver:
    def __init__(self, host="127.0.0.1", port=9515, binary=None):
        self.host = host
        self.port = port
        self.binary = binary
        self.base = f"http://{host}:{port}"
        self.session_id = None
        self._proc = None

    # ---- lifecycle ----
    def start(self, timeout=10):
        if self.binary:
            import subprocess, time
            self._proc = subprocess.Popen(
                [self.binary, f"--port={self.port}"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            import time
            for _ in range(timeout * 10):
                try:
                    self.status()
                    return
                except Exception:
                    time.sleep(0.1)
            raise WebDriverError("driver did not become ready")

    def stop(self):
        if self.session_id:
            try:
                self._request("DELETE", f"/session/{self.session_id}")
            except Exception:
                pass
            self.session_id = None
        if self._proc:
            self._proc.terminate()
            self._proc = None

    def status(self):
        return self._request("GET", "/status")

    def new_session(self, capabilities=None):
        caps = capabilities or {"alwaysMatch": {"browserName": "ladybird"}}
        body = {"capabilities": caps}
        r = self._request("POST", "/session", body)
        self.session_id = r["value"]["sessionId"]
        return self.session_id

    # ---- commands ----
    def navigate(self, url):
        self._require_session()
        return self._request("POST", f"/session/{self.session_id}/url", {"url": url})

    def title(self):
        self._require_session()
        return self._request("GET", f"/session/{self.session_id}/title")["value"]

    def current_url(self):
        self._require_session()
        return self._request("GET", f"/session/{self.session_id}/url")["value"]

    def screenshot(self, path=None):
        self._require_session()
        b64 = self._request("GET", f"/session/{self.session_id}/screenshot")["value"]
        data = base64.b64decode(b64)
        if path:
            with open(path, "wb") as f:
                f.write(data)
        return data

    def execute_script(self, script, args=None):
        self._require_session()
        body = {"script": script, "args": args or []}
        return self._request("POST", f"/session/{self.session_id}/execute/sync", body)["value"]

    def page_source(self):
        self._require_session()
        return self._request("GET", f"/session/{self.session_id}/source")["value"]

    def find_element(self, using, value):
        self._require_session()
        body = {"using": using, "value": value}
        r = self._request("POST", f"/session/{self.session_id}/element", body)
        return r["value"]["element-6066-11e4-a52e-4f735466cecf"]

    def _require_session(self):
        if not self.session_id:
            raise WebDriverError("no active session; call new_session()")

    def _request(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method)
        if data is not None:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = resp.read()
        except urllib.error.HTTPError as e:
            raw = e.read()
            try:
                err = json.loads(raw)
                raise WebDriverError(err.get("value", {}).get("message", str(e)))
            except json.JSONDecodeError:
                raise WebDriverError(str(e))
        except Exception as e:
            raise WebDriverError(str(e))
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {"value": raw.decode(errors="replace")}
