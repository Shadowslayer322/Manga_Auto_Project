"""Genera perfiles en paralelo a partir de semillas y cajas exactas de un lote."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
from time import perf_counter

import cv2
import numpy as np

from lienzos import fill_silhouette
from marcas_agua import detectar_marcas_agua_fijas


def _rect_poly(box, w, h):
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    x0, x1 = max(0, x0), min(w - 1, x1)
    y0, y1 = max(0, y0), min(h - 1, y1)
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def _extract_balloon(gray, clip, seed, forced_fondo=None):
    h, w = gray.shape
    x0, y0, x1, y1 = [int(round(v)) for v in clip]
    x0, x1 = max(0, x0), min(w, x1)
    y0, y1 = max(0, y0), min(h, y1)
    sub = gray[y0:y1, x0:x1]
    sx = max(0, min(x1 - x0 - 1, int(round(seed[0])) - x0))
    sy = max(0, min(y1 - y0 - 1, int(round(seed[1])) - y0))

    thresholds = [145] if forced_fondo == "transparente" else [205, 145]
    chosen_reg = None
    for thr in thresholds:
        fx, fy = sx, sy
        if sub[fy, fx] < thr:
            ry0, ry1 = max(0, sy - 20), min(sub.shape[0], sy + 21)
            rx0, rx1 = max(0, sx - 20), min(sub.shape[1], sx + 21)
            ys, xs = np.where(sub[ry0:ry1, rx0:rx1] >= thr)
            if not len(xs):
                continue
            d2 = (xs + rx0 - sx) ** 2 + (ys + ry0 - sy) ** 2
            k = int(np.argmin(d2))
            fx, fy = int(xs[k] + rx0), int(ys[k] + ry0)
        light = (sub >= thr).astype(np.uint8) * 255
        mask = np.zeros((sub.shape[0] + 2, sub.shape[1] + 2), np.uint8)
        cv2.floodFill(light, mask, (fx, fy), 128)
        reg = (light == 128).astype(np.uint8) * 255
        if np.count_nonzero(reg) >= 200:
            chosen_reg = reg
            break
    if chosen_reg is None:
        raise ValueError(f"Semilla {seed} fuera de interior claro en clip {clip}")

    filled = fill_silhouette(chosen_reg)
    cnts, _ = cv2.findContours(filled, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        raise ValueError(f"Sin contorno valido en clip {clip}")
    best = max(cnts, key=cv2.contourArea)
    eps = 0.0015 * cv2.arcLength(best, True)
    approx = cv2.approxPolyDP(best, eps, True)
    poly = [[int(pt[0][0] + x0), int(pt[0][1] + y0)] for pt in approx]

    fb = filled > 0
    vals = sub[fb]
    light_ratio = float(np.mean(vals > 224)) if vals.size else 1.0
    mid_tone_ratio = float(np.mean((vals >= 80) & (vals <= 235))) if vals.size else 0.0
    fondo = forced_fondo or ("transparente" if (mid_tone_ratio > 0.12 or light_ratio < 0.78) else "blanco")

    _, _, bw, bh = cv2.boundingRect(best)
    erode_r = max(4, min(8, round(min(bw, bh) * 0.03)))
    k_er = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (erode_r * 2 + 1, erode_r * 2 + 1))
    inner = cv2.erode(filled, k_er, borderType=cv2.BORDER_CONSTANT, borderValue=0) > 0
    inner_area = max(1, int(np.count_nonzero(inner)))

    ink_thr = 100 if fondo == "transparente" else 155
    raw_ink = (sub < ink_thr) & inner
    n_lbl, lbl, stats, _ = cv2.connectedComponentsWithStats(raw_ink.astype(np.uint8), connectivity=8)
    valid_ids = [
        i for i in range(1, n_lbl)
        if 2 <= stats[i, cv2.CC_STAT_AREA] <= max(80, int(inner_area * 0.18))
    ]
    if valid_ids:
        strokes = np.isin(lbl, valid_ids).astype(np.uint8) * 255
        pad = max(3, min(8, round(min(bw, bh) * 0.025)))
        tight = cv2.dilate(strokes, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (pad * 2 + 1, pad * 2 + 1)))
        bridge = max(8, min(22, round(min(bw, bh) * 0.07)))
        closed = cv2.morphologyEx(
            tight,
            cv2.MORPH_CLOSE,
            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (bridge * 2 + 1, bridge * 2 + 1)),
        )
        closed &= inner.astype(np.uint8) * 255
        t_cnts, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if t_cnts:
            pts = np.vstack(t_cnts)
            hull = cv2.convexHull(pts)
            hull_mask = np.zeros_like(filled)
            cv2.fillPoly(hull_mask, [hull], 255)
            hull_mask &= inner.astype(np.uint8) * 255
            m_cnts, _ = cv2.findContours(hull_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            t_best = max(m_cnts or t_cnts, key=cv2.contourArea)
            t_approx = cv2.approxPolyDP(t_best, 1.0, True)
            text_poly = [[int(pt[0][0] + x0), int(pt[0][1] + y0)] for pt in t_approx]
        else:
            text_poly = poly
    else:
        text_poly = poly

    return poly, text_poly, fondo


def _rotulo_entry(item, w, h):
    rid = item["id"]
    role = item.get("role") or "rotulo"
    estilo = item.get("estilo") or "blanco"
    poly = item.get("polygon") or _rect_poly(item["box"], w, h)
    if estilo == "polygon_blanco":
        return dict(id=rid, role=role, polygon=poly, method="polygon", limpieza="blanco")
    if estilo == "polygon_generativa":
        return dict(id=rid, role=role, polygon=poly, method="polygon", limpieza="generativa")
    if estilo == "generativa":
        return dict(
            id=rid, role=role, polygon=poly, method="ink_and_halo",
            ink_tones=[{"gray": [0, 155]}], halo_tones=[{"gray": [156, 200]}],
            halo_radius=1, transition=1, min_area=2, limpieza="generativa",
        )
    return dict(
        id=rid, role=role, polygon=poly, method="ink_and_halo",
        ink_tones=[{"gray": [0, 162]}], halo_tones=[{"gray": [163, 212]}],
        halo_radius=2, transition=1, min_area=2, limpieza="blanco",
    )


def build_page_profile(raw_path: Path, spec: dict, out_dir: Path):
    t0 = perf_counter()
    bgr = cv2.imread(str(raw_path), cv2.IMREAD_COLOR)
    if bgr is None:
        raise OSError(f"No se pudo leer {raw_path}")
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape
    balloons = []
    texts = []

    for b in spec.get("balloons", []):
        bid = b["id"]
        poly, text_poly, fondo = _extract_balloon(gray, b["clip"], b["seed"], b.get("fondo"))
        balloons.append({
            "id": bid,
            "method": "polygon",
            "polygon": poly,
            "shape": b.get("shape") or "circular",
            "fondo": fondo,
        })
        if fondo == "transparente":
            texts.append({
                "id": f"{bid}_texto",
                "balloon": bid,
                "role": "dialogo",
                "polygon": text_poly,
                "limpieza": "generativa",
                "method": "ink_and_halo",
                "ink_tones": [{"gray": [0, 95]}],
                "halo_tones": [{"gray": [96, 145]}],
                "halo_radius": 1,
                "transition": 1,
                "min_area": 3,
            })
        else:
            texts.append({
                "id": f"{bid}_texto",
                "balloon": bid,
                "role": "dialogo",
                "polygon": text_poly,
                "limpieza": "blanco",
                "method": "ink_and_halo",
                "ink_tones": [{"gray": [0, 162]}],
                "halo_tones": [{"gray": [163, 212]}],
                "halo_radius": 2,
                "transition": 1,
                "min_area": 2,
            })

    for rot in spec.get("rotulos", []):
        texts.append(_rotulo_entry(rot, w, h))

    if not spec.get("omitir_marcas_agua"):
        texts.extend(detectar_marcas_agua_fijas(gray, rgb, existentes={t["id"] for t in texts}))

    out_dir.mkdir(parents=True, exist_ok=True)
    perfil_path = out_dir / f"{raw_path.stem}.json"
    perfil = {"size": [w, h], "balloons": balloons, "text": texts}
    perfil_path.write_text(json.dumps(perfil, ensure_ascii=False, indent=2), encoding="utf-8")
    return raw_path.name, len(balloons), len(texts), round(perf_counter() - t0, 3)


def main():
    parser = argparse.ArgumentParser(description="Genera perfiles paralelos desde semillas por lote.")
    parser.add_argument("raw_dir", type=Path)
    parser.add_argument("espec_json", type=Path)
    parser.add_argument("perfiles_out_dir", type=Path)
    parser.add_argument("--trabajadores", type=int, default=min(6, os.cpu_count() or 2))
    args = parser.parse_args()

    espec = json.loads(args.espec_json.read_text(encoding="utf-8-sig"))
    paginas = espec.get("paginas", espec)
    raw_by_stem = {p.stem: p for p in sorted(args.raw_dir.iterdir()) if p.is_file()}
    tasks = []
    for stem, spec in paginas.items():
        key = Path(stem).stem
        if key not in raw_by_stem:
            raise FileNotFoundError(f"No existe RAW para {stem} en {args.raw_dir}")
        tasks.append((raw_by_stem[key], spec))

    t0 = perf_counter()
    with ThreadPoolExecutor(max_workers=max(1, min(args.trabajadores, len(tasks)))) as pool:
        results = list(pool.map(lambda it: build_page_profile(it[0], it[1], args.perfiles_out_dir), tasks))
    total = round(perf_counter() - t0, 3)
    for name, nb, nt, sec in results:
        print(f"{name}: globos={nb}, textos={nt} ({sec}s)")
    print(f"Lote semillas completado en {total}s")


if __name__ == "__main__":
    main()
