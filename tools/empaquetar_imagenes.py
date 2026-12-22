#!/usr/bin/env python3
"""
Empaqueta las imágenes extraídas (SALIDA_DIR/img/*.jpg).

  python3 -I empaquetar_imagenes.py SALIDA_DIR --packs 4
      -> img-pack-0.json … img-pack-N.json + img-index.json (para publicar junto al simulador)
  python3 -I empaquetar_imagenes.py SALIDA_DIR --portable
      -> banco_portable.json: el mismo banco con cada imagen incrustada como data: URL,
         listo para "Cargar otro banco" en el simulador sin depender de archivos externos.
"""
import argparse, base64, json, os


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dir'); ap.add_argument('--packs', type=int, default=4)
    ap.add_argument('--portable', action='store_true')
    a = ap.parse_args()
    imgdir = os.path.join(a.dir, 'img')
    names = sorted(os.listdir(imgdir))
    b64 = lambda n: base64.b64encode(open(os.path.join(imgdir, n), 'rb').read()).decode()
    if a.portable:
        banco = json.load(open(os.path.join(a.dir, 'banco.json'), encoding='utf-8'))
        conv = lambda p: 'data:image/jpeg;base64,' + b64(p[4:]) if p.startswith('img/') else p
        for q in banco['preguntas']:
            for k in ('imagenes', 'imagenesRespuesta', 'imagenesExplicacion'):
                q[k] = [conv(p) for p in q.get(k, [])]
            for o in q.get('opciones', []):
                if o.get('imagen'): o['imagen'] = conv(o['imagen'])
        out = os.path.join(a.dir, 'banco_portable.json')
        json.dump(banco, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
        print(out, os.path.getsize(out) // 1024, 'KB')
        return
    per = -(-len(names) // a.packs)
    index = {}
    for i in range(a.packs):
        chunk = names[i * per:(i + 1) * per]
        json.dump({n: b64(n) for n in chunk}, open(os.path.join(a.dir, f'img-pack-{i}.json'), 'w'))
        index.update({n: i for n in chunk})
    json.dump(index, open(os.path.join(a.dir, 'img-index.json'), 'w'))
    print(len(names), 'imágenes en', a.packs, 'paquetes')


if __name__ == '__main__':
    main()
