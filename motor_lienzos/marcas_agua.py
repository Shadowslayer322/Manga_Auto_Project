"""Detección automática de marcas de agua fijas (RawLazy.Com y DL-Raw.Se)."""
import numpy as np


def _rect_poly(x0: int, y0: int, x1: int, y1: int) -> list[list[int]]:
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def detectar_marcas_agua_fijas(
    gray: np.ndarray,
    rgb: np.ndarray,
    *,
    existentes: set[str] | None = None,
) -> list[dict]:
    """Detecta automáticamente RawLazy.Com (arriba-izq) y DL-Raw.Se (abajo-der) en su posición fija."""
    if gray is None or rgb is None:
        return []
    h, w = gray.shape[:2]
    skip = existentes or set()
    detected: list[dict] = []

    # 1. RawLazy.Com (superior izquierda)
    if "watermark_01" not in skip:
        x0 = max(0, int(round(w * (70 / 720))))
        y0 = max(0, int(round(h * (13 / 1024))))
        x1 = min(w - 1, int(round(w * (185 / 720))))
        y1 = min(h - 1, int(round(h * (27 / 1024))))
        # Evitar morder el borde horizontal superior de la viñeta si cae en las primeras filas.
        while y0 < y1 - 4 and y0 <= int(round(h * (16 / 1024))):
            if float(np.mean(gray[y0, x0:x1] < 120)) > 0.65:
                y0 += 1
            else:
                break
        if x1 > x0 and y1 > y0:
            sub_rgb = rgb[y0:y1, x0:x1].astype(np.int16)
            chroma = np.ptp(sub_rgb, axis=2)
            if float(np.mean(chroma >= 22)) >= 0.04:
                bg_mask = chroma < 18
                bg_vals = gray[y0:y1, x0:x1][bg_mask]
                limpieza = "blanco" if (bg_vals.size > 0 and float(np.mean(bg_vals >= 242)) >= 0.90) else "generativa"
                detected.append({
                    "id": "watermark_01",
                    "role": "aviso_revista",
                    "polygon": _rect_poly(x0, y0, x1, y1),
                    "method": "polygon",
                    "limpieza": limpieza,
                })

    # 2. DL-Raw.Se (inferior derecha)
    if "watermark_02" not in skip:
        x0 = max(0, int(round(w * (553 / 720))))
        y0 = max(0, int(round(h * (997 / 1024))))
        x1 = min(w - 1, int(round(w * (650 / 720))))
        y1 = min(h - 1, int(round(h * (1012 / 1024))))
        if x1 > x0 and y1 > y0:
            sub_gray = gray[y0:y1, x0:x1]
            if float(np.mean(sub_gray < 185)) >= 0.04:
                ry0, ry1 = max(0, y0 - 4), min(h, y1 + 4)
                rx0, rx1 = max(0, x0 - 4), min(w, x1 + 4)
                ring_mask = np.ones((ry1 - ry0, rx1 - rx0), dtype=bool)
                ring_mask[(y0 - ry0):(y1 - ry0), (x0 - rx0):(x1 - rx0)] = False
                ring_vals = gray[ry0:ry1, rx0:rx1][ring_mask]
                is_white = ring_vals.size > 0 and float(np.mean(ring_vals >= 242)) >= 0.92
                if is_white:
                    detected.append({
                        "id": "watermark_02",
                        "role": "aviso_revista",
                        "polygon": _rect_poly(x0, y0, x1, y1),
                        "method": "polygon",
                        "limpieza": "blanco",
                    })
                else:
                    detected.append({
                        "id": "watermark_02",
                        "role": "aviso_revista",
                        "polygon": _rect_poly(x0, y0, x1, y1),
                        "method": "ink_and_halo",
                        "ink_tones": [{"gray": [0, 155]}],
                        "halo_tones": [{"gray": [156, 200]}],
                        "halo_radius": 1,
                        "transition": 1,
                        "min_area": 2,
                        "limpieza": "generativa",
                    })

    return detected
