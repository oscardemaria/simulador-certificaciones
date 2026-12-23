#!/usr/bin/env python3
"""Valida todos los bancos de app/bancos: índice, ids únicos, claves dentro de las opciones e imágenes existentes.
Uso: python3 tools/validar_bancos.py            (sale con código 1 si hay errores)
     python3 tools/validar_bancos.py --indice   (además actualiza código, título y cantidad en index.json)"""
import json, os, sys

APP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'app')
errores, total = [], 0
indice = json.load(open(os.path.join(APP, 'bancos', 'index.json'), encoding='utf-8'))
for it in indice:
    base = os.path.join(APP, it['ruta'])
    ruta = os.path.join(base, 'banco.json')
    if not os.path.isfile(ruta):
        errores.append(f"{it['id']}: falta {ruta}"); continue
    b = json.load(open(ruta, encoding='utf-8'))
    qs = b.get('preguntas', [])
    total += len(qs)
    ids = [q.get('id') for q in qs]
    if len(ids) != len(set(ids)):
        errores.append(f"{it['id']}: ids repetidos")
    for q in qs:
        imgs = list(q.get('imagenes', [])) + list(q.get('imagenesRespuesta', [])) + list(q.get('imagenesExplicacion', []))
        imgs += [o['imagen'] for o in q.get('opciones', []) if o.get('imagen')]
        for p in imgs:
            if not p.startswith('data:') and not os.path.isfile(os.path.join(base, p)):
                errores.append(f"{it['id']} {q.get('id')}: falta imagen {p}")
        if q.get('tipo') in ('unica', 'multiple'):
            letras = {o['id'] for o in q.get('opciones', [])}
            if q.get('correctas') and not set(q['correctas']) <= letras:
                errores.append(f"{it['id']} {q.get('id')}: clave fuera de opciones")
        if q.get('pares'):
            es_p = (q.get('es') or {}).get('pares') or q['pares']
            if q.get('tipo') != 'arrastrar' or len(es_p) != len(q['pares']) or not all(x.get('elemento') and x.get('destino') for x in q['pares'] + es_p):
                errores.append(f"{it['id']} {q.get('id')}: pares mal formados")
    labs = sum(q.get('tipo') == 'laboratorio' for q in qs)
    ficha = {'titulo': b['examen'].get('titulo') or it.get('titulo', ''), 'preguntas': len(qs), **({'laboratorios': labs} if labs else {})}
    if '--indice' in sys.argv:
        it.update(ficha)
    elif it.get('preguntas', len(qs)) != len(qs):
        errores.append(f"{it['id']}: index.json dice {it['preguntas']} preguntas y hay {len(qs)}; ejecuta con --indice")
    print(f"{it['id']:<20} {len(qs):>5} preguntas")
if '--indice' in sys.argv:
    with open(os.path.join(APP, 'bancos', 'index.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(indice, f, ensure_ascii=False, indent=1)
        f.write('\n')
print(f'{len(indice)} bancos, {total} preguntas, {len(errores)} errores')
for e in errores[:50]:
    print('  ' + e)
sys.exit(1 if errores else 0)
