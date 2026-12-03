"""Expose the three local components to Spec Kit for one CLI invocation."""
import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import BytesIO
import json
import os
from pathlib import Path
import ssl
import subprocess
import tempfile
import threading
from zipfile import ZipFile

import yaml

HERE = Path(__file__).resolve().parent
CATALOGS = {"extension": "SPECKIT_CATALOG_URL", "preset": "SPECKIT_PRESET_CATALOG_URL",
            "workflow": "SPECKIT_WORKFLOW_CATALOG_URL"}


CONTENTS = {
    "extension": ["extension.yml", "commands/speckit.sdlc.brief.md",
                  "commands/speckit.sdlc.verify.md", "scripts/brief.py",
                  "commands/speckit.sdlc.release.md", "scripts/release.py",
                  "commands/speckit.sdlc.learn.md", "scripts/learn.py",
                  "scripts/acceptance.py", "scripts/readiness.py", "scripts/verify.py"],
    "preset": ["preset.yml", "templates/brief-link.md"],
    "workflow": ["workflow.yml"],
}


def assets(url):
    manifest = yaml.safe_load((HERE / "bundle.yml").read_text())
    if set(manifest["provides"]) != {kind + "s" for kind in CATALOGS}:
        raise ValueError("Expected only extensions, presets and workflows")
    files = {}
    for kind in CATALOGS:
        root = HERE.parent / kind
        component = yaml.safe_load((root / f"{kind}.yml").read_text())[kind]
        pin, = manifest["provides"][kind + "s"]
        if any(pin[key] != component[key] for key in ("id", "version")):
            raise ValueError(f"{kind} does not match bundle pin")
        payload = BytesIO()
        with ZipFile(payload, "w") as archive:
            for name in CONTENTS[kind]:
                path = root / name
                if path.resolve() != path:
                    raise ValueError(f"Unexpected symlink: {path}")
                archive.write(path, name)
        files[f"/{kind}.zip"] = payload.getvalue()
        entry = dict(component, sha256=hashlib.sha256(payload.getvalue()).hexdigest(),
                     download_url=f"{url}/{kind}.zip")
        if kind == "workflow":
            entry["url"] = entry.pop("download_url")
        data = {"schema_version": "1.0", kind + "s": {pin["id"]: entry}}
        files[f"/{kind}.json"] = json.dumps(data).encode()
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["validate", "install", "refresh"])
    action = parser.parse_args().action

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in files:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Length", str(len(files[self.path])))
            self.end_headers()
            self.wfile.write(files[self.path])

    with tempfile.TemporaryDirectory() as tmp, HTTPServer(("127.0.0.1", 0), Handler) as server:
        cert, keyfile = Path(tmp) / "cert.pem", Path(tmp) / "key.pem"
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                        "-days", "1", "-subj", "/CN=127.0.0.1", "-addext",
                        "subjectAltName=IP:127.0.0.1", "-keyout", keyfile, "-out", cert],
                       check=True, stderr=subprocess.PIPE)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(cert, keyfile)
        server.socket = context.wrap_socket(server.socket, server_side=True)
        url = f"https://127.0.0.1:{server.server_port}"
        files = assets(url)
        env = dict(os.environ, SSL_CERT_FILE=str(cert))
        for kind, key in CATALOGS.items():
            env[key] = f"{url}/{kind}.json"
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            cli = ["specify", "bundle"]
            subprocess.run([*cli, "validate", "--path", HERE], env=env, check=True)
            if action != "validate":
                flags = ["--refresh"] if action == "refresh" else []
                subprocess.run([*cli, "install", HERE, *flags], env=env, check=True)
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"{exc.cmd[0]} failed with exit code {exc.returncode}") from exc
