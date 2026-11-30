"""Aprendizaje local e incremental para el fondo y el contorno del texto."""

import argparse
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

import cv2
import numpy as np
from PIL import Image

from lienzos import polygon_mask, segment_balloon, segment_text

MODELO = Path(__file__).with_name("estilos_aprendidos.json")
ETIQUETAS = {"fondo": ("blanco", "conservar"),
             "tinta": ("oscura", "blanca_borde_negro")}
VERSION = 1
# Ante un fondo dudoso, preservar la trama cuesta menos que cubrirla de blanco.
UMBRAL_CONSERVADOR = -.9


def rasgos(gray, rgb, zona, globo):
    poligono = polygon_mask(gray.shape, zona["polygon"]) > 0
    inicial = segment_text(gray, rgb, zona) > 0
    x, y, w, h = cv2.boundingRect(np.uint8(poligono))
    local = np.s_[max(0, y - 24):y + h + 24, max(0, x - 24):x + w + 24]
    g = gray[local]
    dentro = poligono[local]
    alfa = inicial[local]
    if alfa.any() and np.count_nonzero(alfa) < .8 * np.count_nonzero(dentro):
        distancia = cv2.distanceTransform(np.uint8(~alfa), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
        entorno = (distancia >= 9) & (distancia <= 23)
    else:
        entorno = dentro.copy()
    if globo is not None:
        recinto = segment_balloon(gray, globo)[local]
        recinto = cv2.erode(recinto, np.ones((9, 9), np.uint8)) > 0
        entorno &= recinto
    if np.count_nonzero(entorno) < 40:
        entorno = dentro
    suavizado = cv2.GaussianBlur(g, (0, 0), 2.2).astype(np.float32)
    residuo = np.abs(g.astype(np.float32) - suavizado)
    s = suavizado[entorno]
    local_g = g[entorno]
    interior = g[dentro]
    return [
        *list(np.percentile(s, [10, 25, 50, 75, 90]) / 255),
        float(np.std(s) / 255), float(np.mean(residuo[entorno]) / 255),
        *[float(np.mean(local_g >= v)) for v in (185, 225, 245, 252)],
        *[float(np.mean(interior <= v)) for v in (25, 70, 120)],
        float(np.mean(interior >= 245)),
    ]


def entrenar(ejemplos):
    modelos = {}
    for tarea, etiquetas in ETIQUETAS.items():
        filas = [e for e in ejemplos.values() if tarea in e["etiquetas"]]
        if {e["etiquetas"][tarea] for e in filas} != set(etiquetas):
            continue
        x = np.asarray([e["rasgos"] for e in filas])
        y = np.asarray([int(e["etiquetas"][tarea] == etiquetas[1]) for e in filas])
        importancia = np.asarray([e.get("peso", 1.0) for e in filas], dtype=float)
        if not np.isfinite(importancia).all() or (importancia <= 0).any():
            raise ValueError("Los pesos de los ejemplos deben ser positivos y finitos.")
        centro = np.average(x, axis=0, weights=importancia)
        escala = np.sqrt(np.average((x - centro) ** 2, axis=0, weights=importancia)).clip(.035)
        z = (x - centro) / escala
        negativos, positivos = y == 0, y == 1
        a_mean = np.average(z[negativos], axis=0, weights=importancia[negativos])
        b_mean = np.average(z[positivos], axis=0, weights=importancia[positivos])
        residuos = z - np.where(positivos[:, None], b_mean, a_mean)
        dispersión = (residuos.T * importancia) @ residuos / importancia.sum()
        pesos = np.linalg.solve(dispersión + np.eye(x.shape[1]) * .85, b_mean - a_mean)
        modelos[tarea] = dict(centro=centro.tolist(), escala=escala.tolist(),
                             pesos=pesos.tolist(), umbral=float((a_mean+b_mean) @ pesos / 2))
    return modelos


def puntuar(modelo, x):
    z = (np.asarray(x) - modelo["centro"]) / modelo["escala"]
    return float(z @ modelo["pesos"] - modelo["umbral"])


def aplicar(imagen, perfil, modelos):
    if not modelos:
        return []
    rgb = np.asarray(imagen.convert("RGB"))
    gray = np.asarray(imagen.convert("L"))
    globos = {g["id"]: g for g in perfil.get("balloons", [])}
    decisiones = []
    for zona in perfil.get("text", []):
        globo = globos.get(zona.get("balloon"))
        if zona.get("limpieza") in {"negro", "blanco"} or (globo and globo.get("fondo") == "negro"):
            continue
        if zona.get("role") in {"decoracion", "respiracion", "vacio", "sfx"}:
            continue
        x = rasgos(gray, rgb, zona, globo)
        fondo = puntuar(modelos["fondo"], x) if "fondo" in modelos and globo else None
        tinta = puntuar(modelos["tinta"], x) if "tinta" in modelos else None
        if globo and not globo.get("fondo") and "limpieza" not in zona and fondo is not None and fondo >= UMBRAL_CONSERVADOR:
            zona["limpieza"] = "generativa"
        if tinta is not None and tinta >= 0 and zona["method"] in {"dark", "outlined"}:
            # El negro se selecciona solo en la vecindad de la tinta blanca.
            radio = max(3, min(16, round(gray.shape[1] * 7 / 1456)))
            candidata = zona | dict(method="ink_and_halo", ink_tones=[{"gray": [213, 255]}],
                                     halo_tones=[{"gray": [0, 105]}], halo_radius=radio,
                                     proximidad_tinta=radio * 3,
                                     transition=2, fill_holes=True, margin=0)
            if segment_text(gray, rgb, candidata).any():
                zona.update(candidata)
                if "limpieza" not in zona and not (globo and globo.get("fondo") == "blanco"):
                    zona["limpieza"] = "generativa"
        decisiones.append(dict(id=zona.get("id"), fondo=fondo, tinta=tinta,
                               limpieza=zona.get("limpieza", "auto"), metodo=zona["method"]))
    return decisiones


def cargar(path):
    datos = json.loads(path.read_text(encoding="utf-8"))
    if datos["version"] != VERSION:
        raise ValueError("Versión de rasgos no compatible.")
    return datos


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("imagenes", type=Path)
    parser.add_argument("perfiles", type=Path)
    parser.add_argument("correcciones", type=Path)
    parser.add_argument("--modelo", type=Path, default=MODELO)
    args = parser.parse_args()
    datos = cargar(args.modelo) if args.modelo.is_file() else dict(version=VERSION, ejemplos={})
    correcciones = json.loads(args.correcciones.read_text(encoding="utf-8"))
    for nombre, cambios in correcciones["paginas"].items():
        archivo = args.imagenes / nombre
        perfil = json.loads((args.perfiles / (archivo.stem + ".json")).read_text(encoding="utf-8-sig"))
        globos = {g["id"]: g for g in perfil.get("balloons", [])}
        zonas = {t["id"]: t for t in perfil.get("text", [])}
        with Image.open(archivo) as im:
            rgb, gray = np.asarray(im.convert("RGB")), np.asarray(im.convert("L"))
        for id_zona, etiquetas in cambios.items():
            if not etiquetas or any(k not in ETIQUETAS or v not in ETIQUETAS[k] for k, v in etiquetas.items()):
                raise ValueError(f"Etiqueta de entrenamiento inválida en {nombre} / {id_zona}.")
            zona = zonas[id_zona]
            grupo = f"{correcciones['lote']}/{nombre}"
            key = f"{grupo}/{id_zona}"
            anterior = datos["ejemplos"].get(key, {})
            datos["ejemplos"][key] = anterior | dict(
                grupo=grupo, etiquetas=anterior.get("etiquetas", {}) | etiquetas,
                rasgos=rasgos(gray, rgb, zona, globos.get(zona.get("balloon"))),
            )
    datos["modelos"] = entrenar(datos["ejemplos"])
    args.modelo.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=args.modelo.parent, delete=False) as temp:
        json.dump(datos, temp, ensure_ascii=False, indent=2)
    Path(temp.name).replace(args.modelo)
    print(f"{len(datos['ejemplos'])} ejemplos guardados en {args.modelo}")


if __name__ == "__main__":
    main()
