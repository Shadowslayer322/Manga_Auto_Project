"""Segunda lectura de la RAW para localizar bloques omitidos por las máscaras."""
from functools import lru_cache
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
import threading

import cv2
import numpy as np
from PIL import Image

_LOCK = threading.Lock()


@lru_cache(maxsize=1)
def detector():
    path = Path(os.environ.get("MANGAIA_DETECTOR_TEXTO", r"C:\Manga_Auto_Project\models\comictextdetector.pt.onnx"))
    if not path.is_file():
        return None
    try:
        import onnxruntime as ort
    except ImportError:
        return None
    options = ort.SessionOptions()
    options.intra_op_num_threads = min(8, max(2, (os.cpu_count() or 4) // 2))
    options.inter_op_num_threads = 1
    options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    return path, ort.InferenceSession(str(path), sess_options=options, providers=["CPUExecutionProvider"])


def vistas(page):
    yield page, 0, 0
    w, h = page.size
    if max(w, h) < 960:
        return
    # Ventanas solapadas adaptadas a página simple (2–3 tramos) o doble página (3–6 tramos).
    side = max(720, min(1440, min(w, h)))

    def starts(length):
        if length <= side:
            return [0]
        count = int(np.ceil((length - side) / (.78 * side))) + 1
        return np.rint(np.linspace(0, length - side, count)).astype(int).tolist()

    for y in starts(h):
        for x in starts(w):
            if (x, y, min(w, x + side), min(h, y + side)) != (0, 0, w, h):
                yield page.crop((x, y, min(w, x + side), min(h, y + side))), x, y


def predicciones(session, rgb):
    width, height = rgb.size
    inputs = np.asarray(rgb.resize((640, 640), Image.Resampling.BILINEAR), dtype=np.float32)
    tensor = np.ascontiguousarray(inputs.transpose(2, 0, 1)[None] / 255)
    sizes = np.array([[width, height]], dtype=np.int64)
    with _LOCK:
        labels, boxes, scores = session.run(None, {"images": tensor, "orig_target_sizes": sizes})
    return zip(labels[0], boxes[0], scores[0])


def _inventario_bloques(rgb, gray, path, session):
    stat = path.stat()
    signature = f"bloques-v1/{rgb.size}/{path.resolve()}/{stat.st_size}/{stat.st_mtime_ns}"
    key = sha256(signature.encode())
    key.update(rgb.tobytes())
    cache = Path(__file__).resolve().parents[1] / "work" / "cache_revision_bloques"
    dest = cache / (key.hexdigest() + ".json")
    if dest.is_file():
        try:
            return json.loads(dest.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass

    width, height = rgb.size
    candidates = []
    for view, x, y in vistas(rgb):
        for label, box, score in predicciones(session, view):
            if label not in (1, 2) or score < .60:
                continue
            l, t, r, b = np.rint(box).astype(int)
            l, r = np.clip([l, r], 0, view.width)
            t, b = np.clip([t, b], 0, view.height)
            if view is not rgb and (
                (x and l < 3)
                or (y and t < 3)
                or (x + view.width < width and r > view.width - 3)
                or (y + view.height < height and b > view.height - 3)
            ):
                continue
            candidates.append((float(score), int(label), int(l + x), int(t + y), int(r + x), int(b + y)))

    inventory = []
    for score, label, left, top, right, bottom in sorted(candidates, reverse=True):
        region = gray[top:bottom, left:right]
        if region.size < 16:
            continue
        area = region.size
        duplicate = False
        for entry in inventory:
            if entry["clase"] != label:
                continue
            l, t, r, b = entry["caja"]
            intersection = max(0, min(right, r) - max(left, l)) * max(0, min(bottom, b) - max(top, t))
            if intersection >= .65 * (area + (r - l) * (b - t) - intersection):
                duplicate = True
                break
        if not duplicate:
            inventory.append(dict(clase=label, caja=[left, top, right, bottom], confianza=round(score, 3)))

    try:
        cache.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile("w", encoding="utf-8", dir=cache, delete=False) as tmp:
            json.dump(inventory, tmp, ensure_ascii=False)
        Path(tmp.name).replace(dest)
    except OSError:
        pass
    return inventory


def revisar_bloques(image, covered, ignorar=None):
    loaded = detector()
    if loaded is None:
        return {"disponible": False}
    path, session = loaded
    rgb = image.convert("RGB")
    gray = np.asarray(rgb.convert("L"))
    inventory = _inventario_bloques(rgb, gray, path, session)
    notes = []
    sfx_protegidos = []
    for record in inventory:
        left, top, right, bottom = record["caja"]
        region = gray[top:bottom, left:right]
        if region.size < 16:
            continue
        dark = region < 145
        ink = dark if np.median(region) > 160 else region > 180
        if ink.sum() < 5:
            continue
        missing = ink & ~covered[top:bottom, left:right]
        # Una letra corta o furigana puede ocupar menos del 12 % del bloque.
        # Exigir un componente evita alertas por píxeles aislados de compresión.
        _, _, stats, _ = cv2.connectedComponentsWithStats(np.uint8(missing), 8)
        largest = stats[1:, cv2.CC_STAT_AREA].max(initial=0)
        if missing.sum() >= 5 and (missing.sum() / ink.sum() > .12 or largest >= 16):
            item = dict(record, fraccion_sin_cubrir=round(float(missing.sum() / ink.sum()), 3))
            if ignorar is not None and np.count_nonzero(missing & ignorar[top:bottom, left:right]) >= .75 * missing.sum():
                sfx_protegidos.append(item)
            else:
                notes.append(item)
    out = {"disponible": True, "bloques": inventory, "revisar": notes}
    if sfx_protegidos:
        out["sfx_protegidos"] = sfx_protegidos
    return out
