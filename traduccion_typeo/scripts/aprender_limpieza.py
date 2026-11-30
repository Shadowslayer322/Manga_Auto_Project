"""Entrena el clasificador del motor en una copia independiente por serie."""

import argparse
import json
import msvcrt
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

RAIZ = Path(__file__).resolve().parents[2]
MOTOR = RAIZ / "motor_lienzos"
MODELOS = RAIZ / "aprendizaje_series"
ETIQUETAS = {"fondo": {"blanco", "conservar"}, "tinta": {"oscura", "blanca_borde_negro"}}


def aprender(imagenes, perfiles, correcciones, serie):
    datos = json.loads(correcciones.read_text(encoding="utf-8-sig"))
    lote = datos["lote"]
    paginas = datos["paginas"]
    if not isinstance(lote, str) or not lote.strip() or any(c in lote for c in "/\\"):
        raise ValueError("El lote debe ser un identificador estable, por ejemplo v01-cap02.")
    if not isinstance(paginas, dict) or not paginas:
        raise ValueError("Faltan páginas con correcciones confirmadas.")
    for nombre, cambios in paginas.items():
        if not Path(nombre).suffix or nombre != Path(nombre).name or ":" in nombre:
            raise ValueError(f"Nombre de RAW inválido: {nombre}")
        if not cambios or not (imagenes / nombre).is_file():
            raise ValueError(f"{nombre}: falta la RAW o alguna región corregida.")
        perfil = json.loads((perfiles / (Path(nombre).stem + ".json")).read_text(encoding="utf-8-sig"))
        zonas = {z.get("id"): z for z in perfil.get("text", [])}
        globos = {g["id"]: g for g in perfil.get("balloons", [])}
        for zona, etiquetas in cambios.items():
            if zona not in zonas or zonas[zona].get("role") in {"sfx", "vacio", "decoracion", "respiracion"}:
                raise ValueError(f"{nombre} / {zona}: región desconocida o protegida.")
            if not etiquetas or any(k not in ETIQUETAS or v not in ETIQUETAS[k] for k, v in etiquetas.items()):
                raise ValueError(f"{nombre} / {zona}: etiqueta fuera del esquema.")
            if "fondo" in etiquetas and zonas[zona].get("balloon") not in globos:
                raise ValueError(f"{nombre} / {zona}: el clasificador aplica fondo a regiones con globo.")

    # El prefijo también evita nombres reservados de archivos en Windows.
    carpeta = MODELOS / f"serie-{serie.lower()}"
    carpeta.mkdir(parents=True, exist_ok=True)
    destino = carpeta / "estilos_aprendidos.json"
    with (carpeta / "entrenamiento.lock").open("a+b") as lock:
        msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        with TemporaryDirectory(prefix="candidato-", dir=carpeta) as temporal:
            candidato = Path(temporal) / destino.name
            shutil.copyfile(destino if destino.is_file() else MOTOR / destino.name, candidato)
            entradas = Path(temporal) / "correcciones.json"
            entradas.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
            subprocess.run([sys.executable, str(MOTOR / "aprendizaje.py"),
                            str(imagenes), str(perfiles), str(entradas), "--modelo", str(candidato)],
                           check=True, stdout=subprocess.DEVNULL)
            candidato.replace(destino)
    return destino


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("serie", help="Identificador de serie, por ejemplo vante")
    parser.add_argument("imagenes", type=Path)
    parser.add_argument("perfiles", type=Path)
    parser.add_argument("correcciones", type=Path)
    args = parser.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", args.serie):
        parser.error("La serie debe tener hasta 64 letras ASCII, números, guiones o guiones bajos.")
    try:
        modelo = aprender(args.imagenes, args.perfiles, args.correcciones, args.serie)
    except (OSError, KeyError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(2, f"Error de entrenamiento: {exc}\n")
    print(f"Correcciones aprendidas. Modelo de la serie: {modelo}")


if __name__ == "__main__":
    main()
