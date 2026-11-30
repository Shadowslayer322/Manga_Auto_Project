"""Inicia una etapa de MANGAIA usando el identificador del capítulo."""

import argparse
from pathlib import Path
import re
import subprocess
import sys
from editorial import preparar_encargo
from flujo_en_vivo import procesar_en_vivo
from mangaia import IMAGENES
from salidas import abrir_capitulo, carpeta_psd, registrar_raw
from typeo_core import BASE, TypeoError, detect_series_from_name, read_json, resolve_photoshop_exe, sha256, validate_geometry, write_json
from typeo_pipeline import compose_documents, dispatch_job, filtrar_pendientes_typeo, prepare_job

RAIZ = BASE.parent
MOTOR = RAIZ / "motor_lienzos" / "crea_los_lienzos.py"


def leer_paginas(carpeta, raws):
    paginas = []
    for raw in raws:
        ruta = carpeta / f"{raw.stem}.json"
        if not ruta.is_file():
            raise TypeoError(f"Falta {ruta}.")
        documento = read_json(ruta)
        if documento.get("estado") == "pendiente_revision":
            raise TypeoError(f"{ruta}: está pendiente de revisión.")
        datos = documento["paginas"]
        if [p["archivo"] for p in datos] != [raw.name]:
            raise TypeoError(f"{ruta}: debe corresponder a {raw.name}.")
        paginas.extend(datos)
    return {"version": 1, "paginas": paginas}


def guardar_resultado(carpeta, etapa, ruta, raws):
    write_json(carpeta / f"{etapa}.json", {
        "ruta": str(ruta),
        "raw": {p.name: sha256(p) for p in raws},
    })


def resultado_previo(carpeta, etapa, raws):
    referencia = carpeta / f"{etapa}.json"
    if not referencia.is_file():
        return None
    registro = read_json(referencia)
    ruta = Path(registro["ruta"])
    if not ruta.is_dir() or registro["raw"] != {p.name: sha256(p) for p in raws}:
        raise TypeoError(f"Los archivos de {etapa} ya no corresponden a las RAW. Ejecuta esa etapa otra vez.")
    return ruta


def ejecutar(capitulo, modo, *, cerrar_guardados=False):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", capitulo):
        raise TypeoError("Usa un identificador como vante-002, con letras, números o guiones.")
    carpeta = RAIZ / "capitulos" / capitulo
    raw = carpeta / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    paginas = sorted(p for p in raw.iterdir() if p.is_file() and p.suffix.lower() in IMAGENES)
    if not paginas:
        raise TypeoError(f"Coloca las páginas RAW del capítulo en {raw}.")
    if len({p.stem.casefold() for p in paginas}) != len(paginas):
        raise TypeoError("Las RAW del capítulo deben tener nombres base únicos.")
    perfiles, geometria, guion = (carpeta / n for n in ("perfiles", "geometria", "guion"))
    serie = detect_series_from_name(capitulo) or capitulo.rsplit("-", 1)[0].lower()
    if modo == "traduccion":
        if not preparar_encargo(carpeta, paginas, modo, serie=serie):
            leer_paginas(guion, paginas)
        print(f"Guiones: {guion}", flush=True)
        return

    modelo = RAIZ / "aprendizaje_series" / f"serie-{serie}" / "estilos_aprendidos.json"
    modelo = modelo if modelo.is_file() else None
    prueba, trabajo = abrir_capitulo(RAIZ / "outputs", capitulo)
    psd_capitulo = carpeta_psd(prueba)
    estado_typeo = carpeta / "typeo_estado.json"

    if modo == "typeo":
        limpios = psd_capitulo if all((psd_capitulo / p.with_suffix(".psd").name).is_file() for p in paginas) else None
        if limpios is None and (carpeta / "psd_limpios").is_dir():
            limpios = carpeta / "psd_limpios"
        if limpios is None:
            limpios = resultado_previo(carpeta, "limpieza", paginas)
        if limpios is None:
            raise TypeoError(f"Ejecuta el modo limpieza o coloca allí los PSD limpios: {psd_capitulo}")
        for p in paginas:
            if not (limpios / p.with_suffix(".psd").name).is_file():
                raise TypeoError(f"Falta el PSD limpio de {p.name} en {limpios}.")
    elif modo in {"limpieza", "preparado"}:
        limpios = psd_capitulo
        lienzos = prueba / "lienzos" if all((prueba / "lienzos" / p.stem / "lienzos_listos").is_file() for p in paginas) else resultado_previo(carpeta, "lienzos", paginas)
        if lienzos is None:
            raise TypeoError("Ejecuta el modo lienzos para preparar las máscaras de este capítulo.")
        for p in paginas:
            if not (lienzos / p.stem / "lienzos_listos").is_file():
                raise TypeoError(f"Falta el lienzo publicado de {p.name}. Ejecuta el modo lienzos.")
    elif modo == "lienzos":
        if preparar_encargo(carpeta, paginas, modo, serie=serie):
            return
        validate_geometry(leer_paginas(geometria, paginas), raw_dir=raw)
    else:
        preparar_encargo(carpeta, paginas, "completo", serie=serie, detectar=False)

    if modo in {"typeo", "preparado"}:
        pendientes = filtrar_pendientes_typeo(estado_typeo, limpios, paginas)
        if not pendientes:
            print(f"[TYPEO] Todas las páginas ({len(paginas)}) ya están typeadas y guardadas en {limpios}.", flush=True)
            guardar_resultado(carpeta, "typeo", limpios, paginas)
            return
        if len(pendientes) < len(paginas):
            print(f"[TYPEO] Reanudando con {len(pendientes)} páginas pendientes.", flush=True)
        geo_capitulo = leer_paginas(geometria, pendientes)
        guion_capitulo = leer_paginas(guion, pendientes)
        composicion = compose_documents(guion_capitulo, geo_capitulo, raw_dir=raw, require_roles=True, serie=serie)

    if modo in {"limpieza", "preparado", "completo"}:
        registrar_raw(trabajo, paginas)
    print(f"Carpeta del capítulo: {prueba}", flush=True)
    if modo == "lienzos":
        comando = [sys.executable, str(MOTOR), str(raw), str(perfiles), "-o", str(prueba),
                   "--trabajo", str(trabajo / "lienzos"), "--solo-mascaras"]
        if modelo:
            comando.extend(["--modelo-estilos", str(modelo)])
        subprocess.run(comando, check=True)
        guardar_resultado(carpeta, "lienzos", prueba / "lienzos", paginas)
    elif modo in {"limpieza", "preparado"}:
        subprocess.run([sys.executable, str(MOTOR), str(raw), str(lienzos), "-o", str(psd_capitulo),
                        "--trabajo", str(trabajo / "limpieza"),
                        "--usar-lienzos", "--reanudar", "--timeout-photoshop", "900"], check=True)
        guardar_resultado(carpeta, "limpieza", psd_capitulo, paginas)
        print(f"PSD del capítulo: {psd_capitulo}", flush=True)

    if modo in {"typeo", "preparado"}:
        rutas_cierre = [limpios / p.with_suffix(".psd").name for p in paginas] if cerrar_guardados or modo == "preparado" else []
        lote = prepare_job(guion, geometria, trabajo / "typeo", raw_dir=raw, clean_dir=limpios,
                           composition=composicion, final_dir=limpios, in_place=True,
                           generar_preview=False, estado_path=estado_typeo, serie=serie,
                           cerrar_guardados=rutas_cierre)
        dispatch_job(lote)
        guardar_resultado(carpeta, "typeo", limpios, paginas)
    elif modo == "completo":
        args = argparse.Namespace(perfiles=perfiles, geometria=geometria, guion=guion,
                                  accion="GenFillAuto", grupo="MangaAuto", tiempo_maximo=900,
                                  reanudar_limpieza=True)
        photoshop = resolve_photoshop_exe()
        procesar_en_vivo(args, raw, perfiles, prueba, trabajo, photoshop, paginas, modelo,
                         limpios_dir=psd_capitulo, estado_path=estado_typeo, serie=serie)
        guardar_resultado(carpeta, "lienzos", prueba / "lienzos", paginas)
        guardar_resultado(carpeta, "limpieza", psd_capitulo, paginas)
        guardar_resultado(carpeta, "typeo", psd_capitulo, paginas)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capitulo")
    parser.add_argument("modo", choices=("lienzos", "traduccion", "limpieza", "typeo", "preparado", "completo"))
    parser.add_argument("--cerrar-guardados", action="store_true",
                        help="Cierra los PSD guardados al terminar cada capítulo.")
    args = parser.parse_args()
    if args.cerrar_guardados and args.modo != "typeo":
        parser.error("--cerrar-guardados requiere el modo typeo.")
    try:
        ejecutar(args.capitulo, args.modo, cerrar_guardados=args.cerrar_guardados)
    except KeyboardInterrupt:
        return 130
    except Exception as exc:
        print(f"[{args.modo}] {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
