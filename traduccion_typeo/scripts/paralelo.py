"""Coordinación paralela de propuestas, recortes 1:1, publicación atómica y validación por lotes."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from editorial import alertas_propuestas, preparar_encargo, preparar_propuestas, publicar_json_atomico, vincular_o_copiar
from mangaia import IMAGENES
from text_policy import protected_reason
from typeo_core import BASE, TypeoError, bind_translation, detect_series_from_name, load_series_profile, read_json, sha256, validate_geometry
from typeo_pipeline import compose_documents

RAIZ = BASE.parent
MOTOR = RAIZ / "motor_lienzos" / "crea_los_lienzos.py"
if str(RAIZ / "motor_lienzos") not in sys.path:
    sys.path.insert(0, str(RAIZ / "motor_lienzos"))
from marcas_agua import detectar_marcas_agua_fijas


def detectar_serie_y_modelo(identificador: str, serie_explicita: str | None = None) -> tuple[str, Path | None]:
    if serie_explicita:
        serie = detect_series_from_name(serie_explicita) or serie_explicita.strip().lower()
    else:
        serie = detect_series_from_name(identificador) or identificador.rsplit("-", 1)[0].strip().lower()
    modelo = RAIZ / "aprendizaje_series" / f"serie-{serie}" / "estilos_aprendidos.json"
    return serie, (modelo if modelo.is_file() else None)


def resolver_contexto(objetivo: str, *, raw_dir: Path | None = None, serie: str | None = None) -> dict:
    ruta_obj = Path(objetivo)
    if raw_dir is not None:
        carpeta = ruta_obj.resolve()
        raw = raw_dir.resolve()
        identificador = carpeta.name
    elif (RAIZ / "capitulos" / objetivo / "raw").is_dir() or not ruta_obj.exists():
        carpeta = (RAIZ / "capitulos" / objetivo).resolve()
        raw = carpeta / "raw"
        identificador = objetivo
    else:
        carpeta = ruta_obj.resolve()
        raw = carpeta / "raw" if (carpeta / "raw").is_dir() else carpeta
        identificador = carpeta.name

    if not raw.is_dir():
        raise TypeoError(f"No existe la carpeta RAW: {raw}")
    paginas = sorted(p for p in raw.iterdir() if p.is_file() and p.suffix.lower() in IMAGENES)
    if not paginas:
        raise TypeoError(f"No hay imágenes RAW en {raw}")
    if len({p.stem.casefold() for p in paginas}) != len(paginas):
        raise TypeoError(f"Nombres base duplicados en {raw}")

    nom_serie, modelo = detectar_serie_y_modelo(identificador, serie)
    perfil_serie = load_series_profile(nom_serie)
    return {
        "capitulo": identificador,
        "serie": nom_serie,
        "modelo_estilos": str(modelo) if modelo else None,
        "perfil_tipografico": perfil_serie["_path"] if perfil_serie else None,
        "skill_serie": perfil_serie["_skill_path"] if perfil_serie else None,
        "glosario_serie": perfil_serie["_glosario_path"] if perfil_serie else None,
        "carpeta": carpeta,
        "raw": raw,
        "perfiles": carpeta / "perfiles",
        "geometria": carpeta / "geometria",
        "guion": carpeta / "guion",
        "encargos": carpeta / "encargos_chat",
        "propuestas": carpeta / "encargos_chat" / "propuestas",
        "paginas": paginas,
    }


def estado_pagina(ctx: dict, raw: Path) -> dict:
    stem = raw.stem
    p_file = ctx["perfiles"] / f"{stem}.json"
    g_file = ctx["geometria"] / f"{stem}.json"
    t_file = ctx["guion"] / f"{stem}.json"

    perfil_ok = p_file.is_file()
    geo_ok = False
    if g_file.is_file():
        try:
            g_doc = read_json(g_file)
            geo_ok = g_doc.get("estado") == "revisada"
        except Exception:
            geo_ok = False
    guion_ok = t_file.is_file()

    return {
        "archivo": raw.name,
        "stem": stem,
        "perfil": perfil_ok,
        "geometria": geo_ok,
        "guion": guion_ok,
        "completa": perfil_ok and geo_ok and guion_ok,
    }


def renderizar_recorte_con_regla(
    imagen_rgb: Image.Image,
    caja: list[int] | tuple[int, int, int, int],
    *,
    margen: int = 90,
    etiqueta: str = "",
) -> Image.Image:
    ancho, alto = imagen_rgb.size
    x0, y0, x1, y1 = [int(round(v)) for v in caja]
    cx0 = max(0, x0 - margen)
    cy0 = max(0, y0 - margen)
    cx1 = min(ancho, x1 + margen)
    cy1 = min(alto, y1 + margen)

    recorte = imagen_rgb.crop((cx0, cy0, cx1, cy1)).copy()
    draw_crop = ImageDraw.Draw(recorte)
    draw_crop.rectangle((x0 - cx0, y0 - cy0, x1 - cx0, y1 - cy0), outline="#ff2244", width=2)

    pad_top, pad_left, pad_right, pad_bottom = 30, 52, 14, 18
    rw, rh = recorte.size
    lienzo = Image.new("RGB", (rw + pad_left + pad_right, rh + pad_top + pad_bottom), (28, 30, 36))
    lienzo.paste(recorte, (pad_left, pad_top))
    draw = ImageDraw.Draw(lienzo)
    font = ImageFont.load_default(size=11)

    paso = 50 if max(rw, rh) <= 500 else 100
    primer_x = ((cx0 + paso - 1) // paso) * paso
    for gx in range(primer_x, cx1, paso):
        lx = pad_left + (gx - cx0)
        draw.line((lx, pad_top - 6, lx, pad_top), fill="#8ab4f8", width=1)
        draw.text((max(2, lx - 12), 14), str(gx), fill="#e8eaed", font=font)

    primer_y = ((cy0 + paso - 1) // paso) * paso
    for gy in range(primer_y, cy1, paso):
        ly = pad_top + (gy - cy0)
        draw.line((pad_left - 6, ly, pad_left, ly), fill="#8ab4f8", width=1)
        draw.text((4, max(pad_top, ly - 6)), str(gy), fill="#e8eaed", font=font)

    titulo = f"{etiqueta} | RAW [{cx0},{cy0}]..[{cx1},{cy1}] | alerta [{x0},{y0},{x1},{y1}]".strip(" |")
    draw.text((pad_left, 2), titulo, fill="#fdd663", font=font)
    return lienzo


def generar_recortes_alertas(
    ctx: dict,
    *,
    paginas_filtro: set[str] | None = None,
    margen: int = 90,
    caja_manual: tuple[int, int, int, int] | None = None,
) -> list[str]:
    destino_dir = ctx["propuestas"] / "recortes"
    destino_dir.mkdir(parents=True, exist_ok=True)
    generados: list[str] = []

    if caja_manual is not None:
        objetivos = [p for p in ctx["paginas"] if not paginas_filtro or p.stem in paginas_filtro]
        for raw in objetivos:
            with Image.open(raw) as src:
                rgb = src.convert("RGB")
            x0, y0, x1, y1 = caja_manual
            img = renderizar_recorte_con_regla(rgb, caja_manual, margen=margen, etiqueta=f"{raw.name} manual")
            out = destino_dir / f"{raw.stem}_manual_{x0}_{y0}_{x1}_{y1}.png"
            img.save(out)
            generados.append(str(out))
        return generados

    por_nombre = {p.name: p for p in ctx["paginas"]}
    for nombre, cajas in alertas_propuestas(ctx["propuestas"]).items():
        raw = por_nombre.get(nombre)
        if raw is None or (paginas_filtro and raw.stem not in paginas_filtro):
            continue
        if not cajas:
            continue
        with Image.open(raw) as src:
            rgb = src.convert("RGB")
        for idx, alerta in enumerate(cajas, 1):
            caja = alerta.get("caja")
            if not caja or len(caja) != 4:
                continue
            motivo = alerta.get("sugerencia") or alerta.get("motivo") or "revisar"
            img = renderizar_recorte_con_regla(
                rgb, caja, margen=margen, etiqueta=f"{nombre} A{idx} ({motivo})"
            )
            out = destino_dir / f"{raw.stem}_A{idx:02d}.png"
            img.save(out)
            generados.append(str(out))
    return generados


def generar_resumen_rapido(ctx: dict, paginas, huellas) -> Path | None:
    """Genera un resumen compacto de 1 linea por elemento para lectura rapida de la IA."""
    if not paginas:
        return None
    alertas_por_pag = alertas_propuestas(ctx["propuestas"])

    def _bbox(poly):
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        return [min(xs), min(ys), max(xs) + 1, max(ys) + 1]

    lineas = [f"# Resumen rapido: {ctx['capitulo']} ({len(ctx['paginas'])} paginas)"]
    for raw in paginas:
        pfile = ctx["propuestas"] / raw.stem / "perfil.json"
        if not pfile.is_file():
            continue
        p = read_json(pfile)
        raw_gray = cv2.imread(str(raw), cv2.IMREAD_GRAYSCALE) if raw.is_file() else None
        lineas.append(f"\n== {raw.name} size={p.get('size')} sha256={huellas[raw.name]} ==")
        for b in p.get("balloons", []):
            bb = _bbox(b["polygon"]) if "polygon" in b else b.get("seed")
            extra = ""
            if raw_gray is not None and "polygon" in b:
                lobulos = _detectar_lobulos_globo(raw_gray, b["polygon"])
                if lobulos:
                    resumen_lob = " ".join(
                        f"L{i}={lob['box']} T{i}={lob['texto_box']}" for i, lob in enumerate(lobulos, 1)
                    )
                    extra = f" | LOBULOS({len(lobulos)}): {resumen_lob}"
            lineas.append(f"  B {b['id']} | {b.get('shape')} | {b.get('fondo')} | {b.get('rol_fuente')} | {bb}{extra}")
        for t in p.get("text", []):
            bb = _bbox(t["polygon"])
            lineas.append(f"  T {t['id']} | {t.get('role')} | b={t.get('balloon')} | {t.get('rol_fuente')} | {bb}")
        for idx, al in enumerate(alertas_por_pag.get(raw.name, []), 1):
            lineas.append(f"  A{idx} {al.get('sugerencia') or al.get('motivo')} | {al.get('caja')}")

    destino = ctx["propuestas"] / "resumen_rapido.txt"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return destino


def preparar_capitulo(
    objetivo: str,
    *,
    raw_dir: Path | None = None,
    serie: str | None = None,
    tamano_lote: int = 6,
    prioritarias: int = 2,
    con_recortes: bool = False,
) -> dict:
    ctx = resolver_contexto(objetivo, raw_dir=raw_dir, serie=serie)
    for carpeta in (ctx["perfiles"], ctx["geometria"], ctx["guion"], ctx["encargos"]):
        carpeta.mkdir(parents=True, exist_ok=True)

    estados = [estado_pagina(ctx, p) for p in ctx["paginas"]]
    por_detectar = [raw for raw, estado in zip(ctx["paginas"], estados) if not estado["perfil"]]
    huellas = {raw.name: sha256(raw) for raw in por_detectar}
    preparar_propuestas(ctx["propuestas"], por_detectar, huellas)
    resumen_txt = generar_resumen_rapido(ctx, por_detectar, huellas)
    if ctx["raw"] == ctx["carpeta"] / "raw":
        preparar_encargo(ctx["carpeta"], ctx["paginas"], "completo", serie=ctx["serie"], detectar=False)
    recortes = generar_recortes_alertas(ctx) if con_recortes else []
    pendientes_lienzos = [e["stem"] for e in estados if not (e["perfil"] and e["geometria"])]
    pendientes_guion = [e["stem"] for e in estados if not e["guion"]]
    pendientes_totales = [e["stem"] for e in estados if not e["completa"]]

    lote_express = pendientes_totales[: max(0, prioritarias)]
    resto = pendientes_totales[len(lote_express) :]
    lotes_paralelos = [
        resto[i : i + tamano_lote] for i in range(0, len(resto), max(1, tamano_lote))
    ]

    plan = {
        "capitulo": ctx["capitulo"],
        "serie": ctx["serie"],
        "modelo_estilos": ctx["modelo_estilos"],
        "perfil_tipografico": ctx["perfil_tipografico"],
        "skill_serie": ctx["skill_serie"],
        "glosario_serie": ctx["glosario_serie"],
        "carpeta": str(ctx["carpeta"]),
        "raw_dir": str(ctx["raw"]),
        "perfiles_dir": str(ctx["perfiles"]),
        "geometria_dir": str(ctx["geometria"]),
        "guion_dir": str(ctx["guion"]),
        "propuestas_dir": str(ctx["propuestas"]),
        "resumen_rapido": str(resumen_txt) if resumen_txt else None,
        "glosario_borrador": str(ctx["encargos"] / "glosario_y_guion_base.json"),
        "total_paginas": len(ctx["paginas"]),
        "paginas_todas": [p.stem for p in ctx["paginas"]],
        "pendientes_lienzos_geometria": pendientes_lienzos,
        "pendientes_guion": pendientes_guion,
        "pendientes_totales": pendientes_totales,
        "lote_prioritario": lote_express,
        "lotes_paralelos": lotes_paralelos,
        "recortes_1a1": len(recortes),
    }
    publicar_json_atomico(ctx["encargos"] / "plan_paralelo.json", plan)
    return plan


def validar_paginas(
    objetivo: str,
    *,
    raw_dir: Path | None = None,
    serie: str | None = None,
    paginas_filtro: set[str] | None = None,
    verificar_mascaras: bool = False,
    solo_lienzos_geometria: bool = False,
) -> dict:
    ctx = resolver_contexto(objetivo, raw_dir=raw_dir, serie=serie)
    seleccion = [p for p in ctx["paginas"] if not paginas_filtro or p.stem in paginas_filtro]
    if not seleccion:
        raise TypeoError(f"{ctx['capitulo']}: ninguna página coincide con el filtro solicitado.")

    errores: list[str] = []
    advertencias_revisar: dict[str, list] = {}
    globos_dobles_sin_separar: dict[str, list] = {}
    geo_paginas: list[dict] = []
    guion_paginas: list[dict] = []

    for raw in seleccion:
        stem = raw.stem
        p_path = ctx["perfiles"] / f"{stem}.json"
        g_path = ctx["geometria"] / f"{stem}.json"
        t_path = ctx["guion"] / f"{stem}.json"

        if not p_path.is_file():
            errores.append(f"{raw.name}: falta {p_path}")
        else:
            try:
                perfil = read_json(p_path)
                with Image.open(raw) as im:
                    ancho, alto = im.size
                if perfil.get("size") != [ancho, alto]:
                    errores.append(f"{raw.name}: size en perfil {perfil.get('size')} != {[ancho, alto]}")
            except Exception as exc:
                errores.append(f"{raw.name}: perfil inválido ({exc})")

        if not g_path.is_file():
            errores.append(f"{raw.name}: falta {g_path}")
        else:
            try:
                g_doc = read_json(g_path)
                if g_doc.get("estado") != "revisada":
                    errores.append(f"{raw.name}: geometría con estado={g_doc.get('estado')!r} (debe ser 'revisada')")
                datos_g = g_doc.get("paginas", [])
                if [p.get("archivo") for p in datos_g] != [raw.name]:
                    errores.append(f"{raw.name}: geometría no contiene únicamente {raw.name}")
                else:
                    geo_paginas.extend(datos_g)
            except Exception as exc:
                errores.append(f"{raw.name}: geometría inválida ({exc})")

        if not solo_lienzos_geometria:
            if not t_path.is_file():
                errores.append(f"{raw.name}: falta {t_path}")
            else:
                try:
                    t_doc = read_json(t_path)
                    datos_t = t_doc.get("paginas", [])
                    if [p.get("archivo") for p in datos_t] != [raw.name]:
                        errores.append(f"{raw.name}: guion no contiene únicamente {raw.name}")
                    else:
                        guion_paginas.extend(datos_t)
                except Exception as exc:
                    errores.append(f"{raw.name}: guion inválido ({exc})")

    if not errores and geo_paginas:
        try:
            geo_lote = {"version": 1, "estado": "revisada", "paginas": geo_paginas}
            if solo_lienzos_geometria:
                validate_geometry(geo_lote, raw_dir=ctx["raw"])
            else:
                with redirect_stdout(io.StringIO()):
                    compose_documents({"version": 1, "paginas": guion_paginas}, geo_lote,
                                      raw_dir=ctx["raw"], require_roles=True, serie=ctx["serie"])
        except Exception as exc:
            errores.append(f"Validación geométrica/tipográfica: {exc}")

    if not errores and verificar_mascaras:
        base_tmp = RAIZ / "work" / "validacion_paralela"
        base_tmp.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix=f"{ctx['capitulo']}_", dir=base_tmp) as tmp:
            tmp_dir = Path(tmp)
            sub_raw = tmp_dir / "raw"
            sub_perfiles = tmp_dir / "perfiles"
            sub_out = tmp_dir / "mascaras"
            sub_raw.mkdir()
            sub_perfiles.mkdir()
            for raw in seleccion:
                vincular_o_copiar(raw, sub_raw / raw.name)
                vincular_o_copiar(ctx["perfiles"] / f"{raw.stem}.json", sub_perfiles / f"{raw.stem}.json")
            cmd = [
                sys.executable,
                str(MOTOR),
                str(sub_raw),
                str(sub_perfiles),
                "-o",
                str(sub_out),
                "--solo-mascaras",
            ]
            if ctx["modelo_estilos"]:
                cmd.extend(["--modelo-estilos", ctx["modelo_estilos"]])
            proc = subprocess.run(cmd, capture_output=True, text=True)
            if proc.returncode != 0:
                errores.append(f"crea_los_lienzos falló ({proc.returncode}): {proc.stderr.strip() or proc.stdout.strip()}")
            else:
                informes = list(sub_out.rglob("informe.json"))
                if not informes:
                    errores.append("crea_los_lienzos no generó informe.json")
                else:
                    informe = read_json(informes[0])
                    for raw in seleccion:
                        info_p = informe.get(raw.name, {})
                        sin_trazos = info_p.get("regiones_sin_trazos") or []
                        omitidos = info_p.get("globos_omitidos") or []
                        revisar = (info_p.get("revision_bloques") or {}).get("revisar") or []
                        if sin_trazos:
                            errores.append(f"{raw.name}: regiones_sin_trazos={sin_trazos}")
                        if omitidos:
                            errores.append(f"{raw.name}: globos_omitidos={omitidos}")
                        if revisar:
                            advertencias_revisar[raw.name] = revisar

    if not errores and geo_paginas:
        por_archivo = {p["archivo"]: p for p in geo_paginas}
        for raw in seleccion:
            prop_path = ctx["propuestas"] / raw.stem / "perfil.json"
            geo_pag = por_archivo.get(raw.name)
            if not prop_path.is_file() or not geo_pag or not raw.is_file():
                continue
            raw_gray = cv2.imread(str(raw), cv2.IMREAD_GRAYSCALE)
            if raw_gray is None:
                continue
            prop = read_json(prop_path)
            zonas_por_globo: dict[str, list[dict]] = {}
            for z in geo_pag.get("zonas", []):
                gp = z.get("globo_perfil")
                if gp:
                    zonas_por_globo.setdefault(gp, []).append(z)
            pendientes_dobles = []
            for b in prop.get("balloons", []):
                bid = b.get("id")
                asignadas = zonas_por_globo.get(bid, [])
                if len(asignadas) != 1 or any(z.get("globo_unico_confirmado") for z in asignadas):
                    continue
                if "polygon" in b:
                    lobulos = _detectar_lobulos_globo(raw_gray, b["polygon"])
                    if len(lobulos) >= 2:
                        pendientes_dobles.append({"globo": bid, "lobulos": lobulos})
            if pendientes_dobles:
                globos_dobles_sin_separar[raw.name] = pendientes_dobles

    return {
        "capitulo": ctx["capitulo"],
        "serie": ctx["serie"],
        "perfil_tipografico": ctx["perfil_tipografico"],
        "paginas_validadas": [p.name for p in seleccion],
        "ok": len(errores) == 0,
        "errores": errores,
        "cajas_revisar_motor": advertencias_revisar,
        "globos_dobles_sin_separar": globos_dobles_sin_separar,
    }


ESTILOS_LIMPIEZA: dict[str, dict] = {
    "blanco": {
        "method": "ink_and_halo",
        "ink_tones": [{"gray": [0, 162]}],
        "halo_tones": [{"gray": [163, 212]}],
        "halo_radius": 2,
        "transition": 1,
        "min_area": 2,
        "limpieza": "blanco",
    },
    "negro": {
        "method": "ink_and_halo",
        "ink_tones": [{"gray": [175, 255]}],
        "halo_tones": [{"gray": [32, 174]}],
        "halo_radius": 2,
        "transition": 1,
        "fill_holes": True,
        "min_area": 2,
        "limpieza": "negro",
    },
    "halo_oscuro": {
        "method": "ink_and_halo",
        "ink_tones": [{"gray": [0, 150]}],
        "halo_tones": [{"gray": [151, 255]}],
        "halo_radius": 9,
        "transition": 2,
        "min_area": 45,
        "fill_holes": True,
        "margin": 2,
        "limpieza": "generativa",
    },
    "luz_trama": {
        "method": "ink_and_halo",
        "ink_tones": [{"gray": [175, 255]}],
        "halo_tones": [{"gray": [70, 174]}],
        "halo_radius": 2,
        "transition": 1,
        "fill_holes": True,
        "min_area": 6,
        "limpieza": "generativa",
    },
    "editorial_halo": {
        "method": "ink_and_halo",
        "ink_tones": [{"gray": [0, 150]}],
        "halo_tones": [{"gray": [151, 255]}],
        "halo_radius": 6,
        "transition": 1,
        "min_area": 35,
        "fill_holes": True,
        "margin": 2,
        "limpieza": "generativa",
    },
    "generativa": {
        "method": "ink_and_halo",
        "ink_tones": [{"gray": [0, 162]}],
        "halo_tones": [{"gray": [163, 212]}],
        "halo_radius": 2,
        "transition": 1,
        "min_area": 2,
        "limpieza": "generativa",
    },
    "polygon_generativa": {"method": "polygon", "limpieza": "generativa"},
}


def _rect_poly(box: list[int] | tuple[int, int, int, int], w: int, h: int) -> list[list[int]]:
    x0 = max(0, min(w - 2, int(round(box[0]))))
    y0 = max(0, min(h - 2, int(round(box[1]))))
    x1 = max(x0 + 1, min(w - 1, int(round(box[2]))))
    y1 = max(y0 + 1, min(h - 1, int(round(box[3]))))
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def _poly_bbox(poly: list[list[int]], w: int, h: int) -> list[int]:
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    return [max(0, min(xs)), max(0, min(ys)), min(w, max(xs) + 1), min(h, max(ys) + 1)]


def _extraer_globo_recortado(raw_path: Path, clip_box: list[int], seed_xy: list[int]) -> list[list[int]]:
    x0, y0, x1, y1 = [int(v) for v in clip_box]
    with Image.open(raw_path) as src:
        gray = np.asarray(src.convert("L"))
    sub = gray[y0:y1, x0:x1]
    white = (sub >= 210).astype(np.uint8) * 255
    h, w = white.shape
    mask = np.zeros((h + 2, w + 2), np.uint8)
    sx, sy = int(seed_xy[0]) - x0, int(seed_xy[1]) - y0
    cv2.floodFill(white, mask, (sx, sy), 128)
    region = (white == 128).astype(np.uint8) * 255
    cnts, _ = cv2.findContours(region, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        raise TypeoError(f"No se pudo segmentar globo nuevo en {raw_path.name} ({clip_box}, {seed_xy})")
    best = max(cnts, key=cv2.contourArea)
    eps = 0.002 * cv2.arcLength(best, True)
    approx = cv2.approxPolyDP(best, eps, True)
    return [[int(pt[0][0] + x0), int(pt[0][1] + y0)] for pt in approx]


def _resolver_poligono(item: dict, w: int, h: int, clave_poly: str = "polygon", clave_box: str = "box") -> list[list[int]]:
    if item.get(clave_poly):
        return [[int(p[0]), int(p[1])] for p in item[clave_poly]]
    if item.get(clave_box):
        return _rect_poly(item[clave_box], w, h)
    raise TypeoError(f"Falta {clave_poly} o {clave_box} en elemento {item.get('id', '?')}")


def _detectar_lobulos_globo(raw_gray: np.ndarray, poly: list[list[int]]) -> list[dict]:
    """Detecta si un contorno continuo contiene 2+ lobulos con bloques de tinta separados."""
    if raw_gray is None or len(poly) < 3:
        return []
    H, W = raw_gray.shape[:2]
    pts = np.array(poly, dtype=np.int32)
    x0, y0 = int(pts[:, 0].min()), int(pts[:, 1].min())
    x1, y1 = int(pts[:, 0].max()), int(pts[:, 1].max())
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    if bw < 60 or bh < 60:
        return []

    mask_pad = np.zeros((bh + 2, bw + 2), dtype=np.uint8)
    cv2.fillPoly(mask_pad, [pts - [x0 - 1, y0 - 1]], 255)
    mask = mask_pad[1:-1, 1:-1]
    total_area = int((mask > 0).sum())
    if total_area < 2500:
        return []

    k_open = max(7, int(min(bw, bh) * 0.08) | 1)
    body = cv2.morphologyEx(mask, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k_open, k_open)))
    if body.sum() == 0:
        body = mask

    raw_crop = raw_gray[y0 : y1 + 1, x0 : x1 + 1]
    k_er = max(9, int(round(min(W, H) * 0.014)) | 1)
    eroded = cv2.erode(mask, np.ones((k_er, k_er), np.uint8))
    ink = (raw_crop < 170) & (eroded > 0)

    def _split_axis(span_prof: np.ndarray, ink_1d: np.ndarray, axis_len: int, merge_px: int, min_gap_px: int, *, horizontal: bool) -> list[int]:
        has_ink = (ink_1d > 0).astype(np.uint8)
        if int(has_ink.sum()) < 10:
            return []
        dil = cv2.dilate(has_ink.reshape(1, -1), np.ones((1, merge_px | 1), np.uint8)).ravel()
        runs: list[tuple[int, int]] = []
        in_r, s = False, 0
        for i, v in enumerate(dil):
            if v and not in_r:
                s, in_r = i, True
            elif not v and in_r:
                runs.append((s, i))
                in_r = False
        if in_r:
            runs.append((s, axis_len))
        runs = [(a, b) for a, b in runs if int(ink_1d[a:b].sum()) >= 30]
        if len(runs) < 2:
            return []

        wide_gap_x = max(28, int(round(W * 0.042)))
        cuts: list[int] = []
        for (a1, b1), (a2, b2) in zip(runs, runs[1:]):
            nz1 = np.where(ink_1d[a1:b1] > 0)[0]
            nz2 = np.where(ink_1d[a2:b2] > 0)[0]
            if len(nz1) == 0 or len(nz2) == 0:
                continue
            r1_end = a1 + int(nz1[-1])
            r2_start = a2 + int(nz2[0])
            gap_w = r2_start - r1_end
            if gap_w < min_gap_px:
                continue
            h1 = float(span_prof[a1:b1].max())
            h2 = float(span_prof[a2:b2].max())
            pad = max(2, gap_w // 5)
            lo = min(r2_start, r1_end + pad)
            hi = max(lo + 1, r2_start - pad + 1)
            seg = span_prof[lo:hi]
            min_off = int(np.argmin(seg))
            hmid = float(seg[min_off])
            if hmid <= min(h1, h2) * 0.94:
                cuts.append(lo + min_off)
            elif horizontal and gap_w >= wide_gap_x and (bw >= bh * 1.15 or min(h1, h2) <= max(h1, h2) * 0.85):
                cuts.append((lo + min_off) if hmid <= min(h1, h2) * 0.96 else ((r1_end + r2_start) // 2))
        return cuts

    merge_x = max(13, int(round(W * 0.019)))
    min_gap_x = max(16, int(round(W * 0.022)))
    merge_y = max(15, int(round(H * 0.018)))
    min_gap_y = max(20, int(round(H * 0.022)))

    col_h = (body > 0).sum(axis=0).astype(np.float32)
    row_w = (body > 0).sum(axis=1).astype(np.float32)
    x_cuts = _split_axis(col_h, ink.sum(axis=0), bw, merge_x, min_gap_x, horizontal=True)
    y_cuts = _split_axis(row_w, ink.sum(axis=1), bh, merge_y, min_gap_y, horizontal=False)

    def _build_lobes(cuts: list[int], horizontal: bool) -> list[dict]:
        axis_len = bw if horizontal else bh
        bounds = [0] + cuts + [axis_len]
        out: list[dict] = []
        for a, b in zip(bounds, bounds[1:]):
            a_eff = a + (1 if a > 0 else 0)
            b_eff = b - (1 if b < axis_len else 0)
            if (b_eff - a_eff) < max(36, int(axis_len * 0.14)):
                continue
            sub_m = mask[:, a_eff:b_eff] if horizontal else mask[a_eff:b_eff, :]
            sub_i = ink[:, a_eff:b_eff] if horizontal else ink[a_eff:b_eff, :]
            if int(sub_i.sum()) < 30 or int((sub_m > 0).sum()) < total_area * 0.10:
                continue
            ys_m, xs_m = np.where(sub_m > 0)
            yi, xi = np.where(sub_i > 0)
            if horizontal:
                box = [int(x0 + a_eff + xs_m.min()), int(y0 + ys_m.min()), int(x0 + a_eff + xs_m.max()) + 1, int(y0 + ys_m.max()) + 1]
                tbox = [int(x0 + a_eff + xi.min()) - 3, int(y0 + yi.min()) - 3, int(x0 + a_eff + xi.max()) + 4, int(y0 + yi.max()) + 4]
            else:
                box = [int(x0 + xs_m.min()), int(y0 + a_eff + ys_m.min()), int(x0 + xs_m.max()) + 1, int(y0 + a_eff + ys_m.max()) + 1]
                tbox = [int(x0 + xi.min()) - 3, int(y0 + a_eff + yi.min()) - 3, int(x0 + xi.max()) + 4, int(y0 + a_eff + yi.max()) + 4]
            out.append({"box": box, "texto_box": tbox})
        if horizontal:
            out.sort(key=lambda d: -(d["box"][0] + d["box"][2]))
        else:
            out.sort(key=lambda d: (d["box"][1] + d["box"][3]))
        return out if len(out) >= 2 else []

    if x_cuts:
        res = _build_lobes(x_cuts, True)
        if res:
            return res
    if y_cuts:
        res = _build_lobes(y_cuts, False)
        if res:
            return res
    return []


def _recortar_poligono_a_caja(poly: list[list[int]], box: list[int], w: int, h: int) -> list[list[int]]:
    """Recorta el poligono real de un globo al sub-rectangulo de un lobulo."""
    x0 = max(0, min(w - 2, int(round(box[0]))))
    y0 = max(0, min(h - 2, int(round(box[1]))))
    x1 = max(x0 + 1, min(w, int(round(box[2]))))
    y1 = max(y0 + 1, min(h, int(round(box[3]))))
    if not poly or len(poly) < 3:
        return _rect_poly([x0, y0, min(w - 1, x1), min(h - 1, y1)], w, h)
    mask = np.zeros((h, w), dtype=np.uint8)
    cv2.fillPoly(mask, [np.array(poly, dtype=np.int32)], 255)
    clip = np.zeros((h, w), dtype=np.uint8)
    clip[y0:y1, x0:x1] = 255
    inter = cv2.bitwise_and(mask, clip)
    cnts, _ = cv2.findContours(inter, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        return _rect_poly([x0, y0, min(w - 1, x1), min(h - 1, y1)], w, h)
    best = max(cnts, key=cv2.contourArea)
    eps = 0.004 * cv2.arcLength(best, True)
    approx = cv2.approxPolyDP(best, eps, True)
    pts = [[int(pt[0][0]), int(pt[0][1])] for pt in approx]
    return pts if len(pts) >= 3 else _rect_poly([x0, y0, min(w - 1, x1), min(h - 1, y1)], w, h)


def _bloque_traducido(ident, fuente, rol):
    bloque = {"id": ident, "texto_original": fuente["orig"], "traduccion_es": fuente["es"], "rol_fuente": rol}
    if "pos" in fuente:
        bloque["pos"] = fuente["pos"]
    return bloque


def aplicar_manifiesto(
    objetivo: str,
    manifiesto_path: Path,
    *,
    raw_dir: Path | None = None,
    serie: str | None = None,
    validar_comp: bool = True,
) -> dict:
    """Ensambla y publica perfiles, geometria y guion de todo un capitulo desde un manifiesto JSON compacto."""
    ctx = resolver_contexto(objetivo, raw_dir=raw_dir, serie=serie)
    for carpeta in (ctx["perfiles"], ctx["geometria"], ctx["guion"]):
        carpeta.mkdir(parents=True, exist_ok=True)
    manifiesto = read_json(manifiesto_path)
    paginas_cfg = manifiesto.get("paginas", {})
    if not isinstance(paginas_cfg, dict) or not paginas_cfg:
        raise TypeoError("El manifiesto debe incluir un diccionario 'paginas'.")

    por_stem = {p.stem: p for p in ctx["paginas"]}
    documentos = []
    geo_paginas: list[dict] = []
    guion_paginas: list[dict] = []
    editables_por_pag: dict[str, int] = {}

    for stem, cfg in paginas_cfg.items():
        raw = por_stem.get(stem) or por_stem.get(Path(stem).stem)
        if raw is None:
            raise TypeoError(f"Pagina desconocida en manifiesto: {stem}")
        with Image.open(raw) as im:
            w, h = im.size
        digest = sha256(raw)
        panel_full = _rect_poly([0, 0, w - 1, h - 1], w, h)

        prop_path = ctx["propuestas"] / raw.stem / "perfil.json"
        prop = read_json(prop_path) if prop_path.is_file() else {"balloons": [], "text": []}
        B_prop = {b["id"]: b for b in prop.get("balloons", [])}
        T_prop = {t["id"]: t for t in prop.get("text", [])}

        balloons: list[dict] = []
        texts: list[dict] = []
        zonas: list[dict] = []
        bloques: list[dict] = []
        protegidas: list[dict] = []

        def _panel_poly(espec) -> list[list[int]]:
            if espec is None:
                return panel_full
            if isinstance(espec, list) and len(espec) == 4 and all(isinstance(v, (int, float)) for v in espec):
                return _rect_poly(espec, w, h)
            return [[int(p[0]), int(p[1])] for p in espec]

        raw_gray = None
        # 1. Globos heredados desde propuestas
        for bid, gcfg in (cfg.get("globos") or {}).items():
            if bid not in B_prop:
                raise TypeoError(f"{raw.name}: globo '{bid}' no existe en propuestas")
            b_base = dict(B_prop[bid])
            if gcfg.get("shape"):
                b_base["shape"] = gcfg["shape"]
            if gcfg.get("fondo"):
                b_base["fondo"] = gcfg["fondo"]
            rol_globo = gcfg.get("rol") or gcfg.get("rol_fuente") or b_base.get("rol_fuente") or "normal"
            b_base["rol_fuente"] = rol_globo
            fondo = b_base.get("fondo", "blanco")
            estilo_fondo = "negro" if fondo == "negro" else ("generativa" if fondo in {"transparente", "tramado"} else "blanco")
            balloons.append(b_base)

            partes = gcfg.get("partes")
            if partes:
                lobulos_auto = []
                if any(not (p.get("box") or p.get("texto_box") or p.get("texto_poly") or p.get("polygon")) for p in partes):
                    if raw_gray is None and raw.is_file():
                        raw_gray = cv2.imread(str(raw), cv2.IMREAD_GRAYSCALE)
                    if raw_gray is not None and "polygon" in b_base:
                        lobulos_auto = _detectar_lobulos_globo(raw_gray, b_base["polygon"])
                for idx, parte in enumerate(partes, 1):
                    tid = parte.get("id") or f"{bid}_{idx}"
                    rol_p = parte.get("rol") or rol_globo
                    est_name = parte.get("estilo") or estilo_fondo
                    est = dict(ESTILOS_LIMPIEZA[est_name])
                    lob_auto = lobulos_auto[idx - 1] if len(lobulos_auto) == len(partes) else None
                    if parte.get("texto_poly") or parte.get("texto_box") or parte.get("box"):
                        t_poly = _resolver_poligono(
                            parte, w, h,
                            clave_poly="texto_poly" if parte.get("texto_poly") else "polygon",
                            clave_box="texto_box" if parte.get("texto_box") else "box",
                        )
                    elif lob_auto is not None:
                        t_poly = _rect_poly(lob_auto["texto_box"], w, h)
                    elif f"{bid}_texto" in T_prop:
                        t_poly = T_prop[f"{bid}_texto"]["polygon"]
                    else:
                        raise TypeoError(f"{raw.name}: falta texto_box/box para parte {tid}")
                    texts.append({
                        "id": tid, "balloon": bid, "role": "dialogo",
                        "rol_fuente": rol_p, "polygon": t_poly, **est,
                    })
                    box_cont = parte.get("box") or (lob_auto["box"] if lob_auto is not None else _poly_bbox(t_poly, w, h))
                    box_cont = [max(0, int(box_cont[0])), max(0, int(box_cont[1])), min(w, int(box_cont[2])), min(h, int(box_cont[3]))]
                    lobe_poly = _recortar_poligono_a_caja(b_base.get("polygon") or [], box_cont, w, h)
                    metodo_limp = "negro" if est["limpieza"] == "negro" else ("relleno_generativo" if est["limpieza"] == "generativa" or fondo in {"transparente", "tramado"} else "blanco")
                    z = {
                        "id": tid,
                        "texto_original": parte["orig"],
                        "rol_revisado": rol_p,
                        "tipo_contenedor": "globo",
                        "box_contenedor": _poly_bbox(lobe_poly, w, h),
                        "poligono_globo": lobe_poly,
                        "poligono_panel": _panel_poly(parte.get("panel") or gcfg.get("panel")),
                        "forma_globo": b_base.get("shape"),
                        "metodo_limpieza": metodo_limp,
                        "globo_perfil": bid,
                    }
                    if "pos" in parte and isinstance(parte["pos"], (list, tuple)) and len(parte["pos"]) == 2:
                        z["centro_composicion"] = [float(parte["pos"][0]) * w / 1000, float(parte["pos"][1]) * h / 1000]
                    if fondo == "negro":
                        z.setdefault("relleno_rgb", [255, 255, 255])
                        z.setdefault("trazo_px", 0)
                    if parte.get("extra"):
                        z.update(parte["extra"])
                    zonas.append(z)
                    bloques.append(_bloque_traducido(tid, parte, rol_p))
            else:
                tid = gcfg.get("texto_id") or f"{bid}_texto"
                est_name = gcfg.get("estilo") or estilo_fondo
                est = dict(ESTILOS_LIMPIEZA[est_name])
                if gcfg.get("texto_poly") or gcfg.get("texto_box"):
                    t_poly = _resolver_poligono(gcfg, w, h, clave_poly="texto_poly", clave_box="texto_box")
                elif f"{bid}_texto" in T_prop:
                    t_poly = T_prop[f"{bid}_texto"]["polygon"]
                elif tid in T_prop:
                    t_poly = T_prop[tid]["polygon"]
                else:
                    raise TypeoError(f"{raw.name}: falta texto_box/texto_poly para {tid}")
                texts.append({
                    "id": tid, "balloon": bid, "role": "dialogo",
                    "rol_fuente": rol_globo, "polygon": t_poly, **est,
                })
                metodo_limp = "negro" if est["limpieza"] == "negro" else ("relleno_generativo" if est["limpieza"] == "generativa" or fondo in {"transparente", "tramado"} else "blanco")
                z = {
                    "id": tid,
                    "texto_original": gcfg["orig"],
                    "rol_revisado": rol_globo,
                    "tipo_contenedor": "globo",
                    "box_contenedor": _poly_bbox(b_base["polygon"], w, h),
                    "poligono_globo": b_base["polygon"],
                    "poligono_panel": _panel_poly(gcfg.get("panel")),
                    "forma_globo": b_base.get("shape"),
                    "metodo_limpieza": metodo_limp,
                    "globo_perfil": bid,
                }
                if "pos" in gcfg and isinstance(gcfg["pos"], (list, tuple)) and len(gcfg["pos"]) == 2:
                    z["centro_composicion"] = [float(gcfg["pos"][0]) * w / 1000, float(gcfg["pos"][1]) * h / 1000]
                if fondo == "negro":
                    z.setdefault("relleno_rgb", [255, 255, 255])
                    z.setdefault("trazo_px", 0)
                if gcfg.get("extra"):
                    z.update(gcfg["extra"])
                zonas.append(z)
                bloques.append(_bloque_traducido(tid, gcfg, rol_globo))

        # 2. Globos nuevos segmentados o trazados
        for gnew in cfg.get("globos_nuevos") or []:
            bid = gnew["id"]
            if gnew.get("clip") and gnew.get("seed"):
                b_poly = _extraer_globo_recortado(raw, gnew["clip"], gnew["seed"])
            else:
                b_poly = _resolver_poligono(gnew, w, h)
            rol_g = gnew.get("rol") or "normal"
            fondo = gnew.get("fondo") or "blanco"
            shape = gnew.get("shape") or "circular"
            b_obj = {"id": bid, "method": "polygon", "polygon": b_poly, "parts": [], "shape": shape, "rol_fuente": rol_g, "fondo": fondo}
            balloons.append(b_obj)
            tid = gnew.get("texto_id") or f"{bid}_texto"
            estilo_default = "negro" if fondo == "negro" else ("generativa" if fondo in {"transparente", "tramado"} else "blanco")
            est = dict(ESTILOS_LIMPIEZA[gnew.get("estilo") or estilo_default])
            t_poly = _resolver_poligono(
                gnew, w, h,
                clave_poly="texto_poly" if gnew.get("texto_poly") else "polygon",
                clave_box="texto_box" if gnew.get("texto_box") else "box",
            ) if (gnew.get("texto_poly") or gnew.get("texto_box") or gnew.get("polygon") or gnew.get("box")) else b_poly
            texts.append({"id": tid, "balloon": bid, "role": "dialogo", "rol_fuente": rol_g, "polygon": t_poly, **est})
            metodo_limp = "negro" if est["limpieza"] == "negro" else ("relleno_generativo" if est["limpieza"] == "generativa" or fondo in {"transparente", "tramado"} else "blanco")
            z = {
                "id": tid,
                "texto_original": gnew["orig"],
                "rol_revisado": rol_g,
                "tipo_contenedor": "globo",
                "box_contenedor": _poly_bbox(b_poly, w, h),
                "poligono_globo": b_poly,
                "poligono_panel": _panel_poly(gnew.get("panel")),
                "forma_globo": shape,
                "metodo_limpieza": metodo_limp,
                "globo_perfil": bid,
            }
            if fondo == "negro":
                z.setdefault("relleno_rgb", [255, 255, 255])
                z.setdefault("trazo_px", 0)
            if gnew.get("extra"):
                z.update(gnew["extra"])
            zonas.append(z)
            bloques.append(_bloque_traducido(tid, gnew, rol_g))

        # 3. Rotulos / texto fuera de globo
        for rot in cfg.get("rotulos") or []:
            rid = rot["id"]
            est_name = rot.get("estilo") or "generativa"
            est = dict(ESTILOS_LIMPIEZA[est_name])
            r_poly = _resolver_poligono(rot, w, h)
            rol_r = rot.get("rol") or "fuera_globo"
            texts.append({"id": rid, "role": "rotulo", "rol_fuente": rol_r, "polygon": r_poly, **est})
            metodo = "negro" if est["limpieza"] == "negro" else ("blanco" if est["limpieza"] == "blanco" else "relleno_generativo")
            z = {
                "id": rid,
                "texto_original": rot["orig"],
                "rol_revisado": rol_r,
                "tipo_contenedor": "rotulo",
                "box_contenedor": _poly_bbox(r_poly, w, h),
                "poligono_globo": None,
                "poligono_panel": _panel_poly(rot.get("panel")),
                "forma_globo": None,
                "metodo_limpieza": metodo,
                "globo_perfil": None,
            }
            if est_name == "halo_oscuro":
                z.setdefault("relleno_rgb", [0, 0, 0])
                z.setdefault("trazo_rgb", [255, 255, 255])
                z.setdefault("trazo_px", 6)
            elif est_name in {"negro", "luz_trama"}:
                z.setdefault("relleno_rgb", [255, 255, 255])
                z.setdefault("trazo_px", 0 if est_name == "negro" else 3)
            if "pos" in rot and isinstance(rot["pos"], (list, tuple)) and len(rot["pos"]) == 2:
                z["centro_composicion"] = [float(rot["pos"][0]) * w / 1000, float(rot["pos"][1]) * h / 1000]
            if rot.get("extra"):
                z.update(rot["extra"])
            zonas.append(z)
            bloques.append(_bloque_traducido(rid, rot, rol_r))

        # 3b. Textos de inventario con traducción que no se limpiaron o no tienen cuadro definido
        zonas_ids = {z["id"] for z in zonas}
        for item in cfg.get("inventario_raw") or []:
            iid = item.get("id")
            if iid and iid not in zonas_ids and item.get("es"):
                pos = item.get("pos") or [500, 500]
                px = float(pos[0]) * w / 1000
                py = float(pos[1]) * h / 1000
                hw, hh = max(60, int(w * 0.10)), max(80, int(h * 0.08))
                x0, y0 = max(0, int(px - hw)), max(0, int(py - hh))
                x1, y1 = min(w - 1, int(px + hw)), min(h - 1, int(py + hh))
                rol_item = item.get("rol") or "dialogo"
                z = {
                    "id": iid,
                    "texto_original": item.get("texto_original", ""),
                    "rol_revisado": rol_item,
                    "tipo_contenedor": "rotulo",
                    "box_contenedor": [x0, y0, x1, y1],
                    "box_composicion": [x0, y0, x1, y1],
                    "centro_composicion": [px, py],
                    "poligono_globo": None,
                    "poligono_panel": _panel_poly(None),
                    "forma_globo": None,
                    "metodo_limpieza": "relleno_generativo",
                    "globo_perfil": None,
                    "trazo_px": 5,
                    "trazo_rgb": [255, 255, 255],
                    "relleno_rgb": [0, 0, 0],
                    "permite_fuera_panel_raw": True,
                }
                zonas.append(z)
                zonas_ids.add(iid)
                bloques.append(_bloque_traducido(iid, item, rol_item))

        # 4. Zonas de solo limpieza (titulo_editorial, credito, autor, aviso_revista, folio)
        for cln in cfg.get("solo_limpieza") or []:
            est = dict(ESTILOS_LIMPIEZA[cln.get("estilo") or "generativa"])
            c_poly = _resolver_poligono(cln, w, h)
            texts.append({"id": cln["id"], "role": cln["role"], "polygon": c_poly, **est})

        if not cfg.get("omitir_marcas_agua") and raw.is_file():
            raw_bgr = cv2.imread(str(raw), cv2.IMREAD_COLOR)
            if raw_bgr is not None:
                raw_rgb = cv2.cvtColor(raw_bgr, cv2.COLOR_BGR2RGB)
                raw_gray_wm = cv2.cvtColor(raw_bgr, cv2.COLOR_BGR2GRAY)
                texts.extend(detectar_marcas_agua_fijas(raw_gray_wm, raw_rgb, existentes={t["id"] for t in texts}))

        # 5. Zonas protegidas (sfx / decoracion)
        for prot in cfg.get("protegidos") or []:
            p_poly = _resolver_poligono(prot, w, h)
            texts.append({"id": prot["id"], "role": prot.get("role") or "sfx", "method": "polygon", "polygon": p_poly})
            protegidas.append({"id": prot["id"], "poligono": p_poly})

        margenes = []
        for m in cfg.get("margenes_blancos") or []:
            if isinstance(m, list) and len(m) == 4 and all(isinstance(v, (int, float)) for v in m):
                margenes.append(_rect_poly(m, w, h))
            else:
                margenes.append([[int(p[0]), int(p[1])] for p in m])

        perfil_doc = {"size": [w, h], "balloons": balloons, "text": texts, "margenes_blancos": margenes}
        geo_pag = {"archivo": raw.name, "width": w, "height": h, "raw_sha256": digest, "zonas": zonas, "zonas_protegidas": protegidas}
        geo_doc = {"version": 1, "estado": "revisada", "paginas": [geo_pag]}
        guion_pag = {"archivo": raw.name, "raw_sha256": digest, "bloques": bloques,
                     "inventario_raw": cfg.get("inventario_raw")}
        guion_doc = {"version": 1, "paginas": [guion_pag]}
        documentos.append((raw.stem, perfil_doc, geo_doc, guion_doc))
        geo_paginas.append(geo_pag)
        guion_paginas.append(guion_pag)
        editables_por_pag[raw.name] = len(zonas)

    errores: list[str] = []
    omitidos: list[str] = []
    total_items = 0
    total_bloques = sum(len(p["bloques"]) for p in guion_paginas)

    geo_lote = {"version": 1, "estado": "revisada", "paginas": geo_paginas}
    guion_lote = {"version": 1, "paginas": guion_paginas}
    try:
        if validar_comp:
            buf = io.StringIO()
            with redirect_stdout(buf):
                _, comp_pages = compose_documents(guion_lote, geo_lote, raw_dir=ctx["raw"],
                                                  require_roles=True, require_inventory=True, serie=ctx["serie"])
            for line in buf.getvalue().splitlines():
                if "[TYPEO][OMITIDO]" in line or "[TYPEO][AVISO]" in line:
                    omitidos.append(line.strip())
            for cp, tp in zip(comp_pages, guion_paginas):
                total_items += len(cp["items"])
                if len(cp["items"]) != len(tp["bloques"]) or len(cp["items"]) != editables_por_pag[cp["archivo"]]:
                    errores.append(
                        f"{cp['archivo']}: items={len(cp['items'])} bloques={len(tp['bloques'])} zonas={editables_por_pag[cp['archivo']]}"
                    )
        else:
            bind_translation(guion_lote, geo_lote, raw_dir=ctx["raw"],
                             require_roles=True, require_inventory=True)
    except Exception as exc:
        errores.append(str(exc))

    if omitidos:
        errores.extend(omitidos)

    if not errores:
        for stem, perfil_doc, geo_doc, guion_doc in documentos:
            publicar_json_atomico(ctx["geometria"] / f"{stem}.json", geo_doc)
            publicar_json_atomico(ctx["guion"] / f"{stem}.json", guion_doc)
            publicar_json_atomico(ctx["perfiles"] / f"{stem}.json", perfil_doc)

    return {
        "capitulo": ctx["capitulo"],
        "paginas_aplicadas": len(documentos) if not errores else 0,
        "bloques": total_bloques,
        "items": total_items if validar_comp else None,
        "omitidos": omitidos,
        "ok": len(errores) == 0,
        "errores": errores,
    }


def _parse_capitulos(valores: list[str]) -> list[str]:
    salida: list[str] = []
    for item in valores:
        for parte in item.split(","):
            limpio = parte.strip()
            if limpio and limpio not in salida:
                salida.append(limpio)
    return salida


def _parse_paginas(cadena: str | None) -> set[str] | None:
    if not cadena:
        return None
    limpios = {parte.strip() for parte in cadena.split(",") if parte.strip()}
    return {Path(x).stem if "." in x else x for x in limpios}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="accion", required=True)

    p_prep = sub.add_parser("preparar", help="Prepara propuestas pendientes, resumen rapido y plan de lotes")
    p_prep.add_argument("capitulos", nargs="+", help="Identificadores en capitulos/<id> o rutas de carpetas")
    p_prep.add_argument("--raw", type=Path, help="Carpeta RAW explícita (solo cuando se indica un único capítulo)")
    p_prep.add_argument("--serie", help="Nombre explícito de la serie para cargar aprendizaje_series")
    p_prep.add_argument("--tamano-lote", type=int, default=6)
    p_prep.add_argument("--prioritarias", type=int, default=2, help="Páginas iniciales para vía rápida de Photoshop")
    p_prep.add_argument("--con-recortes", action="store_true", help="Genera recortes PNG 1:1 para todas las alertas")
    p_prep.add_argument("--sin-recortes", action="store_true", help="Compatibilidad (ya es el valor por defecto)")
    p_prep.add_argument("--trabajadores", type=int, default=4)

    p_app = sub.add_parser("aplicar", help="Aplica un manifiesto JSON compacto y publica perfiles, geometria y guion")
    p_app.add_argument("capitulo", help="Identificador en capitulos/<id> o ruta")
    p_app.add_argument("manifiesto", type=Path, help="Ruta al manifiesto JSON")
    p_app.add_argument("--raw", type=Path)
    p_app.add_argument("--serie")
    p_app.add_argument("--sin-validar", action="store_true")

    p_rec = sub.add_parser("recortes", help="Genera recortes 1:1 con regla en píxeles para alertas o cajas concretas")
    p_rec.add_argument("capitulo")
    p_rec.add_argument("--raw", type=Path)
    p_rec.add_argument("--paginas", help="Lista separada por comas, ej. 01,02,05")
    p_rec.add_argument("--margen", type=int, default=90)
    p_rec.add_argument("--caja", help="Caja manual x0,y0,x1,y1 en píxeles")

    p_pub = sub.add_parser("publicar", help="Publica un JSON mediante escritura temporal y renombrado atómico")
    p_pub.add_argument("destino", type=Path)
    p_pub.add_argument("origen", type=Path)

    p_val = sub.add_parser("validar", help="Valida perfiles, geometría, guion y opcionalmente máscaras de un lote")
    p_val.add_argument("capitulos", nargs="+")
    p_val.add_argument("--raw", type=Path)
    p_val.add_argument("--serie")
    p_val.add_argument("--paginas", help="Subconjunto de páginas, ej. 001,002")
    p_val.add_argument("--verificar-mascaras", action="store_true")
    p_val.add_argument("--solo-lienzos-geometria", action="store_true")

    args = parser.parse_args()
    try:
        if args.accion == "preparar":
            caps = _parse_capitulos(args.capitulos)
            if args.raw and len(caps) > 1:
                raise TypeoError("--raw solo se admite al preparar un único capítulo.")
            planes = []
            max_w = min(max(1, args.trabajadores), len(caps))
            with redirect_stdout(sys.stderr), ThreadPoolExecutor(max_workers=max_w) as pool:
                futuros = {
                    pool.submit(
                        preparar_capitulo,
                        cap,
                        raw_dir=args.raw,
                        serie=args.serie,
                        tamano_lote=args.tamano_lote,
                        prioritarias=args.prioritarias,
                        con_recortes=bool(args.con_recortes and not args.sin_recortes),
                    ): cap
                    for cap in caps
                }
                por_cap = {}
                for fut in as_completed(futuros):
                    por_cap[futuros[fut]] = fut.result()
                for cap in caps:
                    planes.append(por_cap[cap])
            print(json.dumps(planes if len(planes) > 1 else planes[0], ensure_ascii=False, indent=2))
            return 0

        if args.accion == "aplicar":
            res = aplicar_manifiesto(
                args.capitulo,
                args.manifiesto,
                raw_dir=args.raw,
                serie=args.serie,
                validar_comp=not args.sin_validar,
            )
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0 if res["ok"] else 2

        if args.accion == "recortes":
            ctx = resolver_contexto(args.capitulo, raw_dir=args.raw)
            caja = None
            if args.caja:
                partes = [int(x.strip()) for x in args.caja.split(",")]
                if len(partes) != 4:
                    raise TypeoError("--caja requiere 4 enteros: x0,y0,x1,y1")
                caja = (partes[0], partes[1], partes[2], partes[3])
            rutas = generar_recortes_alertas(
                ctx, paginas_filtro=_parse_paginas(args.paginas), margen=args.margen, caja_manual=caja
            )
            print(json.dumps({"capitulo": ctx["capitulo"], "recortes": rutas}, ensure_ascii=False, indent=2))
            return 0

        if args.accion == "publicar":
            datos = read_json(args.origen)
            publicar_json_atomico(args.destino, datos)
            if args.origen.resolve() != args.destino.resolve() and args.origen.exists():
                args.origen.unlink(missing_ok=True)
            print(f"Publicado atómicamente: {args.destino}")
            return 0

        if args.accion == "validar":
            caps = _parse_capitulos(args.capitulos)
            if args.raw and len(caps) > 1:
                raise TypeoError("--raw solo se admite al validar un único capítulo.")
            resultados = []
            todo_ok = True
            filtro = _parse_paginas(args.paginas)
            for cap in caps:
                res = validar_paginas(
                    cap,
                    raw_dir=args.raw,
                    serie=args.serie,
                    paginas_filtro=filtro,
                    verificar_mascaras=args.verificar_mascaras,
                    solo_lienzos_geometria=args.solo_lienzos_geometria,
                )
                resultados.append(res)
                if not res["ok"]:
                    todo_ok = False
            print(json.dumps(resultados if len(resultados) > 1 else resultados[0], ensure_ascii=False, indent=2))
            return 0 if todo_ok else 2
    except Exception as exc:
        print(f"[paralelo:{args.accion}] {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
