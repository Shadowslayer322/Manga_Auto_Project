"""Genera perfiles mediante detectores locales de globos, líneas y bloques."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
from time import perf_counter

import cv2
import numpy as np
from PIL import Image

from deteccion_lineas import detectar_lineas
from lienzos import fill_silhouette, flat_black_dialogue, polygon_mask, radial_balloon_interior, render, segment_text
from revision_bloques import revisar_bloques


IMAGE_TYPES = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}
LOCAL_MODEL = Path(r"C:\Manga_Auto_Project\models\manga109_seg_bubble.pt")
EXTRA_SEG_MODEL = Path(r"C:\Manga_Auto_Project\models\yolov8m_seg_speech_bubble.pt")
EXTRA_BOX_MODEL = Path(r"C:\Manga_Auto_Project\models\bubbles_detect.pt")


def contours(mask, minimum=24, epsilon=0.75):
    edges, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    edges = sorted(edges, key=cv2.contourArea, reverse=True)
    polygons = []
    for edge in edges:
        if cv2.contourArea(edge) >= minimum:
            points = cv2.approxPolyDP(edge, epsilon, True).reshape(-1, 2)
            if len(points) >= 3:
                polygons.append(points.tolist())
    return polygons


def refine_white(gray, prediction):
    """Recupera el borde real cuando el fondo blanco está bien delimitado."""
    x, y, w, h = cv2.boundingRect(prediction)
    if w == 0 or h == 0:
        return prediction, 0.0
    pad = max(12, round(min(w, h) * .09))
    top, left = max(0, y - pad), max(0, x - pad)
    bottom, right = min(gray.shape[0], y + h + pad), min(gray.shape[1], x + w + pad)
    roi = np.s_[top:bottom, left:right]
    guessed = prediction[roi] > 0
    local = gray[roi]
    light_ratio = np.count_nonzero((local > 224) & guessed) / max(1, np.count_nonzero(guessed))
    if light_ratio < .48:
        return prediction, light_ratio

    bright = (local > 224).astype(np.uint8)
    _, labels = cv2.connectedComponents(bright, connectivity=4)
    hits = np.bincount(labels[guessed])
    if len(hits) < 2:
        return prediction, light_ratio
    hits[0] = 0
    candidate = fill_silhouette(np.uint8(labels == hits.argmax()) * 255)
    cover = candidate > 0
    # Rechazar fugas que tocan todo el borde de la ventana ampliada.
    touches = (int(cover[0, :].any()) + int(cover[-1, :].any()) +
               int(cover[:, 0].any()) + int(cover[:, -1].any()))
    overlap = np.count_nonzero(cover & guessed) / max(1, np.count_nonzero(cover | guessed))
    if overlap < .62 or (touches >= 3 and np.count_nonzero(cover) > 1.45 * np.count_nonzero(guessed)):
        return prediction, light_ratio

    # Conserva bolitas de pensamiento u otras partes separadas de la predicción.
    _, components, stats, _ = cv2.connectedComponentsWithStats(guessed.astype(np.uint8), 8)
    if len(stats) > 2:
        main = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        candidate[(components != 0) & (components != main)] = 255
    refined = np.zeros_like(prediction)
    refined[roi] = candidate
    return refined, float(np.mean(gray[refined > 0] > 224))


def refine_box_candidate(gray, rgb, box):
    """Segmenta un globo omitido por los segmentadores a partir de su caja."""
    h_img, w_img = gray.shape
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    x0, x1 = np.clip([x0, x1], 0, w_img)
    y0, y1 = np.clip([y0, y1], 0, h_img)
    bw, bh = x1 - x0, y1 - y0
    if bw < 18 or bh < 18:
        return None
    local = gray[y0:y1, x0:x1]
    local_rgb = rgb[y0:y1, x0:x1]

    # Caso 1: globo blanco cerrado dentro de la caja.
    cx0, cy0 = int(bw * .18), int(bh * .18)
    cx1, cy1 = max(cx0 + 1, int(bw * .82)), max(cy0 + 1, int(bh * .82))
    bright = (local > 226).astype(np.uint8)
    _, labels, stats, _ = cv2.connectedComponentsWithStats(bright, 4)
    core_hits = np.bincount(labels[cy0:cy1, cx0:cx1].ravel())
    if len(core_hits) > 1:
        core_hits[0] = 0
        best = int(core_hits.argmax())
        if core_hits[best] >= max(24, int((cx1 - cx0) * (cy1 - cy0) * .28)):
            comp = np.uint8(labels == best) * 255
            filled = fill_silhouette(comp)
            border_leak = (np.count_nonzero(filled[0, :]) + np.count_nonzero(filled[-1, :]) +
                           np.count_nonzero(filled[:, 0]) + np.count_nonzero(filled[:, -1]))
            perim = 2 * (bw + bh)
            area = np.count_nonzero(filled)
            if area >= .28 * bw * bh and border_leak < .32 * perim:
                mask = np.zeros_like(gray, dtype=np.uint8)
                mask[y0:y1, x0:x1] = filled
                return mask, float(np.mean(local[filled > 0] > 224)), "blanco"

    # Caso 2: globo negro o mancha negra plana con diálogo blanco interior.
    near_black = (local_rgb.max(axis=2) <= 22).astype(np.uint8)
    white_strokes = (local > 180)
    if np.count_nonzero(white_strokes[cy0:cy1, cx0:cx1]) >= 18:
        bridged = cv2.dilate(np.uint8(white_strokes), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
        solid_dark = near_black | (bridged & cv2.dilate(near_black, np.ones((7, 7), np.uint8)))
        _, dlabels = cv2.connectedComponents(solid_dark, 8)
        dhits = np.bincount(dlabels[cy0:cy1, cx0:cx1].ravel())
        if len(dhits) > 1:
            dhits[0] = 0
            dbest = int(dhits.argmax())
            dark_comp = fill_silhouette(np.uint8(dlabels == dbest) * 255)
            darea = np.count_nonzero(dark_comp)
            if darea >= .22 * bw * bh:
                # Comprobar que alrededor de las letras blancas el fondo sea negro uniforme.
                inside = dark_comp > 0
                non_stroke = inside & ~(bridged > 0)
                if non_stroke.sum() >= 40 and np.mean(local_rgb.max(axis=2)[non_stroke] <= 22) >= .84:
                    mask = np.zeros_like(gray, dtype=np.uint8)
                    mask[y0:y1, x0:x1] = dark_comp
                    return mask, 0.0, "negro"
    return None


def classify_balloon_shape(gray, mask, polygons, fondo):
    """Clasifica forma del globo y rol tipográfico inicial según su silueta."""
    if len(polygons) >= 2:
        main_area = cv2.contourArea(np.asarray(polygons[0], np.int32))
        small_circles = 0
        for extra in polygons[1:]:
            pts = np.asarray(extra, np.int32)
            area = cv2.contourArea(pts)
            perim = cv2.arcLength(pts, True)
            circ = 4 * np.pi * area / max(1.0, perim * perim)
            if 0 < area < .09 * main_area and circ > .48:
                small_circles += 1
        if small_circles >= 1:
            return "pensamiento", "pensamiento"

    pts = np.asarray(polygons[0], np.int32)
    area = max(1.0, cv2.contourArea(pts))
    perim = max(1.0, cv2.arcLength(pts, True))
    _, _, w, h = cv2.boundingRect(pts)
    rect_fill = area / max(1.0, float(w * h))
    hull = cv2.convexHull(pts)
    hull_area = max(1.0, cv2.contourArea(hull))
    hull_perim = max(1.0, cv2.arcLength(hull, True))
    solidity = area / hull_area
    perim_ratio = perim / hull_perim
    approx = cv2.approxPolyDP(pts, .022 * perim, True)

    if rect_fill >= .85 and 4 <= len(approx) <= 6 and solidity >= .93:
        return "cuadrado", "narrador"
    if perim_ratio >= 1.18 or (solidity < .84 and len(approx) >= 9):
        return "explosivo", "grito"
    if fondo == "blanco" and solidity >= .90:
        x, y, bw, bh = cv2.boundingRect(mask)
        pad = 14
        y0, x0 = max(0, y - pad), max(0, x - pad)
        y1, x1 = min(gray.shape[0], y + bh + pad), min(gray.shape[1], x + bw + pad)
        sub_m = mask[y0:y1, x0:x1] > 0
        outer = (cv2.dilate(np.uint8(sub_m), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23))) > 0) & (
            ~(cv2.dilate(np.uint8(sub_m), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0)
        )
        if outer.sum() >= 120:
            ring = gray[y0:y1, x0:x1][outer]
            if np.mean(ring < 90) > .56 and np.std(ring) > 52:
                return "flash_uni", "miedo"
    if .86 <= solidity < .94 and 1.06 <= perim_ratio < 1.18 and len(approx) >= 8:
        return "nube", "normal"
    return "circular", "normal"


def text_region(gray, mask, key, light_ratio, full_ink=None, rgb=None, forced_fondo=None):
    x, y, w, h = cv2.boundingRect(mask)
    if w < 8 or h < 8:
        return None
    radius = max(2, min(6, round(min(w, h) * .02)))
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (radius * 2 + 1, radius * 2 + 1))
    inner = cv2.erode(mask, kernel, borderType=cv2.BORDER_CONSTANT, borderValue=0)
    if full_ink is not None:
        safe_wall = cv2.erode(mask, np.ones((5, 5), np.uint8), borderType=cv2.BORDER_CONSTANT, borderValue=0)
        near_ink = cv2.dilate(np.uint8(full_ink & (safe_wall > 0)),
                              cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) * 255
        inner = np.maximum(inner, near_ink & safe_wall)
    if not inner.any():
        return None

    is_black = forced_fondo == "negro"
    is_translucent = forced_fondo == "transparente"
    light = (not is_black) and light_ratio >= .58
    inner_bool = inner > 0
    max_area = max(90, round(np.count_nonzero(inner_bool) * .16))
    raw_ink = (gray < 100) if is_translucent else ((gray < 162) if light else (gray > 185))
    strokes = raw_ink & inner_bool
    _, labels, stats, _ = cv2.connectedComponentsWithStats(np.uint8(strokes), 8)
    if len(stats) <= 1:
        return None

    areas = stats[1:, cv2.CC_STAT_AREA]
    valid = (areas >= 2) & (areas <= max_area)
    if not np.any(valid):
        return None

    # Evitar activar globos vacíos o dibujos interiores (ej. caras chibi) sin respaldo neural de texto.
    keep_ids = np.nonzero(valid)[0] + 1
    clean_strokes = np.isin(labels, keep_ids)
    neural_hits = int(np.count_nonzero(full_ink & inner_bool)) if full_ink is not None else 0
    big_strokes = int(np.sum(areas[(areas >= 6) & (areas <= max_area)]))
    n_valid = int(np.sum(valid))
    if full_ink is not None:
        # Permitir signos breves (！, ！？, …) aunque el mapa de líneas sea débil, pero descartar dibujos complejos.
        is_brief_sign = (1 <= n_valid <= 4 and big_strokes < .045 * np.count_nonzero(inner_bool)
                         and areas[valid].max() < .025 * np.count_nonzero(inner_bool))
        if neural_hits < 8 and not is_brief_sign:
            return None
    elif big_strokes < 14:
        return None

    # Ajustar el polígono al grupo de texto real (incluidos furigana y puntos suspensivos) dentro de inner.
    if is_black and full_ink is not None and neural_hits >= 12:
        # En manchas negras, ceñirse a la tinta textual detectada evita seleccionar salpicaduras blancas del arte.
        seed_ink = cv2.dilate(np.uint8(full_ink & inner_bool),
                              cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0
        union_ink = (clean_strokes & seed_ink) | (full_ink & inner_bool)
        pad = max(4, min(9, round(min(w, h) * .025)))
        bridge = max(10, min(34, round(min(w, h) * .11)))
    elif is_translucent:
        union_ink = clean_strokes | ((full_ink & inner_bool) if full_ink is not None else False)
        pad = max(3, min(8, round(min(w, h) * .025)))
        bridge = max(6, min(18, round(min(w, h) * .06)))
    else:
        union_ink = clean_strokes | ((full_ink & inner_bool) if full_ink is not None else False)
        pad = max(8, min(26, round(min(w, h) * .075)))
        bridge = max(10, min(34, round(min(w, h) * .11)))
    tight = cv2.dilate(np.uint8(union_ink), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (pad * 2 + 1, pad * 2 + 1)))
    tight = (tight * 255) & inner
    # Unir columnas cercanas en un solo polígono limpio por parte.
    closed = cv2.morphologyEx(tight, cv2.MORPH_CLOSE,
                              cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (bridge * 2 + 1, bridge * 2 + 1)))
    closed &= inner
    poly_list = contours(closed, minimum=16, epsilon=1.0) or contours(inner, minimum=16, epsilon=1.0)
    if not poly_list:
        return None

    if len(poly_list) == 1:
        chosen_poly = poly_list[0]
    else:
        # Si hay varios lóbulos con texto dentro de la misma pieza, envolverlos con envolvente suave en lugar de una caja rectangular.
        pts = np.array([[pt[0], pt[1]] for poly in poly_list for pt in poly], dtype=np.int32)
        hull = cv2.convexHull(pts)
        hull_mask = np.zeros_like(inner)
        cv2.fillPoly(hull_mask, [hull], 255)
        merged = contours(hull_mask & inner, minimum=16, epsilon=1.0)
        chosen_poly = merged[0] if merged else poly_list[0]

    if is_black or (rgb is not None and not light and flat_black_dialogue(gray, rgb, {"polygon": chosen_poly})):
        return dict(
            id=key + "_texto", balloon=key, polygon=chosen_poly, role="dialogo",
            limpieza="negro", method="ink_and_halo",
            ink_tones=[{"gray": [175, 255]}], halo_tones=[{"gray": [32, 174]}],
            halo_radius=3, transition=1, fill_holes=True, min_area=2, max_area=max_area,
        )
    if is_translucent:
        return dict(
            id=key + "_texto", balloon=key, polygon=chosen_poly, role="dialogo",
            limpieza="generativa", method="ink_and_halo",
            ink_tones=[{"gray": [0, 95]}], halo_tones=[{"gray": [96, 145]}],
            halo_radius=1, transition=1, min_area=3, max_area=max_area,
        )
    if light:
        return dict(
            id=key + "_texto", balloon=key, polygon=chosen_poly, role="dialogo",
            method="ink_and_halo",
            ink_tones=[{"gray": [0, 162]}], halo_tones=[{"gray": [163, 212]}],
            halo_radius=2, transition=1, min_area=2, max_area=max_area,
        )
    item = dict(
        id=key + "_texto", balloon=key, polygon=chosen_poly, role="dialogo",
        method="outlined", threshold=230, min_area=3, max_area=max_area,
        outline_edge=1, edge_threshold=168, limpieza="generativa",
    )
    return item


def detectar_margenes_editoriales(gray, rgb):
    """Detecta márgenes blancos escalonados por tramo y marcas en márgenes negros."""
    h, w = gray.shape
    margenes_blancos = []
    zonas_margen = []

    # 1. Detectar marco exterior de viñetas mediante líneas largas o transición de dibujo.
    non_white = gray < 242
    # Filtrar motas minúsculas, conservando cualquier trazo o SFX que conecte con el área de viñetas.
    _, lbl, st, _ = cv2.connectedComponentsWithStats(np.uint8(non_white), 8)
    clean_nw = np.zeros_like(non_white)
    for idx in range(1, len(st)):
        x0, y0, cw, ch, area = st[idx]
        reaches_panel_zone = (y0 + ch > int(h * .06) and y0 < int(h * .94)
                              and x0 + cw > int(w * .07) and x0 < int(w * .93))
        if (reaches_panel_zone and area >= 220) or area >= max(1800, int(w * h * .0035)) or cw >= int(w * .22) or ch >= int(h * .22):
            clean_nw[lbl == idx] = True

    def stepped_band(axis_len, cross_len, depth_fn, build_rect, has_border_fn, max_depth_frac=.13):
        max_d = int(cross_len * max_depth_frac)
        n_strips = 8
        edges = [int(v) for v in np.linspace(0, axis_len, n_strips + 1, dtype=int)]
        raw_depths = [int(depth_fn(s0, s1, max_d)) for s0, s1 in zip(edges[:-1], edges[1:])]
        min_full_d = max(0, min(raw_depths) - 3)
        depths = []
        for (s0, s1), raw_d in zip(zip(edges[:-1], edges[1:]), raw_depths):
            d = int(max(0, raw_d - 3))
            # Si este tramo entra más profundo que el margen continuo global, exigir línea de marco de viñeta
            # para no invadir cielo blanco o viñetas abiertas a sangre.
            if d > min_full_d + 4 and not has_border_fn(s0, s1, raw_d):
                d = min_full_d
            depths.append((int(s0), int(s1), int(d)))
        # Fusionar tramos contiguos con igual profundidad (+/- 3 px -> usar el mínimo conservador).
        merged = []
        for s0, s1, d in depths:
            if d < 5:
                continue
            if merged and merged[-1][1] == s0 and abs(merged[-1][2] - d) <= 4:
                merged[-1] = (merged[-1][0], s1, min(merged[-1][2], d))
            else:
                merged.append((s0, s1, d))
        polys = []
        for s0, s1, d in merged:
            rect, sub_gray = build_rect(s0, s1, d)
            # Confirmar que la banda sea margen blanco real (incluso si tiene folio o aviso pequeño).
            if sub_gray.size >= 100 and np.mean(sub_gray >= 238) >= .78:
                polys.append(rect)
        return polys

    def top_depth(x0, x1, max_d):
        band = clean_nw[:max_d, x0:x1]
        rows = np.nonzero(np.mean(band, axis=1) > .015)[0]
        return int(rows[0]) if len(rows) else max_d

    def bot_depth(x0, x1, max_d):
        band = clean_nw[h - max_d:, x0:x1]
        rows = np.nonzero(np.mean(band, axis=1) > .015)[0]
        return int(max_d - 1 - rows[-1]) if len(rows) else max_d

    def left_depth(y0, y1, max_d):
        band = clean_nw[y0:y1, :max_d]
        cols = np.nonzero(np.mean(band, axis=0) > .015)[0]
        return int(cols[0]) if len(cols) else max_d

    def right_depth(y0, y1, max_d):
        band = clean_nw[y0:y1, w - max_d:]
        cols = np.nonzero(np.mean(band, axis=0) > .015)[0]
        return int(max_d - 1 - cols[-1]) if len(cols) else max_d

    margenes_blancos.extend(stepped_band(
        w, h, top_depth,
        lambda x0, x1, d: ([[x0, 0], [x1 - 1, 0], [x1 - 1, d - 1], [x0, d - 1]], gray[:d, x0:x1]),
        lambda x0, x1, rd: rd < h - 6 and np.mean(gray[rd:min(h, rd + 6), x0:x1].min(axis=0) < 125) >= .72,
    ))
    margenes_blancos.extend(stepped_band(
        w, h, bot_depth,
        lambda x0, x1, d: ([[x0, h - d], [x1 - 1, h - d], [x1 - 1, h - 1], [x0, h - 1]], gray[h - d:, x0:x1]),
        lambda x0, x1, rd: rd < h - 6 and np.mean(gray[max(0, h - rd - 6):h - rd, x0:x1].min(axis=0) < 125) >= .72,
    ))
    margenes_blancos.extend(stepped_band(
        h, w, left_depth,
        lambda y0, y1, d: ([[0, y0], [d - 1, y0], [d - 1, y1 - 1], [0, y1 - 1]], gray[y0:y1, :d]),
        lambda y0, y1, rd: rd < w - 6 and np.mean(gray[y0:y1, rd:min(w, rd + 6)].min(axis=1) < 125) >= .72,
    ))
    margenes_blancos.extend(stepped_band(
        h, w, right_depth,
        lambda y0, y1, d: ([[w - d, y0], [w - 1, y0], [w - 1, y1 - 1], [w - d, y1 - 1]], gray[y0:y1, w - d:]),
        lambda y0, y1, rd: rd < w - 6 and np.mean(gray[y0:y1, max(0, w - rd - 6):w - rd].min(axis=1) < 125) >= .72,
    ))

    # 2. Marcas de agua o folios en márgenes negros planos (ej. páginas flashback).
    rgb_max = rgb.max(axis=2)
    for tag, y0, y1 in (("sup", 0, int(h * .065)), ("inf", int(h * .935), h)):
        band_max = rgb_max[y0:y1, :]
        if band_max.size and np.mean(band_max <= 18) >= .88:
            # Buscar componentes no negros aislados dentro de la franja negra.
            marks = (band_max > 24).astype(np.uint8)
            marks = cv2.dilate(marks, cv2.getStructuringElement(cv2.MORPH_RECT, (9, 5)))
            _, _, mst, _ = cv2.connectedComponentsWithStats(marks, 8)
            for mx, my, mw, mh, marea in mst[1:]:
                if marea >= 40 and mh <= (y1 - y0) - 2 and mw <= int(w * .45):
                    # Verificar que no toque la viñeta interior.
                    if (tag == "sup" and my + mh >= (y1 - y0) - 2) or (tag == "inf" and my <= 2):
                        continue
                    px0, py0 = int(max(0, mx - 2)), int(max(0, y0 + my - 2))
                    px1, py1 = int(min(w - 1, mx + mw + 2)), int(min(h - 1, y0 + my + mh + 2))
                    zonas_margen.append(dict(
                        id=f"aviso_margen_{tag}_{len(zonas_margen) + 1:02}",
                        role="aviso_revista",
                        method="polygon",
                        polygon=[[px0, py0], [px1, py0], [px1, py1], [px0, py1]],
                        limpieza="negro",
                    ))

    # 3. Folios pequeños aislados en calles blancas horizontales o inclinadas junto al margen lateral.
    already_white = np.zeros((h, w), dtype=bool)
    for poly in margenes_blancos:
        already_white |= polygon_mask((h, w), poly) > 0
    dark_dots = (gray < 165) & ~already_white
    dark_dots = cv2.dilate(np.uint8(dark_dots), cv2.getStructuringElement(cv2.MORPH_RECT, (7, 3)))
    _, _, fst, _ = cv2.connectedComponentsWithStats(dark_dots, 8)
    for fx, fy, fw, fh, farea in fst[1:]:
        if not (8 <= fh <= int(h * .028) and 5 <= fw <= int(w * .055) and farea >= 24):
            continue
        if not (fx < int(w * .12) or fx + fw > int(w * .88)):
            continue
        if fy < int(h * .04) or fy + fh > int(h * .96):
            continue
        gx0 = max(0, fx - int(w * .08)) if fx > w // 2 else fx + fw
        gx1 = fx if fx > w // 2 else min(w, fx + fw + int(w * .08))
        gutter_local = gray[max(0, fy - 2):min(h, fy + fh + 2), gx0:gx1]
        if gutter_local.size < 40 or np.mean(gutter_local >= 240) < .82:
            continue
        # Exigir entorno blanco limpio alrededor del posible folio.
        rx0, ry0 = max(0, fx - 8), max(0, fy - 5)
        rx1, ry1 = min(w, fx + fw + 8), min(h, fy + fh + 5)
        patch = gray[ry0:ry1, rx0:rx1].copy()
        inner_box = np.zeros_like(patch, dtype=bool)
        inner_box[fy - ry0:fy - ry0 + fh, fx - rx0:fx - rx0 + fw] = True
        ring = patch[~inner_box]
        if ring.size >= 30 and np.mean(ring >= 242) >= .94:
            px0, py0 = int(max(0, fx - 2)), int(max(0, fy - 2))
            px1, py1 = int(min(w - 1, fx + fw + 2)), int(min(h - 1, fy + fh + 2))
            zonas_margen.append(dict(
                id=f"folio_{len(zonas_margen) + 1:02}",
                role="folio",
                method="polygon",
                polygon=[[px0, py0], [px1, py0], [px1, py1], [px0, py1]],
                limpieza="blanco",
            ))
    return margenes_blancos, zonas_margen


def exterior_alerts(gray, covered):
    """Señala agrupaciones de letras grandes fuera de globos detectados."""
    height, width = gray.shape
    scale = width / 1448
    _, _, stats, _ = cv2.connectedComponentsWithStats(np.uint8((gray < 64) & ~covered), 8)
    boxes = []
    for x, y, w, h, area in stats[1:]:
        density = area / (w * h)
        if (1800 * scale**2 < area < 24000 * scale**2 and
                24 * scale < w < 220 * scale and 45 * scale < h < 240 * scale
                and .24 < density < .82):
            boxes.append((int(x), int(y), int(w), int(h)))
    if len(boxes) < 4:
        return []
    field = np.zeros(gray.shape, dtype=np.uint8)
    pad = round(42 * scale)
    for x, y, w, h in boxes:
        cv2.rectangle(field, (max(0, x - pad), max(0, y - pad)),
                      (min(width - 1, x + w + pad), min(height - 1, y + h + pad)), 1, cv2.FILLED)
    _, labels = cv2.connectedComponents(field, connectivity=8)
    groups = {}
    for x, y, w, h in boxes:
        groups.setdefault(int(labels[y + h // 2, x + w // 2]), []).append((x, y, w, h))
    return [
        dict(caja=[min(b[0] for b in group), min(b[1] for b in group),
                   max(b[0] + b[2] for b in group), max(b[1] + b[3] for b in group)],
             motivo="letras grandes fuera de los globos detectados; revisar si hay un globo abierto")
        for group in groups.values() if len(group) >= 4
    ]


def _extract_yolo_proposals(gray, rgb, primary_frame, extra_seg_frame=None, extra_box_frame=None):
    height, width = gray.shape
    raw_masks = []
    notes = []

    def append_seg(frame, min_conf):
        if frame is None or frame.masks is None:
            return
        for index, box in enumerate(frame.boxes):
            score = float(box.conf.item())
            if score < min_conf:
                continue
            x, y, right, bottom = box.xyxy[0].tolist()
            if min(right - x, bottom - y) < 6:
                notes.append(dict(caja=[round(v) for v in (x, y, right, bottom)], motivo="detección pequeña descartada"))
                continue
            prediction = np.uint8(frame.masks.data[index].cpu().numpy() > .5) * 255
            if prediction.shape != gray.shape:
                prediction = cv2.resize(prediction, (width, height), interpolation=cv2.INTER_NEAREST)
            raw_masks.append((score, x, y, prediction))

    append_seg(primary_frame, 0.0)
    append_seg(extra_seg_frame, 0.45)

    kept = []
    accepted_union = np.zeros(gray.shape, dtype=bool)
    for score, x, y, pred in sorted(raw_masks, key=lambda item: item[0], reverse=True):
        mask, light_ratio = refine_white(gray, pred)
        area = np.count_nonzero(mask)
        if area < 36:
            continue
        overlap = np.count_nonzero((mask > 0) & accepted_union) / area
        if overlap >= .58:
            continue
        polygons = contours(mask)
        if polygons:
            accepted_union |= mask > 0
            vals = gray[mask > 0]
            mid_tone_ratio = float(np.mean((vals >= 80) & (vals <= 224))) if vals.size else 0.0
            if light_ratio < .58:
                fondo = "negro" if np.mean(rgb[mask > 0].max(axis=1) <= 22) >= .75 else "tramado"
            elif mid_tone_ratio > 0.12:
                fondo = "transparente"
            else:
                fondo = "blanco"
            kept.append((y, x, score, light_ratio, mask, polygons, fondo))

    if extra_box_frame is not None and extra_box_frame.boxes is not None:
        for box in extra_box_frame.boxes:
            score = float(box.conf.item())
            if score < .45:
                continue
            x0, y0, x1, y1 = box.xyxy[0].tolist()
            bx0, by0, bx1, by1 = int(max(0, x0)), int(max(0, y0)), int(min(width, x1)), int(min(height, y1))
            barea = max(1, (bx1 - bx0) * (by1 - by0))
            if np.count_nonzero(accepted_union[by0:by1, bx0:bx1]) / barea >= .32:
                continue
            recovered = refine_box_candidate(gray, rgb, (x0, y0, x1, y1))
            if recovered is None:
                continue
            mask, light_ratio, fondo = recovered
            if np.count_nonzero((mask > 0) & accepted_union) / max(1, np.count_nonzero(mask)) >= .50:
                continue
            polygons = contours(mask)
            if polygons:
                accepted_union |= mask > 0
                kept.append((y0, x0, score, light_ratio, mask, polygons, fondo))

    return kept, notes


def _extract_opencv_proposals(gray, rgb):
    """Detector rápido en OpenCV (globos planos y translúcidos) cuando no hay modelo .pt local."""
    height, width = gray.shape
    img_area = height * width
    kept = []
    notes = []
    accepted_union = np.zeros(gray.shape, dtype=bool)
    k_ring = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))

    for thr in (215, 145):
        binary = (gray >= thr).astype(np.uint8)
        num, labels, stats, _ = cv2.connectedComponentsWithStats(binary, connectivity=4)
        for idx in range(1, num):
            x, y, bw, bh, area = [int(v) for v in stats[idx]]
            if bw < 32 or bh < 32 or area < max(900, int(img_area * 0.002)) or area > int(img_area * 0.22):
                continue
            y0, x0 = max(0, y - 4), max(0, x - 4)
            y1, x1 = min(height, y + bh + 4), min(width, x + bw + 4)
            roi_lbl = labels[y0:y1, x0:x1]
            comp = np.uint8(roi_lbl == idx) * 255
            filled = fill_silhouette(comp)
            filled_bool = filled > 0
            filled_area = int(np.count_nonzero(filled_bool))
            if filled_area > int(img_area * 0.24):
                continue

            # Descartar fondos abiertos que tocan >= 3 bordes de la página.
            touches = (int(y == 0) + int(y + bh >= height - 1) +
                       int(x == 0) + int(x + bw >= width - 1))
            if touches >= 3:
                continue

            # Confirmar borde dibujado oscuro rodeando el globo.
            ring = (cv2.dilate(filled, k_ring) > 0) & (~filled_bool)
            if not ring.any() or float(np.mean(gray[y0:y1, x0:x1][ring] < 185)) < 0.50:
                continue

            # Verificar solidez y suavidad del contorno para descartar huecos irregulares del dibujo.
            cnts, _ = cv2.findContours(filled, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if not cnts:
                continue
            hull = cv2.convexHull(cnts[0])
            c_area = cv2.contourArea(cnts[0])
            sol = c_area / max(1.0, cv2.contourArea(hull))
            perim_ratio = cv2.arcLength(cnts[0], True) / max(1.0, cv2.arcLength(hull, True))
            if sol < (0.90 if thr < 200 else 0.85) or (thr < 200 and perim_ratio >= 1.18):
                continue

            # Verificar tinta textual en el interior erosionado (evita caras, ropa o espacios vacíos).
            erode_r = max(4, min(10, round(min(bw, bh) * 0.04)))
            k_er = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (erode_r * 2 + 1, erode_r * 2 + 1))
            inner = cv2.erode(filled, k_er, borderType=cv2.BORDER_CONSTANT, borderValue=0) > 0
            inner_area = int(np.count_nonzero(inner))
            if inner_area < 200:
                continue
            roi_gray = gray[y0:y1, x0:x1]
            if float(np.mean(roi_gray[inner] < 160)) > 0.45:
                continue

            dark_ink = (roi_gray < 100) & inner
            d_num, _, d_stats, _ = cv2.connectedComponentsWithStats(dark_ink.astype(np.uint8), connectivity=8)
            char_ink_area = 0
            char_count = 0
            big6 = 0
            max_blob = max(40, int(inner_area * 0.08))
            max_span = max(14, int(min(bw, bh) * 0.55))
            too_big = False
            for di in range(1, d_num):
                dw, dh, darea = int(d_stats[di, 2]), int(d_stats[di, 3]), int(d_stats[di, 4])
                if darea > max_blob or max(dw, dh) > max_span:
                    too_big = True
                    break
                # Ignorar trazos horizontales finos de ojos/cejas/boca en rostros.
                if dw >= 12 and dw / max(1, dh) >= 2.8:
                    continue
                if darea >= 4:
                    char_count += 1
                    char_ink_area += darea
                    if darea >= 6:
                        big6 += darea
            if too_big or char_count < 6:
                continue
            ink_frac = char_ink_area / inner_area
            if not (0.018 <= ink_frac <= 0.38) or big6 < 180:
                continue

            if np.count_nonzero(filled_bool & accepted_union[y0:y1, x0:x1]) / max(1, filled_area) >= 0.45:
                continue

            full_mask = np.zeros(gray.shape, dtype=np.uint8)
            full_mask[y0:y1, x0:x1] = filled
            polygons = contours(full_mask, minimum=100, epsilon=1.0)
            if not polygons:
                continue

            accepted_union[y0:y1, x0:x1] |= filled_bool
            vals = roi_gray[filled_bool]
            light_ratio = float(np.mean(vals > 224)) if vals.size else 0.0
            mid_tone_ratio = float(np.mean((vals >= 80) & (vals <= 235))) if vals.size else 0.0
            fondo = "transparente" if (mid_tone_ratio > 0.08 or light_ratio < 0.82) else "blanco"
            kept.append((y, x, 0.85, light_ratio, full_mask, polygons, fondo))

    return kept, notes


def build_profile_from_frames(path, primary_frame, extra_seg_frame=None, extra_box_frame=None, dest=None):
    with Image.open(path) as source:
        page = source.convert("RGB")
    gray = np.asarray(page.convert("L"))
    rgb = np.asarray(page)
    height, width = gray.shape

    lines, ink_map = detectar_lineas(page)
    full_ink = None
    if ink_map is not None:
        full_ink = cv2.resize(ink_map, (width, height), interpolation=cv2.INTER_NEAREST) > 0
        if dest is not None:
            dest.mkdir(parents=True, exist_ok=True)
            Image.fromarray(ink_map).resize(page.size, Image.Resampling.NEAREST).save(
                dest / "deteccion_tinta.png", compress_level=1
            )

    if primary_frame is None and extra_seg_frame is None and extra_box_frame is None:
        proposals, notes = _extract_opencv_proposals(gray, rgb)
    else:
        proposals, notes = _extract_yolo_proposals(gray, rgb, primary_frame, extra_seg_frame, extra_box_frame)
    margenes_blancos, zonas_margen = detectar_margenes_editoriales(gray, rgb)

    margin_mask = np.zeros(gray.shape, dtype=bool)
    for poly in margenes_blancos:
        margin_mask |= polygon_mask(gray.shape, poly) > 0
    for zm in zonas_margen:
        margin_mask |= polygon_mask(gray.shape, zm["polygon"]) > 0

    bubbles, texts = [], []
    covered = margin_mask.copy()
    balloon_num = 0
    for _, _, score, ratio, mask, polygons, fondo in sorted(proposals, key=lambda p: (p[0], p[1])):
        # Omitir candidatos absorbidos casi por completo por el margen editorial.
        if np.count_nonzero((mask > 0) & margin_mask) > .85 * max(1, np.count_nonzero(mask)):
            continue
        original_shape = None
        if fondo == "blanco":
            main = polygon_mask(gray.shape, polygons[0])
            est_shape, _ = classify_balloon_shape(gray, mask, polygons, fondo)
            interior = radial_balloon_interior(gray, main, shape=est_shape)
            if interior is not main:
                core = contours(interior)
                if core:
                    original_shape = ("flash_uni", "grito")
                    polygons = [core[0], *polygons[1:]]
                    mask = interior
                    for part in polygons[1:]:
                        mask |= polygon_mask(gray.shape, part)
        found = []
        temp_key = f"globo_{balloon_num + 1:02}"
        for part, polygon in enumerate(polygons, 1):
            piece = np.zeros_like(mask)
            cv2.fillPoly(piece, [np.asarray(polygon, np.int32)], 255)
            local = gray[piece > 0]
            part_ratio = float(np.mean(local > 224)) if local.size else ratio
            item = text_region(gray, piece, temp_key, part_ratio, full_ink=full_ink, rgb=rgb,
                               forced_fondo=fondo if fondo in {"negro", "transparente"} else None)
            if item:
                if part > 1:
                    item["id"] += f"_{part}"
                found.append(item)

        if not found:
            notes.append(dict(confianza=round(score, 3), motivo="globo vacío o sin texto editable omitido"))
            continue

        balloon_num += 1
        key = f"globo_{balloon_num:02}"
        for item in found:
            item["balloon"] = key
            item["id"] = item["id"].replace(temp_key, key, 1)

        shape, rol_fuente = original_shape or classify_balloon_shape(gray, mask, polygons, fondo)
        covered |= mask > 0
        b_entry = dict(id=key, method="polygon", polygon=polygons[0], parts=polygons[1:],
                       shape=shape, rol_fuente=rol_fuente, fondo=fondo)
        bubbles.append(b_entry)
        for item in found:
            item["rol_fuente"] = rol_fuente
            if fondo in {"tramado", "transparente"} and "limpieza" not in item:
                item["limpieza"] = "generativa"
        texts.extend(found)

        reasons = []
        if score < .68:
            reasons.append("confianza moderada")
        if fondo in {"tramado", "transparente"}:
            reasons.append(f"interior {fondo}")
        if reasons:
            notes.append(dict(globo=key, confianza=round(score, 3), motivo=", ".join(reasons)))

    texts.extend(zonas_margen)
    detected = np.uint8(margin_mask) * 255
    for item in texts:
        detected |= segment_text(gray, rgb, item)

    audit = revisar_bloques(page, detected > 0)
    candidates = list(audit.get("revisar", []))
    for box in lines or []:
        left, top, right, bottom = box
        roi = np.s_[top:bottom, left:right]
        local = gray[roi]
        if local.size == 0:
            continue
        ink = local < 145 if np.median(local) > 160 else local > 180
        if ink.any():
            missing = np.count_nonzero(ink & (detected[roi] == 0)) / ink.sum()
            if missing >= .35:
                # Evitar duplicar líneas ya contenidas en un bloque de audit["revisar"].
                already = any(
                    max(0, min(right, c["caja"][2]) - max(left, c["caja"][0])) *
                    max(0, min(bottom, c["caja"][3]) - max(top, c["caja"][1]))
                    >= .6 * max(1, (right - left) * (bottom - top))
                    for c in candidates
                )
                if not already:
                    candidates.append(dict(origen="linea", caja=box, fraccion_sin_cubrir=round(float(missing), 3)))

    inverse_gray, inverse_rgb = 255 - gray, 255 - rgb
    for candidate in candidates:
        frac = candidate.get("fraccion_sin_cubrir", 0.0)
        if frac < .20:
            continue
        left, top, right, bottom = candidate["caja"]
        polygon = [[left, top], [right - 1, top], [right - 1, bottom - 1], [left, bottom - 1]]
        zone = dict(
            id=f"texto_independiente_{len(texts) + 1:02}", polygon=polygon,
            method="ink_and_halo", ink_tones=[{"gray": [175, 255]}], halo_tones=[{"gray": [32, 174]}],
            halo_radius=3, transition=1, fill_holes=True, min_area=2,
            limpieza="negro", role="dialogo", rol_fuente="normal", excluir_trazos_cortados=True,
        )
        inside = covered[(top + bottom - 1) // 2, (left + right - 1) // 2]
        dialogue = (candidate.get("clase") == 1 and candidate.get("confianza", 0) >= .7)
        added = False
        if (dialogue or (inside and candidate.get("origen") == "linea")) and frac >= .35:
            if flat_black_dialogue(gray, rgb, zone):
                fill = "negro"
            elif flat_black_dialogue(inverse_gray, inverse_rgb, zone):
                fill = "blanco"
                zone = dict(
                    id=zone["id"], polygon=polygon, method="ink_and_halo",
                    ink_tones=[{"gray": [0, 162]}], halo_tones=[{"gray": [163, 212]}],
                    halo_radius=2, transition=1, min_area=2,
                    limpieza="blanco", role="dialogo", rol_fuente="normal", excluir_trazos_cortados=True,
                )
            else:
                fill = None
            strokes = segment_text(gray, rgb, zone) > 0 if fill else None
            if fill and strokes is not None and strokes.any() and np.count_nonzero(strokes & (detected != 0)) < .15 * strokes.sum():
                texts.append(zone)
                detected[strokes] = 255
                candidate["id_propuesto"] = zone["id"]
                added = True
        if not added:
            sugerencia = "posible_sfx_exterior" if candidate.get("clase") == 2 else "revisar_rotulo_o_dialogo"
            notes.append(dict(candidate, sugerencia=sugerencia,
                              motivo="texto independiente con trazos fuera de la propuesta"))

    notes.extend(exterior_alerts(gray, covered | (detected > 0)))
    inventory = {
        "bloques": audit.get("bloques", []),
        "lineas": lines,
        "detector_bloques_disponible": audit["disponible"],
    }
    profile = dict(size=[width, height], balloons=bubbles, text=texts, deteccion_raw=inventory)
    if margenes_blancos:
        profile["margenes_blancos"] = margenes_blancos
    return profile, notes


def build_profile(path, model, imgsz, confidence, device, dest=None, extra_models=None):
    p_frame = model.predict(source=str(path), imgsz=imgsz, conf=confidence, device=device,
                            retina_masks=True, verbose=False, max_det=80)[0]
    s_frame, b_frame = None, None
    if extra_models:
        seg_m, box_m = extra_models
        if seg_m is not None:
            s_frame = seg_m.predict(source=str(path), imgsz=imgsz, conf=.45, device=device,
                                    retina_masks=True, verbose=False, max_det=80)[0]
        if box_m is not None:
            b_frame = box_m.predict(source=str(path), imgsz=imgsz, conf=.45, device=device,
                                    verbose=False, max_det=80)[0]
    return build_profile_from_frames(path, p_frame, s_frame, b_frame, dest=dest)


def local_detector(path, load_companions=True):
    if not path.is_file():
        raise ValueError(f"No encontré el modelo local {path}. Indica un segmentador .pt con --modelo.")
    import torch
    from ultralytics import YOLO

    model = YOLO(str(path))
    if model.task != "segment":
        raise ValueError("El modelo debe ser un segmentador de globos, no un detector de cajas.")
    device = 0 if torch.cuda.is_available() else "cpu"
    if not load_companions:
        return model, device
    seg_extra = YOLO(str(EXTRA_SEG_MODEL)) if path.resolve() == LOCAL_MODEL.resolve() and EXTRA_SEG_MODEL.is_file() else None
    box_extra = YOLO(str(EXTRA_BOX_MODEL)) if path.resolve() == LOCAL_MODEL.resolve() and EXTRA_BOX_MODEL.is_file() else None
    return model, device, (seg_extra, box_extra)


def main():
    parser = argparse.ArgumentParser(description="Detecta globos localmente y enlienza su texto por lote.")
    parser.add_argument("entrada", type=Path, help="Imagen o carpeta de imágenes")
    parser.add_argument("-o", "--salida", type=Path, default=Path("salida_automatica"))
    parser.add_argument("--modelo", type=Path, default=LOCAL_MODEL)
    parser.add_argument("--perfiles", type=Path, help="Reutiliza perfiles revisados con el mismo nombre")
    parser.add_argument("--faltantes-de", type=Path, help="Solo propone páginas sin perfil editorial en esta carpeta")
    parser.add_argument("--solo-propuestas", action="store_true", help="Genera perfiles locales y omite la exportación de máscaras")
    parser.add_argument("--tamano", type=int, default=960)
    parser.add_argument("--confianza", type=float, default=.55)
    parser.add_argument("--dispositivo", default=None, help="Selección automática, cpu o índice de GPU")
    parser.add_argument("--trabajadores", type=int, default=min(6, os.cpu_count() or 2),
                        help="Hilos paralelos para postprocesado y exportación")
    args = parser.parse_args()

    if args.entrada.is_file():
        pages = [args.entrada]
    elif args.entrada.is_dir():
        pages = sorted(p for p in args.entrada.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_TYPES)
    else:
        pages = []
    if not pages:
        parser.exit(2, "No hay imágenes para procesar.\n")
    if len({p.stem.casefold() for p in pages}) != len(pages):
        parser.exit(2, "Hay imágenes con nombres base repetidos.\n")
    if not 0 < args.confianza <= 1 or args.tamano < 320 or args.trabajadores < 1:
        parser.exit(2, "Confianza, tamaño o trabajadores no válidos.\n")

    args.salida.mkdir(parents=True, exist_ok=True)
    yolo_cfg = Path(__file__).resolve().parents[1] / "work" / ".yolo_cfg"
    yolo_cfg.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("YOLO_CONFIG_DIR", str(yolo_cfg))

    work_items = []
    to_predict = []
    for page in pages:
        if args.faltantes_de and (args.faltantes_de / (page.stem + ".json")).is_file():
            continue
        config = args.perfiles / (page.stem + ".json") if args.perfiles else None
        if config and config.is_file():
            work_items.append((page, config, None))
        else:
            work_items.append((page, None, len(to_predict)))
            to_predict.append(page)

    frames_by_idx = {}
    use_opencv_fallback = not args.modelo.is_file()
    if to_predict:
        if use_opencv_fallback:
            for idx in range(len(to_predict)):
                frames_by_idx[idx] = (None, None, None)
        else:
            model, auto_device, companions = local_detector(args.modelo, load_companions=True)
            seg_extra, box_extra = companions
            dev = args.dispositivo or auto_device
            batch_size = 8 if dev != "cpu" else 2
            for start_i in range(0, len(to_predict), batch_size):
                chunk = [str(p) for p in to_predict[start_i:start_i + batch_size]]
                p_res = model.predict(source=chunk, imgsz=args.tamano, conf=args.confianza,
                                      device=dev, retina_masks=True, verbose=False, max_det=80)
                s_res = (seg_extra.predict(source=chunk, imgsz=args.tamano, conf=.45,
                                           device=dev, retina_masks=True, verbose=False, max_det=80)
                         if seg_extra is not None else [None] * len(chunk))
                b_res = (box_extra.predict(source=chunk, imgsz=args.tamano, conf=.45,
                                           device=dev, verbose=False, max_det=80)
                         if box_extra is not None else [None] * len(chunk))
                for offset, (pf, sf, bf) in enumerate(zip(p_res, s_res, b_res)):
                    frames_by_idx[start_i + offset] = (pf, sf, bf)

    def process_item(entry):
        page, config, pred_idx = entry
        t0 = perf_counter()
        dest = args.salida / page.stem
        try:
            if config is not None:
                profile = json.loads(config.read_text(encoding="utf-8-sig"))
                notes, origin = [], "perfil revisado"
            else:
                pf, sf, bf = frames_by_idx[pred_idx]
                profile, notes = build_profile_from_frames(page, pf, sf, bf, dest=dest)
                origin = "detección opencv" if use_opencv_fallback else "detección local"
            dest.mkdir(parents=True, exist_ok=True)
            profile_path = dest / "perfil.json"
            profile_path.write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8")
            if not args.solo_propuestas:
                render(page, profile_path, dest)
            return dict(pagina=page.name, origen=origin, globos=len(profile["balloons"]),
                        alertas=notes, segundos=round(perf_counter() - t0, 3))
        except (OSError, ImportError, ValueError, KeyError, TypeError, RuntimeError) as exc:
            return dict(pagina=page.name, error=str(exc))

    with ThreadPoolExecutor(max_workers=min(args.trabajadores, max(1, len(work_items)))) as pool:
        report = list(pool.map(process_item, work_items))

    (args.salida / "revision.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    errors = [item for item in report if "error" in item]
    for error in errors:
        print(f"{error['pagina']}: {error['error']}")
    if errors:
        parser.exit(1, "Revisa revision.json.\n")


if __name__ == "__main__":
    main()
