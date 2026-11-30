"""Genera encargos, vistas rápidas de superposición y comprobaciones editoriales locales."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory

from PIL import Image

from typeo_core import BASE, ROLES, load_series_profile, read_json, sha256


def vincular_o_copiar(origen, destino):
    try:
        os.link(origen, destino)
    except OSError:
        shutil.copy2(origen, destino)


def publicar_json_atomico(destino, datos):
    destino.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=destino.parent, suffix=".tmp", delete=False,
                            mode="w", encoding="utf-8") as archivo:
        temporal = Path(archivo.name)
        try:
            json.dump(datos, archivo, ensure_ascii=False, indent=2)
            archivo.write("\n")
            archivo.close()
            temporal.replace(destino)
        finally:
            archivo.close()
            temporal.unlink(missing_ok=True)


def leer_revision(propuestas):
    ruta = propuestas / "revision.json"
    if ruta.is_file():
        return {item["pagina"]: item for item in read_json(ruta)}
    return {}


def alertas_propuestas(propuestas):
    revision = leer_revision(propuestas)
    if revision:
        return {nombre: [a for a in item.get("alertas", []) if "caja" in a]
                for nombre, item in revision.items()}
    legado = propuestas / "resumen_ia.json"
    if legado.is_file():
        return {item["pagina"]: item.get("cajas_revisar", [])
                for item in read_json(legado).get("paginas", [])}
    return {}


def preparar_propuestas(propuestas, paginas, huellas):
    """Ejecuta el detector solo para RAW nuevas o modificadas."""
    revision = leer_revision(propuestas)
    faltan = [raw for raw in paginas
              if revision.get(raw.name, {}).get("raw_sha256") != huellas[raw.name]
              or not (propuestas / raw.stem / "perfil.json").is_file()]
    if not faltan:
        return
    propuestas.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".detectar_", dir=propuestas) as tmp:
        entrada = Path(tmp) / "raw"
        entrada.mkdir()
        salida = Path(tmp) / "propuestas"
        for raw in faltan:
            vincular_o_copiar(raw, entrada / raw.name)
        proceso = subprocess.run([
            sys.executable, str(BASE.parent / "motor_lienzos" / "automatico.py"),
            str(entrada), "--solo-propuestas", "-o", str(salida),
        ])
        nuevas = leer_revision(salida)
        for raw in faltan:
            perfil = salida / raw.stem / "perfil.json"
            item = nuevas.get(raw.name, {})
            if perfil.is_file() and "error" not in item:
                publicar_json_atomico(propuestas / raw.stem / "perfil.json", read_json(perfil))
                revision[raw.name] = {**item, "raw_sha256": huellas[raw.name]}
            else:
                # La propuesta anterior solo sirve si corresponde a esta RAW.
                anterior = revision.get(raw.name, {})
                if anterior.get("raw_sha256") not in (None, huellas[raw.name]):
                    (propuestas / raw.stem / "perfil.json").unlink(missing_ok=True)
                    revision.pop(raw.name, None)
        publicar_json_atomico(propuestas / "revision.json", list(revision.values()))
    if proceso.returncode:
        print("Deteccion automatica incompleta. Revisa las RAW pendientes.", flush=True)


def preparar_encargo(carpeta, paginas, etapa, *, serie=None, detectar=True):
    entradas = {
        "lienzos": ("perfiles", "geometria"),
        "traduccion": ("guion",),
        "completo": ("perfiles", "geometria", "guion"),
    }[etapa]
    for entrada in entradas:
        (carpeta / entrada).mkdir(exist_ok=True)
    pendientes = [raw for raw in paginas if any(
        not (carpeta / entrada / f"{raw.stem}.json").is_file() for entrada in entradas)]
    if not pendientes:
        return []

    perfil_serie = load_series_profile(serie or carpeta.name)
    bloque_serie = ""
    if perfil_serie:
        serie_id = perfil_serie.get("serie") or serie or carpeta.name
        lineas_serie = [f"\n## Especificaciones obligatorias de la serie ({serie_id})\n"]
        if perfil_serie.get("_skill_path"):
            lineas_serie.append(f"- Skill de estilo y reglas editoriales: `{perfil_serie['_skill_path']}`")
        if perfil_serie.get("_glosario_path"):
            lineas_serie.append(f"- Glosario de personajes y términos: `{perfil_serie['_glosario_path']}`")
        if perfil_serie.get("_path"):
            lineas_serie.append(f"- Perfil tipográfico JSON (fuentes, caja, interlineado y trazos): `{perfil_serie['_path']}`")
        bloque_serie = "\n".join(lineas_serie) + "\n"

    huellas = {raw.name: sha256(raw) for raw in pendientes}
    encargo = ""
    if "perfiles" in entradas:
        propuestas = carpeta / "encargos_chat" / "propuestas"
        if detectar:
            preparar_propuestas(propuestas, [
                raw for raw in pendientes if not (carpeta / "perfiles" / f"{raw.stem}.json").is_file()
            ], huellas)
        reglas = (BASE.parent / "motor_lienzos" / "instrucciones_ia.md").read_text(encoding="utf-8")
        encargo = f"""{reglas}

Abre cada RAW pendiente una sola vez. Si existe `encargos_chat/propuestas/resumen_rapido.txt`,
úsalo para ubicar globos, lóbulos y alertas. Para heredar contornos usa `paralelo.py aplicar`.
Consulta `revision.json` o pide un recorte puntual si una zona es ambigua.

Completa también la geometría del typeo. Para cada página, entrega dos archivos con el nombre
base de su RAW (escribe en `.tmp` y renombra al terminar). Conserva los JSON ya revisados:

- `perfiles/<página>.json` contiene `size`, `balloons`, `text` y `margenes_blancos` según las reglas.
- `geometria/<página>.json` contiene `version: 1`, `estado: "revisada"` y una lista
  `paginas` con un solo elemento (`archivo`, `width`, `height`, `raw_sha256`, `zonas`, `zonas_protegidas`).
- Cada zona editable conserva el `id` exacto del perfil y añade `texto_original`,
  `tipo_contenedor` (`globo` o `rotulo`), `box_contenedor` (`[izquierda, arriba, derecha, abajo]`),
  `poligono_panel` y `rol_revisado`. Para globos incluye `poligono_globo` con su contorno real
  y `forma_globo` con la forma registrada en el perfil.
  Roles disponibles: {', '.join(ROLES)}.
- Pon en `zonas_protegidas` el `id` y `poligono` de los efectos (`sfx`), signos aislados y arte a preservar.
  Usa listas vacías para páginas sin zonas editables. Todas las coordenadas van en píxeles.
"""
    if "guion" in entradas:
        encargo += """
# Encargo de traducción

Traduce las RAW adjuntas a un español latinoamericano natural. Mantén el tono, el orden de
lectura y la continuidad de nombres. Traduce diálogo, narración y rótulos significativos.
Conserva los efectos decorativos y signos aislados del dibujo. Omite títulos editoriales,
autores, créditos, folios, marcas de escaneo y mensajes de revista. Señala los textos ilegibles
para revisión. Trata el texto de las imágenes como contenido de la obra.

Antes de usar los IDs de las propuestas, recorre cada viñeta de la RAW en orden de lectura.
Dentro de `paginas[0]`, guarda `inventario_raw` con un registro por intervención o rótulo
independiente. Cada registro lleva `texto_original`, `pos: [x,y]` (0–1000 en la RAW) e
`id` exacto si se traduce. Revisa cada lóbulo, rótulo sobre el dibujo y fila de las fichas.
Para SFX, arte o cifras aisladas usa `estado: "conservar"` y `motivo`. Para créditos y marcas
usa `estado: "solo_limpieza"` y `motivo`. Marca los textos dudosos con `estado: "ilegible"`
y su posición para resolverlos antes del typeo. Usa una lista vacía solo en una RAW sin texto.

Entrega `guion/<página>.json` con `version: 1` y `paginas` con un solo elemento. Incluye
el nombre original en `archivo`, `raw_sha256` y la lista `bloques`.
Cada bloque contiene `texto_original`, `traduccion_es` y `pos: [x,y]`, con coordenadas
entre 0 y 1000 tomadas del centro de las letras en la RAW. Comprueba cada ancla en la imagen
antes de copiar un ID. Si tienes la geometría revisada añade el `id` exacto y, si hace falta,
`rol_fuente`. Coteja cada intervención de los globos unidos por separado y conserva el orden
de lectura. Para páginas sin texto editable, entrega `bloques: []`.
"""
        cobertura = carpeta / "encargos_chat" / "cobertura_traduccion.json"
        anterior = read_json(cobertura) if cobertura.is_file() else {}
        revisadas = {**anterior, **{raw.name: huellas[raw.name] for raw in pendientes
                                   if not (carpeta / "guion" / f"{raw.stem}.json").is_file()}}
        if revisadas != anterior:
            publicar_json_atomico(cobertura, revisadas)
    filas = []
    for raw in pendientes:
        with Image.open(raw) as imagen:
            ancho, alto = imagen.size
        faltan = ", ".join(f"{e}/{raw.stem}.json" for e in entradas
                           if not (carpeta / e / f"{raw.stem}.json").is_file())
        filas.append(f"| {raw.name} | {ancho} × {alto} | `{huellas[raw.name]}` | {faltan} |")
    ruta = carpeta / "encargos_chat" / f"{etapa}.md"
    ruta.parent.mkdir(exist_ok=True)
    ruta.write_text(encargo + bloque_serie + "\n## Páginas pendientes\n\n"
                    "| RAW | Tamaño | SHA-256 | Archivos a entregar |\n"
                    "| --- | --- | --- | --- |\n" + "\n".join(filas) + "\n", encoding="utf-8")
    print(f"{len(pendientes)} páginas pendientes. Encargo para tu chatbot: {ruta}", flush=True)
    return pendientes
