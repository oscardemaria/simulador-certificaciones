#!/usr/bin/env python3
"""
Extrae un banco de preguntas desde un PDF estilo "QUESTION N / A. / Answer: / Explanation:"
a JSON (esquema simulador v1) + imágenes de exhibits.

Uso:
  python3 extraer_pdf.py ENTRADA.pdf SALIDA_DIR --examen "300-410" --titulo "ENARSI"
      [--sin-imagenes] [--dpi 110]

Genera:
  SALIDA_DIR/banco.json         (todas las preguntas)
  SALIDA_DIR/img/qNNN_*.jpg     (exhibits y respuestas gráficas)
  SALIDA_DIR/reporte.txt        (validación: conteos, huecos, problemas)
"""
import argparse, json, os, re, sys, collections
import pdfplumber

Q_RE = re.compile(r'^\s*QUESTION\s+(\d+)\s*$')
OPT_RE = re.compile(r'^\s*([A-H])[\.\)](?:\s+(.*))?$')
ANS_RE = re.compile(r'^\s*(?:Correct\s+)?Answer\s*:\s*([A-H]*)\s*$', re.I)
EXP_RE = re.compile(r'^\s*Explanation\s*:?\s*(.*)$', re.I)
CHOOSE_RE = re.compile(r'\(\s*Choose\s+(two|three|four|five|2|3|4|5)\s*\.?\s*\)', re.I)
NUM = {'two': 2, 'three': 3, 'four': 4, 'five': 5, '2': 2, '3': 3, '4': 4, '5': 5}
NOISE = [re.compile(p, re.I) for p in [
    r'^https?://\S+\s*$']]
NUM_PAGINA = re.compile(r'^\d{1,4}\s*$')  # solo es ruido en el margen: en el cuerpo puede ser parte de un comando
LOGO_SIZES = set()  # tamaños (ancho, alto) en píxeles de logos repetidos que haya que ignorar

# --- Tema/dominio inferido por palabras clave (blueprint ENARSI 300-410) ---
TEMAS = [
    ("2.0 VPN Technologies", "MPLS / L3VPN", r'\bMPLS\b|\bLDP\b|\bVRF\b|L3VPN|route[- ]distinguisher|route[- ]target|\bLSR\b|\bPE\b router|\bCE\b router'),
    ("2.0 VPN Technologies", "DMVPN", r'DMVPN|\bNHRP\b|mGRE|\bspoke\b|\bhub\b|IPsec|tunnel'),
    ("3.0 Infrastructure Security", "AAA / Control de acceso", r'\bAAA\b|TACACS|RADIUS|authenticat|authoriz|accounting'),
    ("3.0 Infrastructure Security", "CoPP / uRPF / ACL / IPv6 FHS", r'CoPP|control[- ]plane|uRPF|unicast RPF|reverse path|RA guard|DHCPv6 guard|source guard|ND inspection|first[- ]hop security|access[- ]list|\bACL\b'),
    ("4.0 Infrastructure Services", "DNA Center / SD-Access", r'DNA Center|Cisco DNA|SD-Access|Assurance|golden image|NETCONF|RESTCONF|YANG'),
    ("4.0 Infrastructure Services", "IP SLA / Object tracking", r'IP SLA|ip sla|\btrack\b|object tracking'),
    ("4.0 Infrastructure Services", "SNMP / Syslog / NetFlow / NTP", r'SNMP|syslog|logging|NetFlow|Flexible NetFlow|\bNTP\b|timestamps|debug|conditional debug|SPAN|IP SLA'),
    ("4.0 Infrastructure Services", "DHCP", r'DHCP'),
    ("1.0 Layer 3 Technologies", "BGP", r'\bBGP\b|\bAS\s?\d|local[- ]preference|\bweight\b|\bMED\b|AS[_ -]path|neighbor .* remote-as'),
    ("1.0 Layer 3 Technologies", "OSPF", r'OSPF|\bLSA\b|\bABR\b|\bASBR\b|stub area|NSSA|area \d'),
    ("1.0 Layer 3 Technologies", "EIGRP", r'EIGRP|feasible successor|\bDUAL\b|stub'),
    ("1.0 Layer 3 Technologies", "Redistribución / Policy Routing", r'redistribut|route[- ]map|prefix[- ]list|policy[- ]based routing|\bPBR\b|administrative distance|distribute-list|route tag'),
    ("1.0 Layer 3 Technologies", "IPv6", r'IPv6'),
]


def inferir_tema(texto):
    for dom, sub, pat in TEMAS:
        if re.search(pat, texto, re.I):
            return dom, sub
    return "Sin clasificar", "General"


def reflow(lineas, ancho=72):
    """Une líneas cortadas por el ancho de página; conserva saltos reales (configs, listas)."""
    out = []
    for l in lineas:
        l = l.rstrip()
        if not l.strip():
            if out and out[-1] != '': out.append('')
            continue
        prev = out[-1] if out else ''
        if prev and len(prev.split('\n')[-1]) >= ancho and not prev.endswith(':') and '%' not in l and not re.match(r'^\s*([-•+*]|\d+\.|[A-Z][\w-]*[#>(])', l):
            out[-1] = prev + ' ' + l.strip()
        else:
            out.append(l.strip())
    return '\n'.join(out).strip()


def es_ruido(t):
    return any(p.search(t) for p in NOISE)


def stream(pdf_path, carpeta_img, dpi, con_img):
    """Recorre el PDF y produce una secuencia ordenada de ('txt', linea) / ('img', bbox, page)."""
    with pdfplumber.open(pdf_path) as pdf:
        for pn, page in enumerate(pdf.pages, start=1):
            items = []
            for l in page.extract_text_lines():
                t = l['text'].rstrip()
                margen = l['top'] < page.height * .12 or l['bottom'] > page.height * .88
                if t and not es_ruido(t.strip()) and not (margen and NUM_PAGINA.match(t.strip())):
                    items.append((l['top'], 'txt', t))
            for im in page.images:
                if tuple(im.get('srcsize', ())) in LOGO_SIZES:
                    continue
                w, h = im['x1'] - im['x0'], im['bottom'] - im['top']
                if w < 30 or h < 15:
                    continue
                items.append(((im['top'] + im['bottom']) / 2, 'img', (im['x0'], im['top'], im['x1'], im['bottom'])))
            items.sort(key=lambda x: x[0])
            for _, kind, val in items:
                yield kind, val, page, pn


def guardar_img(page, bbox, ruta, dpi):
    x0, top, x1, bot = bbox
    x0, top = max(0, x0), max(0, top)
    x1, bot = min(page.width, x1), min(page.height, bot)
    im = page.crop((x0, top, x1, bot)).to_image(resolution=dpi).original.convert('RGB')
    im.save(ruta, 'JPEG', quality=72, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pdf'); ap.add_argument('salida')
    ap.add_argument('--examen', default=''); ap.add_argument('--titulo', default='')
    ap.add_argument('--dpi', type=int, default=110)
    ap.add_argument('--sin-imagenes', action='store_true')
    ap.add_argument('--aprobacion', type=int, default=82, help='%% de aprobación por defecto')
    ap.add_argument('--minutos', type=int, default=90, help='tiempo por defecto')
    ap.add_argument('--registrar', metavar='INDEX_JSON',
                    help='agrega/actualiza el banco en app/bancos/index.json para que el simulador lo muestre')
    a = ap.parse_args()
    os.makedirs(os.path.join(a.salida, 'img'), exist_ok=True)

    preguntas, cur, estado, opt = [], None, None, None
    img_count = collections.Counter()

    def cerrar():
        if cur:
            preguntas.append(cur)

    for kind, val, page, pn in stream(a.pdf, a.salida, a.dpi, not a.sin_imagenes):
        if kind == 'txt':
            line = val
            m = Q_RE.match(line)
            if m:
                cerrar()
                cur = {'n': int(m.group(1)), 'pagina': pn, 'stem': [], 'opts': [], 'ans': None,
                       'exp': [], 'exhibits': [], 'ans_imgs': [], 'exp_imgs': [], 'dragdrop': False}
                estado, opt = 'stem', None
                continue
            if cur is None:
                continue
            m = ANS_RE.match(line)
            if m and estado in ('stem', 'opts'):
                cur['ans'] = m.group(1).upper(); estado = 'ans'; continue
            m = EXP_RE.match(line)
            if m and estado in ('ans', 'stem', 'opts'):
                estado = 'exp'
                if m.group(1): cur['exp'].append(m.group(1))
                continue
            if estado in ('stem', 'opts'):
                m = OPT_RE.match(line)
                if m and (estado == 'opts' or m.group(1) == 'A'):
                    letra = m.group(1)
                    esperado = chr(ord('A') + len(cur['opts']))
                    if letra == esperado:
                        cur['opts'].append([letra, (m.group(2) or '').strip(), None]); estado = 'opts'; continue
                if estado == 'opts':
                    cur['opts'][-1][1] += '\n' + line.strip()
                else:
                    if re.match(r'^\s*Drag and Drop Question', line, re.I):
                        cur['dragdrop'] = True
                    else:
                        cur['stem'].append(line.strip())
            elif estado == 'exp':
                cur['exp'].append(line.rstrip())
            elif estado == 'ans':
                cur['exp'].append(line.rstrip())
        else:
            if cur is None:
                continue
            img_count[cur['n']] += 1
            nombre = f"q{cur['n']:04d}_{img_count[cur['n']]}.jpg"
            if not a.sin_imagenes:
                guardar_img(page, val, os.path.join(a.salida, 'img', nombre), a.dpi)
            if estado == 'opts' and cur['opts'][-1][2] is None and not cur['opts'][-1][1]:
                cur['opts'][-1][2] = 'img/' + nombre   # opción gráfica (A. + imagen)
            else:
                dest = {'stem': 'exhibits', 'opts': 'exhibits', 'ans': 'ans_imgs', 'exp': 'exp_imgs'}[estado]
                cur[dest].append('img/' + nombre)
    cerrar()

    # --- construir JSON + validación ---
    out, problemas = [], []
    for q in preguntas:
        stem = reflow(q['stem'])
        exp = reflow(q['exp'])
        ans = list(q['ans'] or '')
        letras = [o[0] for o in q['opts']]
        if re.search(r'LAB SIMULATION|^Simulation\b', stem, re.I | re.M):
            tipo = 'laboratorio'
        elif q['dragdrop'] or (not q['opts'] and not ans):
            tipo = 'arrastrar'
        elif len(ans) > 1:
            tipo = 'multiple'
        else:
            tipo = 'unica'
        m = CHOOSE_RE.search(stem)
        req = NUM[m.group(1).lower()] if m else max(1, len(ans))
        dom, sub = inferir_tema(stem + ' ' + ' '.join(o[1] for o in q['opts']) + ' ' + exp[:400])
        item = {
            'id': f"{a.examen or 'Q'}-{q['n']:04d}",
            'numero': q['n'],
            'tipo': tipo,
            'enunciado': stem,
            'imagenes': q['exhibits'],
            'opciones': [dict({'id': l, 'texto': reflow(t.split('\n'))}, **({'imagen': im} if im else {})) for l, t, im in q['opts']],
            'correctas': ans,
            'seleccionesRequeridas': req if tipo in ('unica', 'multiple') else 0,
            'explicacion': exp,
            'imagenesRespuesta': q['ans_imgs'],
            'imagenesExplicacion': q['exp_imgs'],
            'tema': dom, 'subtema': sub, 'temaInferido': True,
            'fuente': {'archivo': os.path.basename(a.pdf), 'pagina': q['pagina']},
        }
        # validaciones
        if tipo == 'laboratorio':
            if not exp: problemas.append(f"Q{q['n']}: laboratorio sin solución")
        elif tipo != 'arrastrar':
            if not ans: problemas.append(f"Q{q['n']}: sin respuesta")
            if any(x not in letras for x in ans): problemas.append(f"Q{q['n']}: respuesta {''.join(ans)} fuera de opciones {''.join(letras)}")
            if len(letras) < 2: problemas.append(f"Q{q['n']}: menos de 2 opciones")
            vacias = [o[0] for o in q['opts'] if not o[1] and not o[2]]
            if vacias and not a.sin_imagenes: problemas.append(f"Q{q['n']}: opciones sin texto ni imagen {''.join(vacias)}")
            if m and req != len(ans): problemas.append(f"Q{q['n']}: pide elegir {req} pero la clave tiene {len(ans)}")
        else:
            if not q['ans_imgs']: problemas.append(f"Q{q['n']}: arrastrar sin imagen de respuesta")
        if re.search(r'exhibit', stem, re.I) and not q['exhibits']:
            problemas.append(f"Q{q['n']}: menciona exhibit pero no se detectó imagen")
        if not stem and not q['exhibits']: problemas.append(f"Q{q['n']}: enunciado vacío")
        out.append(item)

    nums = [q['numero'] for q in out]
    faltan = [i for i in range(1, max(nums) + 1) if i not in set(nums)] if nums else []
    dup = [k for k, v in collections.Counter(nums).items() if v > 1]
    banco = {
        'formato': 'simulador-examenes/v1',
        'examen': {'codigo': a.examen, 'titulo': a.titulo, 'fuente': os.path.basename(a.pdf),
                   'puntajeAprobacion': a.aprobacion, 'tiempoMinutos': a.minutos},
        'preguntas': out,
    }
    with open(os.path.join(a.salida, 'banco.json'), 'w', encoding='utf-8') as f:
        json.dump(banco, f, ensure_ascii=False, indent=1)
    tipos = collections.Counter(q['tipo'] for q in out)
    temas = collections.Counter(q['tema'] for q in out)
    rep = [f"Preguntas extraídas: {len(out)} (numeración 1..{max(nums) if nums else 0})",
           f"Faltantes en numeración: {faltan or 'ninguna'}", f"Duplicadas: {dup or 'ninguna'}",
           f"Por tipo: {dict(tipos)}", f"Por tema (inferido): {dict(temas)}",
           f"Con exhibit: {sum(1 for q in out if q['imagenes'])}",
           f"Problemas ({len(problemas)}):"] + ['  ' + p for p in problemas]
    open(os.path.join(a.salida, 'reporte.txt'), 'w').write('\n'.join(rep) + '\n')
    print('\n'.join(rep[:7])); print(f'(ver reporte.txt, {len(problemas)} problemas)')
    if a.registrar:
        idx_path = os.path.abspath(a.registrar)
        lista = json.load(open(idx_path, encoding='utf-8')) if os.path.exists(idx_path) else []
        ruta = os.path.relpath(os.path.abspath(a.salida), os.path.dirname(os.path.dirname(idx_path))).replace(os.sep, '/') + '/'
        bid = a.examen or os.path.basename(os.path.abspath(a.salida))
        lista = [x for x in lista if x.get('id') != bid] + [{'id': bid, 'titulo': a.titulo, 'ruta': ruta, 'preguntas': len(out)}]
        json.dump(lista, open(idx_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'Registrado en {idx_path} como {bid} -> {ruta}')
    sys.exit(1 if faltan or dup else 0)


if __name__ == '__main__':
    main()
