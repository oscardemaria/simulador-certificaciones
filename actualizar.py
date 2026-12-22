#!/usr/bin/env python3
"""Actualiza el simulador desde el repositorio de GitHub.

- Si esta carpeta es un clon de git: hace `git pull --ff-only`.
- Si no (por ejemplo, la descargaste como zip): baja la última versión de la rama
  indicada en actualizar.json y reemplaza los archivos. Si el repo es privado, usa el
  token de GITHUB_TOKEN / GH_TOKEN o el de `gh auth login`.
  Tus bancos agregados a mano en app/bancos se conservan y se mantienen en el índice.

  python3 actualizar.py              # actualiza e informa
  python3 actualizar.py --silencioso # para los lanzadores: nunca detiene el arranque
"""
import io, json, os, shutil, subprocess, sys, tempfile, urllib.request, zipfile

BASE = os.path.dirname(os.path.abspath(__file__))
NO_TOCAR = {'.git', 'pdfs', '.venv', 'actualizar.json'}


def log(msg):
    print('[actualizar] ' + msg, flush=True)


def con_git():
    if not os.path.isdir(os.path.join(BASE, '.git')) or not shutil.which('git'):
        return None
    r = subprocess.run(['git', '-C', BASE, 'pull', '--ff-only'], capture_output=True, text=True, timeout=60)
    out = (r.stdout + r.stderr).strip()
    log(out.splitlines()[-1] if out else 'sin cambios')
    return r.returncode == 0


def token():
    for k in ('GITHUB_TOKEN', 'GH_TOKEN'):
        if os.environ.get(k):
            return os.environ[k]
    if shutil.which('gh'):
        try:
            r = subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True, timeout=15)
            if r.returncode == 0 and r.stdout.strip():
                return r.stdout.strip()
        except Exception:
            pass
    return None


def con_zip():
    cfg = json.load(open(os.path.join(BASE, 'actualizar.json'), encoding='utf-8'))
    tk = token()
    url = f"https://api.github.com/repos/{cfg['repo']}/zipball/{cfg.get('rama', 'main')}"
    req = urllib.request.Request(url, headers={**({'Authorization': f'Bearer {tk}'} if tk else {}), 'Accept': 'application/vnd.github+json',
                                               'User-Agent': 'simulador-examenes-actualizar'})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    idx_path = os.path.join(BASE, 'app', 'bancos', 'index.json')
    local_idx = json.load(open(idx_path, encoding='utf-8')) if os.path.exists(idx_path) else []
    with tempfile.TemporaryDirectory() as tmp:
        zipfile.ZipFile(io.BytesIO(data)).extractall(tmp)
        raiz = os.path.join(tmp, os.listdir(tmp)[0])
        for dirpath, dirs, files in os.walk(raiz):
            rel = os.path.relpath(dirpath, raiz)
            if rel.split(os.sep)[0] in NO_TOCAR:
                continue
            os.makedirs(os.path.join(BASE, rel), exist_ok=True)
            for f in files:
                shutil.copy2(os.path.join(dirpath, f), os.path.join(BASE, rel, f))
    nuevo = json.load(open(idx_path, encoding='utf-8'))
    ids = {x['id'] for x in nuevo}
    extra = [x for x in local_idx if x['id'] not in ids and os.path.exists(os.path.join(BASE, 'app', x['ruta'], 'banco.json'))]
    if extra:
        json.dump(nuevo + extra, open(idx_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    log(f"actualizado desde {cfg['repo']} ({cfg.get('rama', 'main')}); {len(extra)} bancos locales conservados.")
    return True


def main():
    silencioso = '--silencioso' in sys.argv
    try:
        ok = con_git()
        if ok is None:
            ok = con_zip()
    except Exception as e:
        log(f'no se pudo actualizar ({e.__class__.__name__}: {e}). Se usa la versión local.')
        ok = False
    if not silencioso and ok is False:
        sys.exit(1)


if __name__ == '__main__':
    main()
