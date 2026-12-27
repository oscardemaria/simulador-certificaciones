# Simulador de exámenes

Simulador de exámenes de certificación que se usa en el navegador. Trae 42 bancos con 4042 preguntas y 65 laboratorios originales sobre temarios de Cisco, Fortinet, Juniper, Nokia, Huawei, MikroTik, Ubiquiti, CompTIA, AWS, Azure y Google Cloud, todas con explicación y versión en español. También permite cargar los tuyos desde un PDF o un JSON.

Creado por **Oscar Demaria** · [LinkedIn](https://ar.linkedin.com/in/oscar-demaria)

**Úsalo en el navegador o instálalo en el celular: [oscardemaria.github.io/simulador-certificaciones](https://oscardemaria.github.io/simulador-certificaciones/)**

También puedes correrlo en tu equipo con Windows, macOS o Linux. Solo necesita Python 3.8 o superior, sin instalar paquetes.

![Pantalla para elegir un examen](docs/examen.jpg)

## Qué incluye

- **Portada con mapa de red.** Cada nodo es un fabricante y el número indica cuántas preguntas tiene. Al pulsarlo, la lista muestra solo sus exámenes.
- **Modo examen y modo estudio.** Con tiempo y resultado al final, o con la corrección y la explicación de cada pregunta.
- **Resultado por tema.** Muestra qué temas repasar y permite reintentar solo las falladas.
- **Laboratorios.** Consignas con topología para resolver en EVE-NG, GNS3 o equipos reales, con la solución paso a paso y los comandos de verificación.
- **Carga de bancos propios.** Lee un PDF o un JSON en el navegador y muestra las preguntas antes de guardarlas.
- **Inglés y español**, con cambio en cualquier pregunta. Las explicaciones y las soluciones de los laboratorios también siguen el idioma elegido.
- **App para el celular.** Se instala desde el navegador, con su ícono, y funciona sin conexión.
- **Modo claro y modo oscuro.** Empieza según la configuración de tu sistema y se cambia con un botón, en computadora y celular.

| Resultado del examen | Revisión de un PDF cargado |
|---|---|
| ![Resultado con porcentaje por tema](docs/resultados.jpg) | ![Preguntas reconocidas en un PDF](docs/revision.jpg) |
| **Tema oscuro** | **En el celular** |
| ![Portada en tema oscuro](docs/oscuro.jpg) | ![Portada y pregunta en el celular](docs/celular.jpg) |

**Ir a:** [Celular](#en-el-celular) · [Instalación](#instalación) · [Uso](#uso) · [Cargar tus bancos](#cargar-tus-bancos) · [Formato JSON](#formato-json) · [Bancos incluidos](#bancos-incluidos) · [Servidor](#instalarlo-en-un-servidor)

## En el celular

Abre [oscardemaria.github.io/simulador-certificaciones](https://oscardemaria.github.io/simulador-certificaciones/) y toca **Instalar**.

| Celular | Si el navegador no muestra el aviso de instalación |
|---|---|
| Android | Menú **⋮** → **Instalar app** o **Agregar a la pantalla principal** |
| iPhone | **Compartir** → **Agregar a inicio** |

Espera a ver "Lista para usar sin conexión" en la portada. Desde ahí todos los exámenes funcionan sin internet, y se actualizan solos cuando vuelve la conexión.

El avance y los bancos que cargues quedan en ese celular. En iPhone, la app instalada guarda sus datos aparte de los de Safari: carga tus bancos desde la app.

## Instalación

**1. Descarga el simulador.** Con Git se actualiza solo en cada inicio:

```bash
git clone https://github.com/oscardemaria/simulador-certificaciones.git
cd simulador-certificaciones
```

En Windows, si `git` no está instalado, ejecuta esto en PowerShell, cierra la ventana y abre otra:

```powershell
winget install --id Git.Git -e --source winget
```

Git es opcional: también puedes usar **Code → Download ZIP** en la página del repositorio y descomprimirlo.

**2. Inícialo** con el archivo de tu sistema, dentro de la carpeta descargada:

| Sistema | Cómo iniciarlo | Si no tienes Python |
|---|---|---|
| Windows | Doble clic en `iniciar.bat` | `winget install Python.Python.3.12` |
| macOS | Doble clic en `iniciar.command`. La primera vez: clic derecho → Abrir | `xcode-select --install` |
| Ubuntu, Debian, WSL | `./iniciar.sh` | `sudo apt install python3` |
| RedHat, Rocky, Alma | `./iniciar.sh` | `sudo dnf install python3.11` |

Se abre solo en `http://localhost:8080`. Si ese puerto está ocupado, usa el siguiente libre y lo muestra en la terminal. Para detenerlo, pulsa Ctrl+C.

### Con Docker

```bash
docker compose up -d --build
```

Queda en `http://localhost:8080`, o en `http://IP-del-servidor:8080` desde otro equipo.

### Actualizaciones

Los lanzadores buscan la última versión en cada inicio con `git pull`. Si descargaste el zip en vez de clonar, bajan la versión nueva de GitHub y conservan los bancos que hayas agregado. Sin conexión, arranca con la versión que ya tienes.

## Uso

1. En **Examen**, elige un fabricante en el mapa de red o en los filtros, o busca por código, y selecciona el examen.
2. Elige el modo:
   - **Modo examen**: con tiempo, y el resultado al terminar.
   - **Modo estudio**: corrige y explica cada pregunta al pulsar Siguiente.
3. Ajusta la cantidad de preguntas, los minutos, el porcentaje de aprobación y los temas, y pulsa **Comenzar**. Marca **Solo laboratorios** para practicarlos aparte, o **Incluir laboratorios y las de autoevaluación** para mezclarlos en el examen.

![Una pregunta sobre comunidades BGP corregida en modo estudio](docs/pregunta.jpg)

Durante el examen puedes marcar preguntas, revisar las que faltan y cambiar entre inglés y español. Al final ves el resultado por tema y puedes reintentar solo las falladas.

| Tecla | Acción |
|---|---|
| A a F | Elegir una opción |
| ← → | Anterior y siguiente |
| M | Marcar la pregunta |

El avance se guarda solo en tu navegador. Si cierras la página, el examen aparece en **Sesiones sin terminar**.

## Cargar tus bancos

En **Cargar bancos**, arrastra el archivo o elígelo. Todo se procesa en tu navegador y no se envía a ningún servidor.

![Sección para cargar bancos](docs/cargar.jpg)

| Archivo | Qué pasa |
|---|---|
| **PDF** | Extrae preguntas, opciones, respuestas, explicaciones e imágenes. |
| **JSON** | Valida el banco y lo deja listo. También puedes pegar el texto. |
| **VCE** | No se puede leer directamente porque está cifrado. Imprímelo a PDF, con respuestas, desde el programa con el que lo abres, y carga ese PDF. |

Antes de guardar ves cuántas preguntas se reconocieron y cuáles conviene revisar. Las que no tienen respuesta se omiten.

Los bancos que cargas quedan en ese navegador. Para pasarlos a otra persona, usa **Descargar** y envíale el JSON.

El PDF debe tener texto seleccionable y este formato:

```text
Question 1                  (también: Pregunta 1, o 1.)
Which protocol uses a 20-bit label?
A. MPLS
B. OSPF
Answer: A                   (también: Respuesta: A, o la clave completa al final)
Explanation: MPLS labels are 20 bits.
```

### Agregar un banco para todos

Para que un banco aparezca a todos los que usan el repositorio, tiene que estar en `app/bancos/`.

**Desde un JSON descargado del simulador:** guárdalo como `app/bancos/MI-EXAMEN/banco.json`, agrega `{"id": "MI-EXAMEN", "ruta": "bancos/MI-EXAMEN/"}` a `app/bancos/index.json` y ejecuta:

```bash
python3 tools/validar_bancos.py --indice
```

**Desde un PDF, por línea de comandos:**

```bash
python3 -m venv .venv
. .venv/bin/activate                 # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python3 tools/extraer_pdf.py "pdfs/mi-examen.pdf" app/bancos/MI-EXAMEN \
    --examen MI-EXAMEN --titulo "Nombre del examen" --aprobacion 80 --minutos 90 \
    --registrar app/bancos/index.json
```

Este comando solo reconoce preguntas con el formato `QUESTION 1` y `Answer: A`; la carga desde la página acepta más variantes. Revisa el `reporte.txt` que genera.

## Formato JSON

Lo mínimo es el enunciado, las opciones y la respuesta:

```json
{
  "formato": "simulador-examenes/v1",
  "examen": {
    "codigo": "DEMO",
    "titulo": "Banco de ejemplo",
    "preguntasExamen": 60,
    "tiempoMinutos": 90,
    "puntajeAprobacion": 80
  },
  "preguntas": [
    {
      "id": "DEMO-1",
      "tipo": "unica",
      "enunciado": "Which protocol uses a 20-bit label?",
      "opciones": [
        { "id": "A", "texto": "MPLS" },
        { "id": "B", "texto": "OSPF" }
      ],
      "correctas": ["A"],
      "explicacion": "MPLS labels are 20 bits.",
      "tema": "VPN"
    }
  ]
}
```

| Campo de la pregunta | Obligatorio | Contenido |
|---|---|---|
| `enunciado` | Sí | Texto de la pregunta |
| `opciones` | Sí | Lista de `{id, texto, imagen}`, o solo textos |
| `correctas` | Sí | Letras correctas, siempre como lista: `["A", "C"]` |
| `id` | No | Identificador único. Si falta, se genera |
| `tipo` | No | `unica`, `multiple`, `arrastrar` o `laboratorio`. Los dos últimos no necesitan `opciones` ni `correctas` y se autoevalúan, salvo que una `arrastrar` lleve `pares` |
| `pares` | No | Solo en `arrastrar`: lista de `{elemento, destino}`. La página muestra un desplegable por elemento y corrige la respuesta. La traducción va en `es.pares`, en el mismo orden |
| `seleccionesRequeridas` | No | Cuántas opciones pide elegir |
| `explicacion` | No | Se muestra al corregir |
| `explicacionEn` | No | La explicación en inglés. Se muestra con el idioma en EN; si falta, se usa `explicacion` |
| `tema` | No | Agrupa los resultados. Por defecto, `General` |
| `imagenes`, `imagenesRespuesta`, `imagenesExplicacion` | No | Listas de rutas `img/…` o imágenes incrustadas (`data:image/…`) |
| `es` | No | Traducción: `{"enunciado": "…", "opciones": {"A": "…"}}` |

En un JSON que se carga desde la página, las imágenes tienen que estar incrustadas. Si extrajiste el banco por línea de comandos, `python3 tools/empaquetar_imagenes.py app/bancos/MI-EXAMEN --portable` genera un `banco_portable.json` que ya las incluye.

## Bancos incluidos

| Fabricante | Exámenes |
|---|---|
| Cisco | CCNA 200-301 v2.0, ENCOR 350-401, ENARSI 300-410, SPCOR 350-501, SPRI 300-510 |
| Fortinet | NSE 4 FortiOS 8.0, NSE 7 Secure Networking 7.6, FortiManager 7.6 |
| Juniper | JNCIA-Junos JN0-106, JNCIS-ENT JN0-352 |
| Nokia, rutas y servicios | Fundamentals 4A0-100, BGP 4A0-102, MPLS 4A0-103, Services Architecture 4A0-104, VPLS 4A0-105, VPRN 4A0-106, QoS 4A0-107, IS-IS 4A0-112, OSPF 4A0-113, BGP Fundamentals for Services 4A0-114, EVPN 4A0-115, Segment Routing 4A0-116 |
| Nokia, centro de datos y automatización | Data Center Fabric 4A0-D01, SR Linux EVPN y DCI 4A0-D03, Event-Driven Automation 4A0-D04, NSP IP Network Automation 4A0-AI1 |
| Nokia, exámenes compuestos | 4A0-C02, 4A0-C03 y 4A0-C04. Reúnen las preguntas de los exámenes sueltos, que no se cuentan dos veces en el total |
| Huawei | HCIA-Datacom H12-811 V2.0 |
| MikroTik | MTCNA, MTCRE, MTCINE |
| Ubiquiti | UWA, URSCA |
| AWS | Cloud Practitioner CLF-C02, Solutions Architect Associate SAA-C03 |
| Azure | Azure Fundamentals AZ-900, Azure Network Engineer AZ-700 |
| CompTIA | Linux+ XK0-006 |
| Google Cloud | Cloud Digital Leader (GCP-CDL), Professional Cloud Network Engineer (GCP-PCNE) |

Las preguntas se redactaron para este proyecto a partir de temarios públicos, documentación y material de estudio. No provienen de exámenes reales. Pueden tener errores: si encuentras uno, abre un *issue* con el código del examen y el número de pregunta.

En [`guias/`](guias) hay dos guías en PDF, con tablas de repaso y las preguntas explicadas: [ENARSI 300-410](guias/ENARSI-300-410-guia-de-practica.pdf) y [Nokia 4A0-100](guias/Nokia-4A0-100-guia-de-practica.pdf).

## Colaborar

Puedes proponer preguntas nuevas o correcciones con un *pull request*. Solo se aceptan preguntas propias: nada copiado de exámenes reales, de volcados (*dumps*) ni de material con derechos de autor.

## Publicación de la app web

Cada cambio en `app/` que llega a `main` se publica en GitHub Pages con `.github/workflows/pages.yml`. En una copia del repositorio, actívalo una vez en **Settings → Pages → Source: GitHub Actions**.

## Aviso

Proyecto independiente, sin relación con Cisco, Fortinet, Juniper, Nokia, Huawei, MikroTik, Ubiquiti, CompTIA, Amazon Web Services, Microsoft ni Google, y sin su aval. Los nombres y marcas pertenecen a sus dueños. Cada persona es responsable de tener derecho a usar los archivos que carga.

## Instalarlo en un servidor

El simulador no tiene usuarios ni contraseñas. Si va a quedar accesible desde fuera de tu red, ponlo detrás de Nginx o Caddy con HTTPS y autenticación.

Sin Docker, con systemd (`/etc/systemd/system/simulador.service`):

```ini
[Unit]
Description=Simulador de exámenes
After=network.target

[Service]
WorkingDirectory=/opt/simulador-certificaciones
ExecStart=/usr/bin/python3 server.py --host 127.0.0.1 --puerto 8080
Restart=on-failure
User=simulador

[Install]
WantedBy=multi-user.target
```

## Estructura del proyecto

```text
app/index.html          la página completa (HTML, CSS y JavaScript, sin compilación)
app/extraer-pdf.js      lee los PDF dentro del navegador
app/vendor/pdfjs/       PDF.js 4.10.38 de Mozilla (licencia Apache 2.0)
app/bancos/             un directorio por examen, más index.json
server.py               servidor local
actualizar.py           actualización desde GitHub
iniciar.*               lanzadores para cada sistema
tools/                  extracción por línea de comandos y validación
guias/                  guías de práctica en PDF
```

Antes de enviar cambios ejecuta `python3 tools/validar_bancos.py`. GitHub repite esa prueba y arranca el simulador en Windows, macOS, Ubuntu, Rocky Linux y Docker.

## Licencia

El código y las preguntas se distribuyen con licencia [MIT](LICENSE). PDF.js conserva la suya, Apache 2.0, en `app/vendor/pdfjs/LICENSE`.
