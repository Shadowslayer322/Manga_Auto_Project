"""Traducción y typeo para los perfiles y PSD del motor de MANGAIA."""

import argparse
from collections import Counter
from pathlib import Path
import re
import sys

from PIL import Image

from flujo_en_vivo import limpiar_en_orden, procesar_en_vivo
from salidas import abrir_prueba, registrar_raw, salida_procesar
from typeo_core import BASE, ROLES, TypeoError, detect_series_from_name, read_json, resolve_photoshop_exe, sha256, write_json
from typeo_pipeline import compose_pages, dispatch_job, filtrar_pendientes_typeo, finish_job, prepare_job

PROTEGIDOS = {"decoracion", "respiracion", "vacio", "sfx", "signo_aislado", "numero_aislado"}
IMAGENES = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}


def caja(poligono):
    x, y = zip(*poligono)
    return [min(x), min(y), max(x) + 1, max(y) + 1]


def geometria(imagenes, perfiles, *, contornos=None):
    rutas = [imagenes] if imagenes.is_file() else sorted(
        p for p in imagenes.iterdir() if p.is_file() and p.suffix.lower() in IMAGENES)
    if not rutas or len({p.stem.casefold() for p in rutas}) != len(rutas):
        raise TypeoError("Se necesitan imágenes con nombres base únicos.")
    paginas = []
    for raw in rutas:
        perfil = read_json(perfiles if perfiles.is_file() else perfiles / (raw.stem + ".json"))
        with Image.open(raw) as imagen:
            ancho, alto = imagen.size
        if perfil["size"] != [ancho, alto]:
            raise TypeoError(f"{raw.name}: el perfil corresponde a otras dimensiones.")
        globos = {g["id"]: g for g in perfil.get("balloons", [])}
        textos = perfil.get("text", [])
        ids = [t.get("id") for t in textos]
        if not all(isinstance(i, str) and i for i in ids) or len(set(ids)) != len(ids):
            raise TypeoError(f"{raw.name}: cada región del perfil necesita un ID único.")
        zonas, protegidas = [], []
        por_id = dict(zip(ids, textos))
        for texto in textos:
            if texto.get("role") in {"titulo_editorial", "credito", "autor", "aviso_revista", "folio"}:
                continue
            globo = globos.get(texto.get("balloon"))
            if texto.get("balloon") is not None and globo is None:
                raise TypeoError(f"{raw.name}: globo inexistente para {texto['id']}.")
            if texto.get("role") in PROTEGIDOS or (globo and globo.get("role") in PROTEGIDOS):
                protegidas.append({"id": texto["id"], "poligono": texto["polygon"]})
                continue
            contorno = (globo.get("polygon") or (contornos or {}).get(globo["id"])) if globo else texto["polygon"]
            if not contorno:
                raise TypeoError(f"{raw.name}: falta el contorno del globo {globo['id']} para el typeo.")
            generativo = (not globo or texto.get("limpieza") == "generativa" or
                          globo.get("fondo") in {"tramado", "transparente"})
            tratamiento = texto.get("limpieza") or (globo or {}).get("fondo")
            metodo = tratamiento if tratamiento in {"blanco", "negro"} else ("relleno_generativo" if generativo else "blanco")
            rol = texto.get("rol_fuente") or (globo or {}).get("rol_fuente")
            if not rol and globo:
                forma, tipo = globo.get("shape"), globo.get("type")
                rol = {"normal": "normal", "grito": "grito", "miedo": "miedo",
                       "alegria": "emocion", "cuadro": "narrador"}.get(tipo)
                if not rol:
                    rol = {"pensamiento": "pensamiento", "voz_baja": "murmullo",
                           "electronico": "pantalla", "explosivo": "grito"}.get(forma)
            if rol and rol not in ROLES:
                raise TypeoError(f"{raw.name}: rol tipográfico desconocido para {texto['id']}: {rol}")
            zonas.append({
                "id": texto["id"], "texto_original": "", "rol_revisado": rol,
                "tipo_contenedor": "globo" if globo else "rotulo", "box_contenedor": caja(contorno),
                "poligono_globo": contorno if globo else None, "poligono_panel": [],
                "forma_globo": globo.get("shape") if globo else None,
                "metodo_limpieza": metodo,
                "globo_perfil": texto.get("balloon"),
            })
        compartidos = Counter(z["globo_perfil"] for z in zonas if z["globo_perfil"] is not None)
        for zona in zonas:
            if compartidos[zona["globo_perfil"]] > 1:
                zona["box_contenedor"] = caja(por_id[zona["id"]]["polygon"])
        paginas.append({"archivo": raw.name, "width": ancho, "height": alto,
                        "raw_sha256": sha256(raw), "zonas": zonas, "zonas_protegidas": protegidas})
    return {"version": 1, "estado": "pendiente_revision", "paginas": paginas}


def procesar(args):
    """Valida el trabajo editorial antes de abrir Photoshop y encadena las dos colas."""
    raiz = BASE.parent
    raw = args.imagenes.resolve()
    if not raw.is_dir():
        raise TypeoError("Indica la carpeta de RAW del capítulo.")
    salida = args.salida.resolve()
    fuentes = args.lienzos or args.perfiles
    if not fuentes.is_dir() and not args.en_vivo:
        raise TypeoError("Indica la carpeta de perfiles o lienzos preparados.")
    if salida.is_relative_to(raw) or salida.is_relative_to(fuentes.resolve()):
        raise TypeoError("La salida debe estar fuera de las carpetas de RAW y lienzos o perfiles.")
    rutas = sorted(p for p in raw.iterdir() if p.is_file() and p.suffix.lower() in IMAGENES)
    if not rutas or len({p.stem.casefold() for p in rutas}) != len(rutas):
        raise TypeoError("La carpeta RAW debe contener páginas con nombres base únicos.")
    modelo = None
    if args.serie:
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", args.serie):
            raise TypeoError("Identificador de serie inválido.")
        serie_limpieza = detect_series_from_name(args.serie) or args.serie.lower()
        candidato = raiz / "aprendizaje_series" / f"serie-{serie_limpieza}" / "estilos_aprendidos.json"
        if not args.lienzos and candidato.is_file():
            modelo = candidato
    photoshop = resolve_photoshop_exe(args.photoshop)
    if args.en_vivo:
        for carpeta in (fuentes, args.geometria, args.guion):
            carpeta.mkdir(parents=True, exist_ok=True)
        prueba, trabajo, estado = salida_procesar(salida, raw, args.reanudar_limpieza)
        registrar_raw(trabajo, rutas)
        print(f"Carpeta de la prueba: {prueba}", flush=True)
        procesar_en_vivo(args, raw, fuentes.resolve(), prueba, trabajo, photoshop, rutas, modelo,
                         estado_path=estado, serie=args.serie)
        return

    composicion = compose_pages(args.guion, args.geometria, raw_dir=raw, require_roles=True, serie=args.serie)
    paginas = composicion[1]
    if {p["archivo"] for p in paginas} != {p.name for p in rutas}:
        raise TypeoError("La geometría y el guion deben cubrir todas las RAW del capítulo.")
    if args.perfiles:
        for pagina in paginas:
            perfil = fuentes / (Path(pagina["archivo"]).stem + ".json")
            if not perfil.is_file():
                raise TypeoError(f"Falta el perfil de limpieza {perfil}")
    prueba, trabajo, estado = salida_procesar(salida, raw, args.reanudar_limpieza)
    registrar_raw(trabajo, rutas)
    print(f"Carpeta de la prueba: {prueba}", flush=True)
    limpios = limpiar_en_orden(args, raw, fuentes.resolve(), prueba, trabajo, photoshop, rutas, modelo,
                               en_vivo=False)
    pendientes = {p.name for p in filtrar_pendientes_typeo(estado, limpios, rutas)}
    if not pendientes:
        print(f"Los PSD del capítulo ya están guardados en {limpios}.", flush=True)
        return
    contrato = {**composicion[0], "paginas": [p for p in composicion[0]["paginas"] if p["archivo"] in pendientes]}
    lote = prepare_job(args.guion, args.geometria, trabajo / "typeo", raw_dir=raw,
                       clean_dir=limpios, composition=(contrato, [p for p in paginas if p["archivo"] in pendientes]),
                       final_dir=limpios, in_place=True, estado_path=estado, serie=args.serie)
    print(f"Iniciando typeo en Photoshop. Trabajo: {lote}", flush=True)
    dispatch_job(lote, args.tiempo_maximo, photoshop)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="comando", required=True)
    draft = commands.add_parser("geometria", help="Borrador de geometría desde los perfiles de limpieza")
    draft.add_argument("imagenes", type=Path)
    draft.add_argument("perfiles", type=Path)
    draft.add_argument("salida", type=Path)
    typeo = commands.add_parser("typeo", help="Composición sobre copias de los PSD limpios")
    typeo.add_argument("imagenes", type=Path)
    typeo.add_argument("psd_limpios", type=Path)
    typeo.add_argument("geometria", type=Path)
    typeo.add_argument("guion", type=Path)
    typeo.add_argument("--salida", type=Path, default=BASE.parent / "outputs/typeo")
    typeo.add_argument("--paginas", help="Nombres base separados por coma, por ejemplo 002,005")
    typeo.add_argument("--serie", help="Cargar el perfil tipográfico de la serie")
    typeo.add_argument("--preparar", action="store_true", help="Preparar el trabajo sin abrir Photoshop")
    dispatch = commands.add_parser("despachar", help="Abrir un trabajo preparado en Photoshop")
    dispatch.add_argument("trabajo", type=Path)
    dispatch.add_argument("--photoshop", type=Path)
    dispatch.add_argument("--tiempo-maximo", type=int, default=900)
    verify = commands.add_parser("verificar", help="Verificar un JSX ejecutado desde Photoshop")
    verify.add_argument("trabajo", type=Path)
    flujo = commands.add_parser("procesar", help="Limpiar y colocar texto automáticamente en Photoshop")
    flujo.add_argument("imagenes", type=Path)
    flujo.add_argument("geometria", type=Path)
    flujo.add_argument("guion", type=Path)
    flujo.add_argument("salida", type=Path, nargs="?", default=BASE.parent / "outputs",
                       help="Carpeta donde se crean las pruebas o prueba anterior al reanudar")
    fuentes = flujo.add_mutually_exclusive_group(required=True)
    fuentes.add_argument("--perfiles", type=Path, help="Generar los lienzos desde los perfiles de la IA")
    fuentes.add_argument("--lienzos", type=Path, help="Usar la carpeta de lienzos ya preparados")
    flujo.add_argument("--serie", help="Cargar el modelo aprendido de la serie al generar los lienzos")
    flujo.add_argument("--reanudar-limpieza", action="store_true", help="Reusar PSD completos del mismo capítulo")
    flujo.add_argument("--en-vivo", action="store_true",
                       help="Abrir todas las RAW y esperar entradas por página en carpetas de geometría y guion")
    flujo.add_argument("--photoshop", type=Path)
    flujo.add_argument("--accion", default="GenFillAuto")
    flujo.add_argument("--grupo", default="MangaAuto")
    flujo.add_argument("--tiempo-maximo", type=int, default=900)
    args = parser.parse_args()
    if args.comando in {"procesar", "despachar"} and args.tiempo_maximo <= 0:
        parser.error("El tiempo máximo debe ser positivo.")
    try:
        if args.comando == "geometria":
            if args.salida.exists():
                raise TypeoError(f"Ya existe {args.salida}. Elige otra salida.")
            datos = geometria(args.imagenes, args.perfiles)
            write_json(args.salida, datos, exclusive=True)
            print(args.salida.resolve(), flush=True)
        elif args.comando == "typeo":
            seleccion = [p.strip() for p in args.paginas.split(",")] if args.paginas else None
            raw = args.imagenes.resolve()
            composicion = compose_pages(args.guion, args.geometria, selected=seleccion,
                                        raw_dir=raw, serie=args.serie)
            prueba, trabajo = abrir_prueba(args.salida.resolve(), raw)
            finales = prueba / "psd_capitulo"
            estado = trabajo / "typeo_estado.json"
            contrato, paginas = composicion
            raws = [raw / p["archivo"] for p in paginas]
            pendientes = {p.name for p in filtrar_pendientes_typeo(estado, finales, raws)}
            if pendientes:
                contrato = {**contrato, "paginas": [p for p in contrato["paginas"] if p["archivo"] in pendientes]}
                lote = prepare_job(args.guion, args.geometria, trabajo / "typeo", raw_dir=raw,
                                   clean_dir=args.psd_limpios, final_dir=finales, estado_path=estado,
                                   composition=(contrato, [p for p in paginas if p["archivo"] in pendientes]),
                                   serie=args.serie)
                print(f"Trabajo preparado: {lote}", flush=True)
                if not args.preparar:
                    dispatch_job(lote)
            else:
                print(f"Los PSD solicitados ya están guardados en {finales}.", flush=True)
        elif args.comando == "despachar":
            dispatch_job(args.trabajo, args.tiempo_maximo, args.photoshop)
        elif args.comando == "procesar":
            procesar(args)
        else:
            trabajo = args.trabajo.resolve()
            resumen = finish_job(trabajo, read_json(trabajo))
            print(f"{resumen['paginas']} páginas verificadas y {resumen['capas_editables']} capas editables.")
    except (ImportError, TypeoError, OSError, ValueError, KeyError) as exc:
        print(f"[{args.comando}] {exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print(f"[{args.comando}] Interrumpido.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
