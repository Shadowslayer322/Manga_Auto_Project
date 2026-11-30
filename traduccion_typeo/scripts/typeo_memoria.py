"""Memoria local de ajustes tipográficos comprobados en PSD."""

from contextlib import closing
import json
import math
import sqlite3
from statistics import median

from typeo_core import BASE

VERSION = 1
MEMORIA = BASE.parent / "aprendizaje_series" / "typeo.sqlite3"


def contexto(item):
    x1, y1, x2, y2 = item.get("box_composicion") or item["box_contenedor"]
    relacion = round(math.log2((x2 - x1) / (y2 - y1)) * 2)
    lineas = len(item["lineas"])
    return json.dumps([
        VERSION, item["tipo_contenedor"], item.get("forma_globo"),
        item.get("forma_composicion"), item["rol"], item["font_ps"],
        item.get("alineacion"), relacion, lineas,
        bool(item.get("trazo_px")), bool(item.get("rotacion")),
        bool(item.get("permite_fuera_panel_raw")),
    ], ensure_ascii=False)


def sugerir(paginas):
    if not MEMORIA.is_file():
        return
    calculados = {}
    try:
        with closing(sqlite3.connect(MEMORIA.as_uri() + "?mode=ro", uri=True, timeout=1)) as db:
            for pagina in paginas:
                for item in pagina["items"]:
                    clave = contexto(item)
                    if clave not in calculados:
                        filas = db.execute(
                            """SELECT AVG(escala) FROM verificados WHERE contexto = ?
                               GROUP BY fuente ORDER BY MAX(actualizado) DESC LIMIT 24""",
                            (clave,)).fetchall()
                        escalas = [fila[0] for fila in filas]
                        calculados[clave] = median(escalas) if len(escalas) >= 3 else 1
                    if calculados[clave] <= .97:
                        item["escala_recordada"] = round(max(.9, calculados[clave]), 3)
    except (OSError, sqlite3.Error) as exc:
        print(f"[TYPEO] Memoria de ajustes no disponible: {exc}", flush=True)


def motivo(error):
    texto = error.casefold()
    for codigo, indicios in (
        ("fuente", ("fuente", "myriad")),
        ("panel", ("fuera de panel", "fuera del panel", "no cabe dentro del panel")),
        ("centrado", ("centro incorrecto", "centro fuera")),
        ("recorte", ("recort", "sin superficie", "tinta visible", "extensión visible")),
        ("proteccion", ("invade",)),
        ("encaje", ("no cabe", "desborde")),
        ("contenido", ("contenido alterado", "revision incompleta")),
    ):
        if any(indicio in texto for indicio in indicios):
            return codigo
    return "otro"


def registrar(fuente, pagina, revision=None, *, error=None):
    items = {item["id"]: item for item in pagina["items"]}
    verificados, fallos = [], []
    if revision is not None:
        for vista in revision:
            item = items[vista["id"]]
            escala = vista["sizePx"] / item["tamano_px"]
            if math.isfinite(escala) and 0 < escala <= 1.01:
                verificados.append((fuente, item["id"], contexto(item), min(1, escala)))
    elif error:
        for mensaje in error.splitlines():
            identificador, separador, detalle = mensaje.partition(" | ")
            if separador and identificador in items:
                fallos.append((fuente, identificador, contexto(items[identificador]), motivo(detalle)))
        if not fallos:
            fallos.append((fuente, "", "", motivo(error)))
    try:
        MEMORIA.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(MEMORIA, timeout=1)) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS verificados (
                    fuente TEXT, bloque TEXT, contexto TEXT, escala REAL,
                    actualizado INTEGER DEFAULT (unixepoch()),
                    PRIMARY KEY (fuente, bloque, contexto)
                );
                CREATE INDEX IF NOT EXISTS verificados_contexto ON verificados(contexto);
                CREATE TABLE IF NOT EXISTS fallos (
                    fuente TEXT, bloque TEXT, contexto TEXT, motivo TEXT,
                    apariciones INTEGER DEFAULT 1,
                    PRIMARY KEY (fuente, bloque, contexto, motivo)
                );
            """)
            db.executemany("""
                INSERT INTO verificados (fuente, bloque, contexto, escala) VALUES (?, ?, ?, ?)
                ON CONFLICT (fuente, bloque, contexto) DO UPDATE
                  SET escala = excluded.escala, actualizado = unixepoch()
            """, verificados)
            db.executemany("""
                INSERT INTO fallos (fuente, bloque, contexto, motivo) VALUES (?, ?, ?, ?)
                ON CONFLICT (fuente, bloque, contexto, motivo) DO UPDATE
                  SET apariciones = apariciones + 1
            """, fallos)
    except (OSError, sqlite3.Error) as exc:
        print(f"[TYPEO] No se pudo registrar el aprendizaje: {exc}", flush=True)
