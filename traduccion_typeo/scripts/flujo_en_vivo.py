"""Orquesta la publicación incremental de lienzos y traducciones por página."""

from concurrent.futures import Future
from pathlib import Path
import subprocess
import sys
from threading import Event, Thread

from PIL import Image

from salidas import carpeta_psd
from typeo_core import BASE, TypeoError, sha256, write_json
from typeo_pipeline import compose_pages, dispatch_job, filtrar_pendientes_typeo, prepare_job


def componer_disponibles(paginas, geometria, guion, pendientes, detener, inventario_requerido, serie=None):
    """La preparación tipográfica trabaja en paralelo con Photoshop."""
    por_componer = {p.stem: p for p in paginas}
    while por_componer and not detener.is_set():
        for nombre, raw in list(por_componer.items()):
            geo, texto = geometria / f"{nombre}.json", guion / f"{nombre}.json"
            if not geo.is_file() or not texto.is_file():
                continue
            futuro = pendientes[nombre]
            try:
                composicion = compose_pages(texto, geo, raw_dir=raw.parent, require_roles=True,
                                            require_inventory=nombre in inventario_requerido, serie=serie)
                if [p["archivo"] for p in composicion[1]] != [raw.name]:
                    raise TypeoError(f"{raw.name}: cada par de JSON debe describir esa única página.")
                futuro.set_result((geo, texto, composicion))
            except Exception as exc:
                futuro.set_exception(TypeoError(f"{raw.name}: {exc}"))
            del por_componer[nombre]
        detener.wait(.25)


def limpiar_en_orden(args, raw, fuentes, prueba, trabajo, photoshop, paginas, modelo, *,
                     limpios_dir=None, en_vivo=True):
    motor = BASE.parent / "motor_lienzos" / "crea_los_lienzos.py"
    limpios = limpios_dir or carpeta_psd(prueba)
    colas = trabajo / "limpieza"
    comando = [sys.executable, str(motor), str(raw), str(fuentes), "-o", str(limpios),
               "--trabajo", str(colas), "--lienzos-salida", str(prueba / "lienzos"),
               "--photoshop", photoshop, "--accion", args.accion,
               "--grupo", args.grupo, "--timeout-photoshop", str(args.tiempo_maximo), "--reanudar"]
    if args.perfiles:
        if en_vivo:
            comando.extend(["--esperar-perfiles", str(2**31 - 1)])
        if modelo:
            comando.extend(["--modelo-estilos", str(modelo)])
    else:
        comando.append("--esperar-lienzos" if en_vivo else "--usar-lienzos")

    existentes = set(colas.glob("cola_ps_*"))
    print("Limpiando las RAW en Photoshop.", flush=True)
    limpieza = subprocess.Popen(comando)
    try:
        if limpieza.wait():
            raise TypeoError(f"La limpieza quedó incompleta. Revisa el informe de {colas}.")
        for pagina in paginas:
            if not (limpios / pagina.with_suffix(".psd").name).is_file():
                raise TypeoError(f"Falta el PSD limpio de {pagina.name}.")
        return limpios
    finally:
        if limpieza.poll() is None:
            activas = set(colas.glob("cola_ps_*")) - existentes
            if len(activas) == 1:
                (next(iter(activas)) / "cancelar").touch()
            try:
                limpieza.wait(timeout=4)
            except subprocess.TimeoutExpired:
                limpieza.terminate()
                limpieza.wait()


def procesar_en_vivo(args, raw, fuentes, prueba, trabajo, photoshop, paginas, modelo, *,
                     limpios_dir=None, estado_path=None, serie=None):
    pendientes = {p.stem: Future() for p in paginas}
    inventario_requerido = {p.stem for p in paginas if not (args.guion / f"{p.stem}.json").is_file()}
    detener = Event()
    preparacion = Thread(target=componer_disponibles,
                         args=(paginas, args.geometria, args.guion, pendientes, detener, inventario_requerido, serie))
    preparacion.start()
    try:
        limpios = limpiar_en_orden(args, raw, fuentes, prueba, trabajo, photoshop, paginas, modelo,
                                   limpios_dir=limpios_dir)
        print("Terminó la limpieza del capítulo. Comienza la cola de typeo.", flush=True)
        paginas_typeo = filtrar_pendientes_typeo(estado_path, limpios, paginas)
        if len(paginas_typeo) < len(paginas):
            print(f"[TYPEO] Reanudando: {len(paginas) - len(paginas_typeo)} páginas ya typeadas omitidas.", flush=True)
        if not paginas_typeo:
            print(f"[TYPEO] Todas las páginas ya estaban typeadas en {limpios}.", flush=True)
            return
        entradas = []
        for pagina in paginas_typeo:
            with Image.open(pagina) as imagen:
                ancho, alto = imagen.size
            entradas.append({"archivo": pagina.name, "width": ancho, "height": alto,
                             "raw_sha256": sha256(pagina), "items": []})
        lote = prepare_job(args.guion, args.geometria, trabajo / "typeo", raw_dir=raw, clean_dir=limpios,
                           composition=({"version": 1, "paginas": []}, entradas),
                           final_dir=limpios, en_vivo=True, in_place=True,
                           generar_preview=False, estado_path=estado_path, serie=serie)

        def entregar(configs):
            for cfg in configs:
                salida = Path(cfg["entrada_typeo"])
                if salida.is_file():
                    continue
                futuro = pendientes[Path(cfg["page"]).stem]
                if not futuro.done():
                    continue
                _, _, (_, compuestas) = futuro.result()
                pagina = compuestas[0]
                entrada = {
                    "items": pagina["items"],
                    "regiones_protegidas": [z["poligono"] for z in pagina.get("zonas_protegidas", [])
                                            if z.get("poligono")],
                }
                cfg["raw_sha256"] = pagina["raw_sha256"]
                cfg.update(entrada)
                write_json(salida, entrada)

        dispatch_job(lote, args.tiempo_maximo, photoshop, entregar=entregar)
    finally:
        detener.set()
        preparacion.join()
