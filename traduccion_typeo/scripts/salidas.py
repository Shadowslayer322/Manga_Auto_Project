"""Destinos estables para los lienzos y PSD de cada capítulo."""

import hashlib
import re

from typeo_core import BASE, TypeoError, read_json, sha256, write_json


def abrir_prueba(destino, raw, reanudar=False):
    if reanudar:
        prueba = destino
    else:
        etiqueta = raw.parent.name if raw.name.lower() in {"raw", "01_raw"} else raw.name
        nombre = re.sub(r"[^a-zA-Z0-9_-]+", "-", etiqueta).strip("-_")[:48] or "capitulo"
        clave_raw = hashlib.sha256(str(raw).casefold().encode("utf-8")).hexdigest()[:12]
        prueba = destino / f"prueba_{nombre}_{clave_raw}"
    clave = hashlib.sha256(str(prueba).casefold().encode("utf-8")).hexdigest()[:24]
    trabajo = BASE.parent / "work" / "pruebas_mangaia" / clave
    if reanudar and (not prueba.is_dir() or not trabajo.is_dir()):
        raise TypeoError("Indica la carpeta de la prueba anterior para reanudar.")
    prueba.mkdir(parents=True, exist_ok=True)
    trabajo.mkdir(parents=True, exist_ok=True)
    return prueba, trabajo


def abrir_capitulo(destino, etiqueta):
    capitulo = destino / etiqueta
    capitulo.mkdir(parents=True, exist_ok=True)
    clave = hashlib.sha256(str(capitulo).casefold().encode("utf-8")).hexdigest()[:8]
    trabajo = BASE.parent / "work" / "capitulos" / f"{etiqueta}_{clave}"
    trabajo.mkdir(parents=True, exist_ok=True)
    return capitulo, trabajo


def salida_procesar(destino, raw, reanudar=False):
    raiz = BASE.parent
    if not reanudar and destino == raiz / "outputs" and raw.name.lower() == "raw" and raw.parent.parent == raiz / "capitulos":
        prueba, trabajo = abrir_capitulo(destino, raw.parent.name)
        estado = raw.parent / "typeo_estado.json"
    else:
        prueba, trabajo = abrir_prueba(destino, raw, reanudar)
        estado = trabajo / "typeo_estado.json"
    return prueba, trabajo, estado


def carpeta_psd(capitulo):
    actual, anterior = capitulo / "psd_capitulo", capitulo / "psd"
    return anterior if anterior.is_dir() and not actual.exists() else actual


def registrar_raw(trabajo, paginas):
    referencia = trabajo / "raw.json"
    huellas = {p.name: sha256(p) for p in paginas}
    if referencia.is_file():
        if read_json(referencia) != huellas:
            raise TypeoError("Las RAW cambiaron desde el inicio de esta salida. Usa otro destino para ese capítulo.")
    else:
        write_json(referencia, huellas)
