#!/usr/bin/env python3
"""Servidor del simulador. Solo usa la biblioteca estándar de Python 3.8+.

  python3 server.py                      # http://127.0.0.1:8080
  python3 server.py --abrir              # y abre el navegador
  python3 server.py --host 0.0.0.0 --puerto 9000
Variables de entorno equivalentes: HOST, PORT. Si el puerto está ocupado, prueba los 10 siguientes.
"""
import argparse, errno, http.server, os, socketserver, sys, threading, webbrowser
from functools import partial

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(BASE, 'app')


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      '.json': 'application/json; charset=utf-8', '.html': 'text/html; charset=utf-8',
                      '.js': 'text/javascript; charset=utf-8',
                      '.webmanifest': 'application/manifest+json; charset=utf-8'}

    def list_directory(self, path):
        self.send_error(404)
        return None

    def end_headers(self):
        self.send_header('X-Content-Type-Options', 'nosniff')
        if self.path.split('?')[0].endswith(('.json', '.html', '/')):
            self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def log_message(self, fmt, *args):
        if os.environ.get('SIM_LOG'):
            super().log_message(fmt, *args)


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = sys.platform != 'win32'   # en Windows permitiría dos servidores en el mismo puerto


def abrir(url):
    """Abre el navegador; en WSL usa el de Windows."""
    try:
        if sys.platform.startswith('linux') and 'microsoft' in open('/proc/version').read().lower():
            for cmd in (['wslview', url], ['cmd.exe', '/c', 'start', '', url]):
                try:
                    import subprocess
                    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    return
                except OSError:
                    continue
        webbrowser.open(url)
    except Exception:
        print(f'Abre {url} en tu navegador.')


def main():
    ap = argparse.ArgumentParser(description='Simulador de exámenes')
    ap.add_argument('--host', default=os.environ.get('HOST', '127.0.0.1'))
    ap.add_argument('--puerto', type=int, default=int(os.environ.get('PORT', '8080')))
    ap.add_argument('--abrir', action='store_true', help='abre el navegador al iniciar')
    a = ap.parse_args()
    if not os.path.isfile(os.path.join(ROOT, 'index.html')):
        sys.exit(f'No se encontró {ROOT}/index.html')
    srv = None
    for port in range(a.puerto, a.puerto + 11):
        try:
            srv = Server((a.host, port), partial(Handler, directory=ROOT))
            break
        except OSError as e:
            if e.errno not in (errno.EADDRINUSE, getattr(errno, 'WSAEADDRINUSE', -1), 10048, 13):
                raise
    if srv is None:
        sys.exit(f'Los puertos {a.puerto}-{a.puerto + 10} están ocupados. Usa --puerto.')
    shown = 'localhost' if a.host in ('0.0.0.0', '127.0.0.1', '', '::') else a.host
    url = f'http://{shown}:{srv.server_address[1]}/'
    print(f'Simulador en {url}  (Ctrl+C para salir)', flush=True)
    if a.abrir:
        threading.Timer(0.8, abrir, args=(url,)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print('\nServidor detenido.')
    finally:
        srv.server_close()


if __name__ == '__main__':
    main()
