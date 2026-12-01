#!/usr/bin/env python3
"""One command to run everything that works without a database: python run.py

Builds the store (dist/) and the SAVIA staff demo (savia/.out/demo-site),
then serves both on loopback and opens a start page.
Needs Python 3.10+ only. Ctrl+C stops everything.
"""
import argparse
import functools
import http.server
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEMO = ROOT / "savia" / ".out" / "demo-site"
HOST = "127.0.0.1"

START_PAGE = """<!doctype html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Martha Silva / SAVIA</title>
<style>
:root{color-scheme:light dark;--bg:#faf8f5;--fg:#1c1917;--line:#d6d0c8;--card:#fff;--mute:#6b645c}
@media(prefers-color-scheme:dark){:root{--bg:#161412;--fg:#f3efe9;--line:#3a3530;--card:#201d1a;--mute:#a39b91}}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,sans-serif}
main{max-width:720px;margin:0 auto;padding:40px 16px}
h1{font-size:1.5rem;margin:0 0 24px}
a.card{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 20px;margin:0 0 12px;color:inherit;text-decoration:none}
a.card:hover,a.card:focus-visible{border-color:var(--fg)}
a.card b{display:block;font-size:1.05rem}
a.card span{color:var(--mute);font-size:.9rem}
h2{font-size:.8rem;text-transform:uppercase;letter-spacing:.08em;color:var(--mute);margin:28px 0 8px}
</style>
<main>
<h1>Martha Silva / SAVIA</h1>
<h2>En esta computadora</h2>
<a class="card" href="http://127.0.0.1:{store}/"><b>Tienda</b><span>Catálogo, bolsa y pedido de muestra · puerto {store}</span></a>
<a class="card" href="http://127.0.0.1:{demo}/"><b>SAVIA — app del personal</b><span>Caja, inventario y clientes con datos inventados · entrar como Dueña, Gerente, Vendedora o Bodega</span></a>
<a class="card" href="http://127.0.0.1:{demo}/etiqueta/"><b>Etiquetas</b><span>Impresión de etiquetas</span></a>
<h2>En línea, sin instalar nada</h2>
<a class="card" href="https://martha-silva-preview.martha-silva-denis.workers.dev/"><b>Tienda publicada</b></a>
<a class="card" href="https://savia-demo.jason-suazof.workers.dev/"><b>SAVIA demo publicada</b></a>
</main></html>
"""


def run(cmd):
    print("+", " ".join(cmd), flush=True)
    result = subprocess.run(cmd, cwd=ROOT)
    if result.returncode:
        sys.exit(f"Falló: {' '.join(cmd)}\nVuelva a intentar; si sigue fallando, use: python run.py --no-build")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # Rebuilt files must reach the browser; never reuse a cached copy.
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *args):
        pass


def serve(directory, port):
    handler = functools.partial(Quiet, directory=str(directory))
    try:
        server = http.server.ThreadingHTTPServer((HOST, port), handler)
    except OSError as error:
        sys.exit(f"Puerto {port} ocupado ({error}). Usa --store-port, --demo-port o --start-port.")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store-port", type=int, default=8000)
    parser.add_argument("--demo-port", type=int, default=8876)
    parser.add_argument("--start-port", type=int, default=8080)
    parser.add_argument("--no-build", action="store_true", help="reuse dist/ and the built demo")
    parser.add_argument("--no-open", action="store_true", help="do not open the browser")
    args = parser.parse_args()
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    if sys.version_info < (3, 10):
        sys.exit("Se necesita Python 3.10 o más nuevo.")

    if not args.no_build or not (ROOT / "dist" / "index.html").is_file():
        run([sys.executable, "prepare.py"])
    if not args.no_build or not (DEMO / "index.html").is_file():
        run([sys.executable, "savia/tools/build_demo.py"])

    start_dir = ROOT / "savia" / ".out" / "start"
    start_dir.mkdir(parents=True, exist_ok=True)
    (start_dir / "index.html").write_text(
        START_PAGE.replace("{store}", str(args.store_port)).replace("{demo}", str(args.demo_port)),
        encoding="utf-8")

    servers = [serve(ROOT / "dist", args.store_port), serve(DEMO, args.demo_port), serve(start_dir, args.start_port)]
    url = f"http://{HOST}:{args.start_port}/"
    print(f"\nInicio:  {url}\nTienda:  http://{HOST}:{args.store_port}/\nSAVIA:   http://{HOST}:{args.demo_port}/\n\nCtrl+C para detener.", flush=True)
    if not args.no_open:
        webbrowser.open(url)
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass
    finally:
        for server in servers:
            server.shutdown()


if __name__ == "__main__":
    main()
