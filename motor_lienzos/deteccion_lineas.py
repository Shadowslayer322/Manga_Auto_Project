"""Líneas de texto localizadas directamente en una RAW, con coordenadas originales."""
from functools import lru_cache
from hashlib import sha256
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
import threading

import cv2
import numpy as np
from PIL import Image

_DNN_LOCK = threading.Lock()


@lru_cache(maxsize=2)
def red(path):
    return cv2.dnn.readNetFromONNX(str(path))


def detectar_lineas(page):
    path = Path(os.environ.get("MANGAIA_MODELO_LINEAS", r"C:\Manga_Auto_Project\models\comic-text-detector.onnx"))
    if not path.is_file():
        return None, None
    stat = path.stat()
    # Las coordenadas y el mapa dependen del contenido, las dimensiones y los pesos.
    signature = f"lineas-v1/{page.size}/{path.resolve()}/{stat.st_size}/{stat.st_mtime_ns}"
    key = sha256(signature.encode())
    key.update(page.tobytes())
    cache = Path(__file__).resolve().parents[1] / "work" / "cache_deteccion_lineas"
    dest = cache / (key.hexdigest() + ".npz")
    if dest.is_file():
        try:
            with np.load(dest, allow_pickle=False) as saved:
                return saved["lineas"].tolist(), saved["tinta"]
        except (KeyError, OSError, ValueError):
            pass
    w, h = page.size
    scale = 1024 / max(w, h)
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    data = np.zeros((1024, 1024, 3), np.uint8)
    data[:nh, :nw] = np.asarray(page.resize((nw, nh), Image.Resampling.BILINEAR))
    tensor = np.ascontiguousarray(data.transpose(2, 0, 1)[None], dtype=np.float32) / 255
    with _DNN_LOCK:
        prev_threads = cv2.getNumThreads()
        try:
            cv2.setNumThreads(max(prev_threads, os.cpu_count() or 8))
            model = red(path)
            model.setInput(tensor)
            names = model.getUnconnectedOutLayersNames()
            outputs = dict(zip(names, model.forward(names)))
        finally:
            cv2.setNumThreads(prev_threads)
    prob = outputs["det"][0, 0, :nh, :nw]
    ink = np.uint8(outputs["seg"][0, 0, :nh, :nw] > .5) * 255
    contours, _ = cv2.findContours(np.uint8(prob > .45), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    lines = []
    for contour in contours:
        if cv2.contourArea(contour) < 9:
            continue
        x, y, width, height = cv2.boundingRect(contour)
        # El mapa describe el centro de la línea. Incluir los extremos al ampliar la caja.
        pad = max(1, round(min(width, height) * .4))
        box = [max(0, (x - pad) * w // nw), max(0, (y - pad) * h // nh),
               min(w, int(np.ceil((x + width + pad) * w / nw))), min(h, int(np.ceil((y + height + pad) * h / nh)))]
        lines.append(box)
    lines.sort(key=lambda b: (b[1], -b[2]))
    try:
        cache.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=cache, delete=False) as tmp:
            np.savez_compressed(tmp, lineas=np.asarray(lines, dtype=np.int32).reshape(-1, 4), tinta=ink)
        Path(tmp.name).replace(dest)
    except OSError:
        pass
    return lines, ink
