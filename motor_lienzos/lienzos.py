import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

IMAGE_TYPES = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}
NON_TEXT_ROLES = {"decoracion", "respiracion", "vacio", "signo_aislado", "numero_aislado"}

BALLOON_COLORS = {
    "grito": [245, 51, 78],
    "normal": [42, 113, 247],
    "alegria": [255, 194, 35],
    "miedo": [154, 82, 235],
    "cuadro": [55, 192, 95],
    "nube": [228, 113, 184],
    "ondulado": [165, 169, 237],
    "pensamiento": [83, 209, 190],
    "electronico": [253, 139, 55],
    "flash": [249, 241, 140],
    "flash_uni": [148, 102, 209],
    "voz_baja": [125, 154, 170],
    "varias_voces": [114, 175, 254],
}

SHAPE_DEFAULTS = {
    "circular": "normal",
    "doble": "normal",
    "cadena": "normal",
    "explosivo": "grito",
    "nube": "nube",
    "ondulado": "ondulado",
    "cuadrado": "cuadro",
    "pensamiento": "pensamiento",
    "electronico": "electronico",
    "flash": "flash",
    "flash_uni": "flash_uni",
    "voz_baja": "voz_baja",
    "varias_voces": "varias_voces",
}


def points(values, size, minimum):
    if len(values) < minimum:
        raise ValueError(f"Se requieren al menos {minimum} puntos.")
    result = np.asarray(values, dtype=np.int32)
    width, height = size
    if result.shape != (len(values), 2) or (
        (result < 0).any() or (result[:, 0] >= width).any()
        or (result[:, 1] >= height).any()
    ):
        raise ValueError(f"Coordenadas fuera de la página de {width} x {height}.")
    return result


def polygon_mask(shape, polygon):
    height, width = shape
    mask = np.zeros(shape, dtype=np.uint8)
    cv2.fillPoly(mask, [points(polygon, (width, height), 3)], 255)
    return mask


def grow(mask, radius):
    if not 0 <= radius <= 128:
        raise ValueError("El margen debe estar entre 0 y 128 px.")
    if radius == 0:
        return mask
    axis = np.arange(-radius, radius + 1)
    disk = (axis[:, None] ** 2 + axis[None, :] ** 2 <= radius ** 2).astype(np.uint8)
    return cv2.dilate(mask, disk)


def fill_silhouette(region):
    outlines, _ = cv2.findContours(region, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filled = np.zeros_like(region)
    cv2.drawContours(filled, outlines, -1, 255, cv2.FILLED)
    return filled


def has_radial_rays(gray, core, band_width):
    """Busca varios trazos finos que apunten al interior en distintos ángulos."""
    ring = (grow(core, band_width) > 0) & (core == 0)
    _, labels, stats, centers = cv2.connectedComponentsWithStats(
        np.uint8((gray < 165) & ring), connectivity=8)
    moments = cv2.moments(core)
    if moments["m00"] == 0:
        return False
    origin = np.array([moments["m10"], moments["m01"]]) / moments["m00"]
    sectors = set()
    rays = 0
    for label, (x, y, w, h, area) in enumerate(stats[1:], 1):
        if not 4 <= area <= max(140, band_width * 14):
            continue
        pixels = (labels[y:y+h, x:x+w] == label).astype(np.uint8)
        pts = cv2.findNonZero(pixels)
        if pts is None or len(pts) < 4:
            continue
        _, (width, height), angle = cv2.minAreaRect(pts)
        if max(width, height) < max(5, 1.8 * (min(width, height) + 1)):
            continue
        theta = np.radians(angle if width >= height else angle + 90)
        radial = centers[label] - origin
        norm = np.linalg.norm(radial)
        if norm < 1e-3 or abs(radial @ [np.cos(theta), np.sin(theta)]) < .65 * norm:
            continue
        rays += 1
        direction = np.arctan2(radial[1], radial[0])
        sectors.add(int(np.floor((direction + np.pi) * 4 / np.pi)) % 8)
    return (rays >= 5 and len(sectors) >= 2) or rays >= 8


def radial_balloon_interior(gray, mask, shape=None):
    """Conserva el centro claro hasta el nacimiento de los rayos."""
    if shape in {"circular", "doble", "cadena", "nube", "pensamiento", "ondulado", "normal"}:
        return mask
    x, y, w, h = cv2.boundingRect(mask)
    if min(w, h) < 32:
        return mask
    roi = np.s_[y:y+h, x:x+w]
    selection = mask[roi]
    light = np.uint8((gray[roi] >= 205) & (selection > 0)) * 255
    radius = min(18, max(3, round(min(w, h) * .025)))
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * radius + 1,) * 2)
    opened = cv2.morphologyEx(light, cv2.MORPH_OPEN, kernel,
                              borderType=cv2.BORDER_CONSTANT, borderValue=0)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(opened, connectivity=8)
    if count < 2:
        return mask
    main = 1 + stats[1:, cv2.CC_STAT_AREA].argmax()
    core = fill_silhouette(np.uint8(labels == main) * 255) & selection
    ratio = cv2.countNonZero(core) / max(1, cv2.countNonZero(selection))
    is_radial = (has_radial_rays(gray[roi], core, max(10, radius + 3)) or
                 shape in {"flash", "flash_uni", "grito", "erizado"})
    if not (.18 <= ratio <= .98) or not is_radial:
        return mask
    refined = np.zeros_like(mask)
    refined[roi] = core
    return refined


def segment_balloon(gray, item):
    if item["method"] == "polygon":
        mask = polygon_mask(gray.shape, item["polygon"])
        if item.get("fondo") in (None, "blanco") and item.get("shape") != "cuadrado":
            return radial_balloon_interior(gray, mask, shape=item.get("shape"))
        return mask
    if item["method"] != "seed":
        raise ValueError(f"Método de globo desconocido: {item['method']}")

    h, w = gray.shape
    x, y = (int(n) for n in points([item["seed"]], (w, h), 1)[0])
    light = (gray > item.get("threshold", 180)).astype(np.uint8)
    if "limit" in item:
        light &= polygon_mask(gray.shape, item["limit"]) > 0
    if not light[y, x]:
        raise ValueError("La semilla debe caer en el interior claro del globo.")
    cv2.floodFill(light, None, (x, y), 2, flags=4)
    mask = fill_silhouette(np.uint8(light == 2) * 255)
    if np.count_nonzero(mask) > gray.size * item.get("max_fraction", 0.20):
        raise ValueError("El relleno salió del globo. Ajusta el límite o usa polygon.")
    if item.get("fondo") in (None, "blanco") and item.get("shape") != "cuadrado":
        return radial_balloon_interior(gray, mask, shape=item.get("shape"))
    return mask


def tone_mask(gray, rgb, tones):
    match = np.zeros(gray.shape, dtype=bool)
    for tone in tones:
        if "gray" in tone:
            low, high = tone["gray"]
            if not 0 <= low <= high <= 255:
                raise ValueError("El rango de gris debe estar entre 0 y 255.")
            match |= (gray >= low) & (gray <= high)
        elif "rgb" in tone:
            color = np.asarray(tone["rgb"], dtype=np.float32)
            tolerance = tone.get("tolerance", 35)
            if color.shape != (3,) or not np.all((color >= 0) & (color <= 255)) or not 0 <= tolerance <= 442:
                raise ValueError("Color RGB o tolerancia no válidos.")
            diff = rgb.astype(np.float32) - color
            match |= np.sum(diff ** 2, axis=2) <= tolerance ** 2
        else:
            raise ValueError("Cada tono requiere gray o rgb.")
    return match


def filter_components(selected, min_area, max_area):
    _, labels, stats, _ = cv2.connectedComponentsWithStats(selected.astype(np.uint8), 8)
    area = stats[:, cv2.CC_STAT_AREA]
    keep = (area >= min_area) & (area <= max_area)
    keep[0] = False
    return keep[labels].astype(np.uint8) * 255


def segment_ink_and_halo(gray, rgb, limit, item):
    bounds = np.nonzero(limit)
    if not len(bounds[0]):
        raise ValueError("El polígono del texto está vacío.")
    ys, xs = bounds
    window = np.s_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    local_gray, local_rgb = gray[window], rgb[window]
    inside = limit[window] > 0
    ink = tone_mask(local_gray, local_rgb, item["ink_tones"]) & inside
    ink = filter_components(ink, item.get("min_area", 4), item.get("max_area", gray.size))
    # Discard isolated flecks when most white strokes form a nearby text block.
    proximity = item.get("proximidad_tinta", 0)
    if proximity and ink.any():
        _, groups = cv2.connectedComponents(grow(ink, proximity), connectivity=8)
        counts = np.bincount(groups[ink > 0])
        ink[counts[groups] < max(1, counts.max() * .08)] = 0
    radius = item.get("halo_radius", 6)
    reach = grow(ink, radius) > 0
    halo = tone_mask(local_gray, local_rgb, item["halo_tones"]) & inside & reach

    # Bridge the antialiased transition, then keep halo pieces touching the ink.
    bridge = grow(ink, item.get("transition", 1)) > 0
    allowed = (halo | (bridge & reach)) & inside
    _, labels = cv2.connectedComponents(allowed.astype(np.uint8), connectivity=8)
    linked = np.unique(labels[ink > 0])
    linked = linked[linked != 0]
    selected = (ink > 0) | np.isin(labels, linked)
    local_mask = selected.astype(np.uint8) * 255
    if item.get("fill_holes", False):
        local_mask = fill_silhouette(local_mask) & limit[window]
    result = np.zeros_like(limit)
    result[window] = grow(local_mask, item.get("margin", 0)) & limit[window]
    return result


def ink_in_polygon(gray, rgb, inside, *, dark_only=False):
    """Estima los trazos dentro de una caja editorial, usando color y contraste local."""
    # Un sello de color sobre arte monocromo se distingue incluso sobre trama o líneas negras.
    rgb16 = rgb.astype(np.int16)
    chroma = np.ptp(rgb16, axis=2)
    if not dark_only and np.mean(chroma[inside] < 18) >= .55:
        color = (chroma >= 22) & inside
        if np.count_nonzero(color) >= 8:
            return filter_components(color, 2, gray.size)
    scale = max(5, min(19, (min(gray.shape) // 4) | 1))
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (scale, scale))
    dark = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, kernel)
    light = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, kernel) if not dark_only else None
    contrast = dark if light is None else cv2.max(dark, light)
    threshold = max(18, float(np.percentile(contrast[inside], 84)) * .52)
    if light is None:
        selected = dark >= threshold
    else:
        dark_score = np.count_nonzero((dark >= threshold) & inside)
        light_score = np.count_nonzero((light >= threshold) & inside)
        selected = (light if light_score > dark_score * 1.25 else dark) >= threshold
    selected &= inside
    # Si una franja o mancha llena casi todo el límite, no es una silueta de letras.
    return filter_components(selected, 2, max(2, int(np.count_nonzero(inside) * .48)))


def isolated_balloon_rays(region, labels, boxes, scale):
    """Reconoce haces de líneas del globo que se confunden con un carácter."""
    count, clusters, groups, _ = cv2.connectedComponentsWithStats(grow(region, 3), connectivity=8)
    if count <= 2:
        return set()
    mapping = np.zeros(len(boxes) + 1, dtype=np.int32)
    selected = labels > 0
    mapping[labels[selected]] = clusters[selected]
    rejected = set()
    for group in range(1, count):
        members = np.flatnonzero(mapping[1:] == group)
        if members.size < 3:
            continue
        x, y, w, h = groups[group, :4]
        other = groups[1:][np.arange(1, count) != group]
        dx = np.maximum(0, np.maximum(other[:, 0] - (x + w), x - other[:, 0] - other[:, 2]))
        dy = np.maximum(0, np.maximum(other[:, 1] - (y + h), y - other[:, 1] - other[:, 3]))
        if np.hypot(dx, dy).min() <= max(8, scale * .65):
            continue
        directions = []
        for i in members:
            left, top, width, height = boxes[i]
            part = labels[top:top + height, left:left + width] == i + 1
            _, (wide, high), angle = cv2.minAreaRect(cv2.findNonZero(part.astype(np.uint8)))
            if max(wide, high) >= 4 * max(1, min(wide, high)):
                directions.append(angle if wide >= high else angle + 90)
        if len(directions) == members.size:
            angles = np.deg2rad(np.asarray(directions) * 2)
            if abs(np.exp(1j * angles).mean()) > .88:
                rejected.update(members)
    return rejected


def protect_balloon_contour(mask, balloon, ink_labels, ink_stats):
    """Bloquea tinta unida al dibujo exterior antes de expandir los trazos."""
    x, y, w, h = cv2.boundingRect(balloon)
    mask &= balloon
    if not w or not mask.any():
        return None
    roi = np.s_[max(0, y - 4):y + h + 4, max(0, x - 4):x + w + 4]
    labels = ink_labels[roi]
    inside = balloon[roi] > 0
    selected = mask[roi] > 0
    counts = np.bincount(labels[inside], minlength=len(ink_stats))
    size = ink_stats[:, cv2.CC_STAT_AREA]
    outside = size - counts
    erosion = cv2.erode(inside.astype(np.uint8), np.ones((5, 5), np.uint8),
                        borderType=cv2.BORDER_CONSTANT, borderValue=0)
    edge = inside & ~erosion.astype(bool)
    boundary_counts = np.bincount(labels[edge], minlength=len(size))
    # Un carácter pegado al borde por unos píxeles puede ser válido. Las
    # conexiones sustanciales al exterior y los trazos largos del marco se conservan.
    outside_ink = outside >= np.maximum(8, size * .20)
    span = np.maximum(ink_stats[:, cv2.CC_STAT_WIDTH], ink_stats[:, cv2.CC_STAT_HEIGHT])
    border_ink = (span >= max(28, .35 * min(w, h))) & (boundary_counts >= np.maximum(6, size * .12))
    min_dim = np.minimum(ink_stats[:, cv2.CC_STAT_WIDTH], ink_stats[:, cv2.CC_STAT_HEIGHT]) + 1
    radial_spikes = (boundary_counts >= 1) & (span >= 6) & (span / min_dim >= 1.8) & (size <= 500)
    possible = grow(selected.astype(np.uint8) * 255, 3) > 0
    touching = np.unique(labels[possible])
    rejected = touching[(touching != 0) & (outside_ink[touching] | border_ink[touching] | radial_spikes[touching])]
    if not rejected.size:
        return None
    guard = grow(np.isin(labels, rejected).astype(np.uint8) * 255, 3)
    local_mask = mask[roi]
    local_mask[guard > 0] = 0
    return roi, guard


def verify_white_strokes(mask):
    """Retira fragmentos débiles o compactos fuera de las líneas de texto."""
    x, y, w, h = cv2.boundingRect(mask)
    if not w:
        return []
    region = mask[y:y+h, x:x+w]
    _, labels, stats, centers = cv2.connectedComponentsWithStats(region, connectivity=8)
    boxes = stats[1:, :4]
    areas = stats[1:, cv2.CC_STAT_AREA]
    if len(areas) < 2:
        return []
    sizes = boxes[:, 2:].max(axis=1)
    reference = sizes[areas >= max(3, np.percentile(areas, 55))]
    typical = max(4, float(np.median(reference)) if reference.size else float(sizes.max()))
    anchors = (areas >= 4) & (sizes >= typical * .40)
    if not anchors.any():
        return []
    rays = isolated_balloon_rays(region, labels, boxes, typical)
    round_dots = (boxes[:, 2:].min(axis=1) >= sizes * .60) & (sizes <= typical * .55)
    removed = []
    for i, (left, top, width, height) in enumerate(boxes):
        if round_dots[i]:
            distances = np.abs(centers[1:] - centers[i + 1])
            axis, cross = distances.max(axis=1), distances.min(axis=1)
            comparable = round_dots & (sizes >= sizes[i] * .65) & (sizes <= sizes[i] * 1.55)
            if np.count_nonzero(comparable & (cross <= sizes[i] * .45)
                                & (axis >= sizes[i] * .8) & (axis <= sizes[i] * 4)) >= 2:
                continue
        others = anchors.copy()
        others[i] = False
        if not others.any():
            continue
        neighbors = boxes[others]
        dx = np.maximum(0, np.maximum(neighbors[:, 0] - (left + width), left - neighbors[:, 0] - neighbors[:, 2]))
        dy = np.maximum(0, np.maximum(neighbors[:, 1] - (top + height), top - neighbors[:, 1] - neighbors[:, 3]))
        distance = np.hypot(dx, dy).min()
        tiny = areas[i] <= max(2, typical * typical * .018)
        # Los puntos, acentos y furigana cercanos se mantienen, incluso si son muy chicos.
        discard = i in rays or (tiny and distance > max(4, typical * .55))
        if not discard and distance > max(6, typical * .40) and min(width, height) >= 4:
            offsets = np.abs(centers[1:][others] - centers[i + 1])
            aligned = ((offsets.min(axis=1) <= typical * .48) &
                       (offsets.max(axis=1) <= typical * 2.8)).any()
            if not aligned:
                roi = labels[top:top + height, left:left + width] == i + 1
                contour = cv2.findNonZero(roi.astype(np.uint8))
                rect_w, rect_h = cv2.minAreaRect(contour)[1]
                fill = areas[i] / ((rect_w + 1) * (rect_h + 1))
                discard = fill > .72
        if discard:
            roi = region[top:top + height, left:left + width]
            roi[labels[top:top + height, left:left + width] == i + 1] = 0
            removed.append([int(left + x), int(top + y), int(width), int(height)])
    return removed


def segment_text(gray, rgb, item):
    method = item["method"]
    height, width = gray.shape
    coords = points(item["polygon"], (width, height), 3)
    margin = item.get("margin", 0)
    if not 0 <= margin <= 128:
        raise ValueError("El margen debe estar entre 0 y 128 px.")
    pad = margin + item.get("outline_edge", 0)
    x0, y0 = np.maximum(coords.min(axis=0) - pad, 0)
    x1, y1 = np.minimum(coords.max(axis=0) + pad + 1, [width, height])
    window = np.s_[y0:y1, x0:x1]
    local_gray, local_rgb = gray[window], rgb[window]
    limit = np.zeros(local_gray.shape, dtype=np.uint8)
    cv2.fillPoly(limit, [coords - np.array([x0, y0], dtype=np.int32)], 255)
    result = np.zeros(gray.shape, dtype=np.uint8)
    if method == "polygon":
        if item.get("role") in NON_TEXT_ROLES or (item.get("role") == "sfx" and not item.get("balloon")):
            result[window] = grow(limit, margin)
        else:
            dark_only = item.get("limpieza") == "blanco"
            ink = ink_in_polygon(local_gray, local_rgb, limit > 0, dark_only=dark_only)
            result[window] = grow(ink, margin) & limit
        return result
    if method == "ink_and_halo":
        result[window] = segment_ink_and_halo(local_gray, local_rgb, limit, item)
        return result
    if method not in {"dark", "outlined"}:
        raise ValueError(f"Método de texto desconocido: {method}")

    threshold = item.get("threshold", 115 if method == "dark" else 232)
    selected = local_gray < threshold if method == "dark" else local_gray > threshold
    selected &= limit > 0
    if item.get("excluir_trazos_cortados"):
        inner = cv2.erode(limit, np.ones((3, 3), np.uint8), borderType=cv2.BORDER_CONSTANT, borderValue=0)
        _, labels = cv2.connectedComponents(np.uint8(selected))
        touching = np.unique(labels[(limit != inner) & selected])
        selected &= ~np.isin(labels, touching)
    strokes = filter_components(selected, item.get("min_area", 4), item.get("max_area", gray.size))
    if method == "outlined" or item.get("fill_holes", False):
        strokes = fill_silhouette(strokes)
    if method == "outlined" and item.get("outline_edge", 0):
        rim = grow(strokes, item["outline_edge"])
        rim &= np.uint8((local_gray >= item.get("edge_threshold", 170)) & (limit > 0)) * 255
        strokes |= rim
    result[window] = grow(strokes, margin)
    return result


def paint(result, original, mask, style, default_color, default_opacity, label):
    area = mask > 0
    color = np.asarray(style.get("color", default_color), dtype=np.float32)
    opacity = style.get("opacity", default_opacity)
    if color.shape != (3,) or not np.all((color >= 0) & (color <= 255)) or not 0 <= opacity <= 1:
        raise ValueError(f"Color u opacidad inválidos: {label}")
    result[area] = np.rint(original[area] * (1 - opacity) + color * opacity).astype(np.uint8)


def overlay(original, balloon_layers, text_mask, settings):
    result = original.copy()
    general = settings.get("balloons", {})
    for kind, mask in balloon_layers.items():
        style = general | settings.get("balloon_types", {}).get(kind, {})
        paint(result, original, mask, style, BALLOON_COLORS[kind], 0.42, kind)
    paint(result, original, text_mask, settings.get("text", {}), [0, 241, 220], 0.70, "texto")
    return result


def balloon_kind(zone):
    shape = zone.get("shape")
    if shape is not None and shape not in SHAPE_DEFAULTS:
        raise ValueError(f"Forma de globo desconocida: {shape}")
    kind = zone.get("type", SHAPE_DEFAULTS.get(shape, "normal"))
    if kind not in BALLOON_COLORS:
        raise ValueError(f"Tipo de globo desconocido: {kind}")
    return kind


def save_mask(mask, path):
    rgba = Image.new("RGBA", (mask.shape[1], mask.shape[0]), (255, 255, 255, 0))
    rgba.putalpha(Image.fromarray(mask))
    rgba.save(path, compress_level=6)


def flat_black_dialogue(gray, rgb, zone):
    """Comprueba la continuidad del negro dentro del polígono editorial del texto."""
    vertices = points(zone["polygon"], (gray.shape[1], gray.shape[0]), 3)
    x, y, w, h = cv2.boundingRect(vertices)
    local = gray[y:y+h, x:x+w]
    field = np.zeros_like(local)
    cv2.fillPoly(field, [vertices - [x, y]], 1)
    inside = field > 0
    area = inside.sum()
    if area < 40 or np.count_nonzero((local > 192) & inside) < 5:
        return False
    local_max = rgb[y:y+h, x:x+w].max(axis=2)
    near_black = (local_max < 16) & inside
    _, _, stats, _ = cv2.connectedComponentsWithStats(np.uint8(near_black), 8)
    if (len(stats) > 1 and stats[1:, 4].max() > .76 * area
            and np.count_nonzero((local > 32) & (local < 214) & inside) < .08 * area):
        return True
    # Polígonos ceñidos a letras blancas densas sobre globo negro plano (JPEG <= 22).
    bright = (local > 175) & inside
    halo = cv2.dilate(np.uint8(bright), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0
    bg = inside & ~halo
    bg_area = int(bg.sum())
    if bg_area < 30:
        return False
    black_bg = (local_max <= 22) & inside
    _, _, bg_stats, _ = cv2.connectedComponentsWithStats(np.uint8(black_bg), 8)
    if len(bg_stats) <= 1 or bg_stats[1:, 4].max() < .42 * area:
        return False
    return (np.count_nonzero((local_max <= 22) & bg) > .88 * bg_area
            and np.count_nonzero((local > 34) & (local < 185) & bg) < .06 * bg_area)


def render(image_path, profile_path, out_dir, include_sfx=False, on_text_mask=None,
           preserve_balloon_overflow=False):
    original = Image.open(image_path).convert("RGB")
    profile = json.loads(profile_path.read_text(encoding="utf-8-sig"))
    if len(profile.get("size", [])) != 2 or tuple(profile["size"]) != original.size:
        raise ValueError(f"El perfil debe indicar las dimensiones exactas de la imagen: {original.size}.")
    gray = np.asarray(original.convert("L"))
    pixels = np.asarray(original)
    bubbles = np.zeros(gray.shape, dtype=np.uint8)
    text = np.zeros_like(bubbles)
    by_id = {}
    layers = {}
    skipped_text = 0
    active_balloons = set()
    empty_regions = []
    white_discarded = {}
    contour_discarded = {}
    ink_components = None

    for zone in profile.get("balloons", []):
        key = zone["id"]
        if key in by_id:
            raise ValueError(f"ID de globo repetido: {key}")
        by_id[key] = zone
    masks_by_id = {}

    for zone in profile.get("text", []):
        key = zone.get("balloon")
        role = zone.get("role")
        if role in NON_TEXT_ROLES:
            continue
        if not include_sfx and role == "sfx" and key is None:
            skipped_text += 1
            continue
        if key is not None and by_id[key].get("role") in NON_TEXT_ROLES:
            continue
        black = zone.get("limpieza") == "negro" or (key is not None and by_id[key].get("fondo") == "negro")
        if black and zone["method"] == "dark":
            zone = dict(zone, method="outlined", threshold=96, min_area=1)
        result = segment_text(gray, pixels, zone)
        if not result.any():
            empty_regions.append(zone.get("id", zone["polygon"][0]))
            continue
        if key is not None and key not in masks_by_id:
            balloon = by_id[key]
            mask = segment_balloon(gray, balloon)
            for part in balloon.get("parts", []):
                mask |= polygon_mask(gray.shape, part)
            masks_by_id[key] = mask
        if key is not None and preserve_balloon_overflow:
            if not (result & masks_by_id[key]).any():
                empty_regions.append(zone.get("id", zone["polygon"][0]))
                continue
        elif key is not None and role != "sfx":
            result &= masks_by_id[key]
        elif key is not None:
            # A letter anchored inside a balloon may extend past its outline.
            balloon_mask = masks_by_id[key]
            if not (result & balloon_mask).any():
                empty_regions.append(zone.get("id", zone["polygon"][0]))
                continue
            anchor = grow(balloon_mask, zone.get("edge_allowance", 0)) > 0
            _, groups = cv2.connectedComponents((result > 0).astype(np.uint8), connectivity=8)
            keep = np.unique(groups[anchor & (result > 0)])
            result[~np.isin(groups, keep)] = 0
        if not result.any():
            empty_regions.append(zone.get("id", zone["polygon"][0]))
            continue
        backdrop = by_id[key].get("fondo") if key is not None else None
        fill = zone.get("limpieza")
        generative = fill == "generativa" or backdrop in {"tramado", "transparente"} or (key is None and fill is None)
        white_interior = key is not None and not black and not generative
        guard = None
        if white_interior:
            if ink_components is None:
                _, ink_labels, ink_stats, _ = cv2.connectedComponentsWithStats(
                    np.uint8(gray < 175), connectivity=8)
                ink_components = ink_labels, ink_stats
            before = cv2.countNonZero(result)
            guard = protect_balloon_contour(result, masks_by_id[key], *ink_components)
            removed = before - cv2.countNonZero(result)
            if removed:
                contour_discarded[zone.get("id", str(zone["polygon"][0]))] = removed
        if not black and not generative:
            discarded = verify_white_strokes(result)
            if discarded:
                white_discarded[zone.get("id", str(zone["polygon"][0]))] = discarded
        # El núcleo generativo sigue la letra. El difuminado se añade aparte.
        result = grow(result, 1 if generative else 3)
        if key is not None and (black or white_interior):
            result &= masks_by_id[key]
        if guard is not None:
            roi, protected = guard
            local_result = result[roi]
            local_result[protected > 0] = 0
        if white_interior and key is not None:
            balloon_mask = masks_by_id[key]
            inner_safety = cv2.erode(balloon_mask, np.ones((5, 5), np.uint8), borderType=cv2.BORDER_CONSTANT, borderValue=0)
            edge_zone = (balloon_mask > 0) & (inner_safety == 0)
            border_ink = np.uint8((gray < 175) & edge_zone) * 255
            if border_ink.any():
                stroke_shield = grow(border_ink, 2)
                result[stroke_shield > 0] = 0
        if not result.any():
            empty_regions.append(zone.get("id", zone["polygon"][0]))
            continue
        if key is not None:
            active_balloons.add(key)
        if on_text_mask is not None:
            on_text_mask(zone.get("id"), result, masks_by_id.get(key))
        text |= result

    finishing = profile.get("margenes_blancos", []) + profile.get("retoques_blancos", [])
    if finishing:
        mask = np.zeros_like(text)
        for polygon in finishing:
            cv2.fillPoly(mask, [points(polygon, original.size, 3)], 255)
        text |= mask
        if on_text_mask is not None:
            on_text_mask("acabado/blanco", mask, None)

    for key, zone in by_id.items():
        if key not in active_balloons:
            continue
        mask = masks_by_id[key]
        bubbles |= mask
        kind = balloon_kind(zone)
        if kind not in layers:
            layers[kind] = np.zeros_like(bubbles)
        layers[kind] |= mask
    combined = overlay(pixels, layers, text, profile.get("colors", {}))
    outside = (bubbles | text) == 0
    if not np.array_equal(combined[outside], pixels[outside]):
        raise RuntimeError("Se detectaron cambios fuera de las máscaras.")
    out_dir.mkdir(parents=True, exist_ok=True)
    save_mask(bubbles, out_dir / "mascara_globos.png")
    save_mask(text, out_dir / "mascara_texto.png")
    Image.fromarray(combined).save(out_dir / "superposicion.png", compress_level=3)
    status = dict(globos=len(active_balloons), globos_omitidos=[k for k in by_id if k not in active_balloons],
                  regiones_sin_trazos=empty_regions, sfx_exteriores_omitidos=skipped_text,
                  componentes_blancos_descartados=white_discarded,
                  pixeles_contorno_blanco_descartados=contour_discarded)
    print(f"{image_path.name} | {original.width} x {original.height} | globos: {len(active_balloons)} "
          f"| globos omitidos: {len(status['globos_omitidos'])} | texto: {np.count_nonzero(text)} px")
    return status


def render_batch(image_dir, profile_dir, out_dir, include_sfx=False, workers=4):
    profiles = sorted(profile_dir.glob("*.json"))
    if not image_dir.is_dir() or not profiles:
        raise ValueError("En modo lote se requieren una carpeta de imágenes y perfiles JSON.")
    by_name = {}
    for image in image_dir.iterdir():
        if image.is_file() and image.suffix.lower() in IMAGE_TYPES:
            by_name.setdefault(image.stem.casefold(), []).append(image)
    jobs = []
    for profile in profiles:
        matches = by_name.get(profile.stem.casefold(), [])
        if len(matches) != 1:
            raise ValueError(f"El perfil {profile.name} requiere exactamente una imagen con el mismo nombre.")
        jobs.append((matches[0], profile))
    if len({profile.stem.casefold() for _, profile in jobs}) != len(jobs):
        raise ValueError("Hay perfiles con nombres base repetidos.")
    if workers < 1:
        raise ValueError("Usa al menos un trabajador en paralelo.")

    def process(job):
        picture, profile = job
        try:
            return {"pagina": picture.name} | render(picture, profile, out_dir / profile.stem, include_sfx)
        except (OSError, ValueError, KeyError, TypeError, RuntimeError, cv2.error) as error:
            return {"pagina": picture.name, "error": str(error)}

    threads = cv2.getNumThreads()
    try:
        cv2.setNumThreads(1)
        with ThreadPoolExecutor(max_workers=min(workers, len(jobs))) as pool:
            report = list(pool.map(process, jobs))
    finally:
        cv2.setNumThreads(threads)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "revision.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    failures = [item["pagina"] for item in report if "error" in item]
    if failures:
        raise ValueError(f"Páginas con error: {', '.join(failures)}. Consulta revision.json.")


def main():
    parser = argparse.ArgumentParser(description="Genera máscaras de globos y texto sobre la página original.")
    parser.add_argument("imagen", type=Path)
    parser.add_argument("perfil", type=Path, help="JSON con los globos y las zonas de texto")
    parser.add_argument("-o", "--salida", type=Path, default=Path("salida"))
    parser.add_argument("--lote", action="store_true", help="Usa carpetas de imágenes y perfiles con nombres iguales")
    parser.add_argument("--incluir-sfx", action="store_true", help="Incluye las regiones etiquetadas como SFX")
    parser.add_argument("--trabajadores", type=int, default=min(4, os.cpu_count() or 1),
                        help="Número máximo de páginas a procesar a la vez")
    args = parser.parse_args()
    try:
        if args.lote:
            render_batch(args.imagen, args.perfil, args.salida, args.incluir_sfx, args.trabajadores)
        else:
            render(args.imagen, args.perfil, args.salida, args.incluir_sfx)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"Error: {error}\n")


if __name__ == "__main__":
    main()
