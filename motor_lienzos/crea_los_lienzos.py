"""Renderiza páginas y las entrega a Photoshop a medida que estén listas."""
import argparse
import json
import os
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from tempfile import mkdtemp
from time import monotonic, sleep

import cv2
import numpy as np
from PIL import Image

from aprendizaje import MODELO, aplicar, cargar
from lienzos import IMAGE_TYPES, NON_TEXT_ROLES, flat_black_dialogue, grow, polygon_mask, render, segment_text

MIN_PHOTOSHOP_MAJOR = 26  # Photoshop 2025
DEFAULT_FEATHER_PX = 4
MASKS_READY = "lienzos_listos"
CLEANING_MASKS = ("pincel_blanco.png", "relleno_exterior.png", "mascara_globos.png", "mascara_texto.png")


def atomic_write(path, value):
    pending = path.with_suffix(".tmp")
    pending.write_text(value, encoding="utf-8")
    pending.replace(path)


def photoshop_exe(explicit):
    import psutil
    import win32api

    running = set()
    for process in psutil.process_iter(["name", "exe"]):
        if (process.info["name"] or "").casefold() == "photoshop.exe" and process.info["exe"]:
            running.add(Path(process.info["exe"]).resolve())

    def compatible_version(path):
        if path.name.casefold() != "photoshop.exe" or not path.is_file():
            return None
        try:
            version = win32api.GetFileVersionInfo(str(path), "\\")
        except win32api.error:
            return None
        high, low = version["FileVersionMS"], version["FileVersionLS"]
        number = (high >> 16, high & 0xFFFF, low >> 16, low & 0xFFFF)
        return number if number[0] >= MIN_PHOTOSHOP_MAJOR else None

    candidate = explicit or os.environ.get("PHOTOSHOP_EXE") or os.environ.get("PHOTOSHOP_2025_EXE")
    if candidate:
        path = Path(candidate).resolve()
        if compatible_version(path) is None:
            raise ValueError(f"La ruta debe apuntar a Photoshop 2025 o posterior (versión 26.x en adelante): {path}")
        return path, path in running

    def newest(paths):
        versions = [(version, path) for path in paths if (version := compatible_version(path)) is not None]
        return max(versions, default=(None, None))[1]

    active = newest(running)
    if active is not None:
        return active, True
    adobe = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Adobe"
    installed = newest(path for path in adobe.glob("Adobe Photoshop*/Photoshop.exe")
                       if "beta" not in path.parent.name.casefold())
    if installed is not None:
        return installed.resolve(), False
    raise ValueError("Indica la ruta de Photoshop 2025 o posterior con --photoshop o PHOTOSHOP_EXE.")


def start_photoshop(exe, script, already_running):
    startup = subprocess.STARTUPINFO()
    startup.lpDesktop = r"WinSta0\Default"
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = 4 if already_running else 7  # Sin activación, minimizado solo para un inicio nuevo.
    return subprocess.Popen([str(exe), "-r", str(script)], startupinfo=startup)


def split_masks(folder, regions, fills=None):
    fills = fills or {}
    with Image.open(folder / "mascara_texto.png") as text_png:
        text = np.asarray(text_png.getchannel("A")) > 0
    with Image.open(folder / "mascara_globos.png") as balloon_png:
        balloon = np.asarray(balloon_png.getchannel("A")) > 0
    if text.shape != balloon.shape:
        raise ValueError("Las máscaras no tienen las mismas dimensiones.")
    white = np.zeros(text.shape, dtype=bool)
    black = np.zeros_like(white)
    exterior = np.zeros_like(white)
    group = folder / "genfill_por_texto"
    group.mkdir()
    remaining = text.copy()
    index = []
    for key, x, y, crop, own_balloon, generative in sorted(regions, key=lambda r: (r[0] == "acabado/blanco", not r[-1], r[0] not in fills)):
        height, width = crop.shape
        area = np.s_[y:y + height, x:x + width]
        editable = crop & remaining[area]
        if key in fills:
            target = black if fills[key] == "negro" else white
            target[area] |= (editable & own_balloon) if (own_balloon is not None and fills[key] == "blanco") else editable
            remaining[area] &= ~editable
            continue
        inside = False if generative or own_balloon is None else own_balloon
        white[area] |= editable & inside
        remaining[area] &= ~editable
        selection = editable if generative else editable & ~inside
        if not selection.any():
            continue
        mask = np.zeros(text.shape, dtype=np.uint8)
        mask[area] = selection.astype(np.uint8) * 255
        exterior[area] |= selection
        number = len(index) + 1
        name = f"texto_{number:04}.png"
        Image.fromarray(mask).save(group / name, compress_level=4)
        entry = dict(numero=number, id_texto=key, mascara=name)
        if generative:
            entry["conservar_fondo"] = True
        index.append(entry)
    if remaining.any():
        raise RuntimeError("La suma de regiones no coincide con la máscara de texto.")
    if black.any():
        Image.fromarray(black.astype(np.uint8) * 255).save(folder / "pincel_negro.png")
    for mask, name in ((white, "pincel_blanco.png"), (exterior, "relleno_exterior.png")):
        Image.fromarray(mask.astype(np.uint8) * 255).save(folder / name, compress_level=4)
    (group / "indice.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    return white.any(), index


def read_binary_mask(path):
    with Image.open(path) as image:
        channel = image.getchannel("A") if "A" in image.getbands() else image.convert("L")
        return np.asarray(channel) != 0


def build_generation_masks(group, index, balloons, text, radius):
    """Keep the text solid and taper outward over the illustration."""
    if not radius:
        return
    for item in index:
        filename = item["mascara"]
        core = read_binary_mask(group / filename)
        x, y, width, height = cv2.boundingRect(np.uint8(core))
        if not width:
            raise ValueError(f"Selección exterior vacía: {filename}")
        area = np.s_[max(0, y - radius):y + height + radius,
                     max(0, x - radius):x + width + radius]
        ink = core[area]
        distance = cv2.distanceTransform(np.uint8(~ink), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
        t = np.clip(1 - distance / (radius + 1), 0, 1)
        taper = np.rint(255 * t * t * (3 - 2 * t)).astype(np.uint8)
        protected = text[area].copy()
        if not item.get("conservar_fondo"):
            protected |= balloons[area]
        taper[protected & ~ink] = 0
        alpha = np.zeros(core.shape, dtype=np.uint8)
        alpha[area] = taper
        Image.fromarray(alpha).save(group / ("difuminado_" + filename), compress_level=4)
        Image.fromarray(np.uint8(alpha > 0) * 255).save(group / ("contexto_" + filename), compress_level=4)


@contextmanager
def lock_lienzos(folder):
    """Serializa la publicación y la lectura del lote de una página."""
    with (folder / ".publicacion.lock").open("a+b") as handle:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def prepare_cached(job):
    source = job["cached"]
    if (source / ".publicacion.lock").is_file():
        with lock_lienzos(source):
            return _prepare_cached(job)
    return _prepare_cached(job)


def _prepare_cached(job):
    """Stage a previously generated batch or a copy extracted from its ZIP."""
    source = job["cached"]
    marker = source / MASKS_READY
    if marker.is_file():
        folder = marker.read_text(encoding="utf-8").strip()
        if not folder.startswith("cola_ps_") or Path(folder).name != folder or ":" in folder:
            raise ValueError(f"Publicación de lienzos inválida: {marker}")
        source = source / folder
        index_path = source / "indice.json"
    else:
        stable = source / "genfill_por_texto" / "indice.json"
        indices = [stable] if stable.is_file() else sorted(source.glob("*/indice.json"))
        if len(indices) != 1:
            raise ValueError(f"{source}: se requiere un único índice de relleno por texto.")
        index_path = indices[0]
    index = json.loads(index_path.read_text(encoding="utf-8-sig"))
    with Image.open(job["image"]) as image:
        shape = (image.height, image.width)
    white, exterior, balloons, text = (read_binary_mask(source / name) for name in CLEANING_MASKS)
    if any(mask.shape != shape for mask in (white, exterior, balloons, text)):
        raise ValueError(f"{source}: las máscaras no coinciden con el tamaño de la página.")
    black_path = source / "pincel_negro.png"
    black = read_binary_mask(black_path) if black_path.is_file() else np.zeros_like(white)
    if (black.shape != shape or (black & (white | exterior)).any() or
            (white & exterior).any() or not np.array_equal(white | black | exterior, text)):
        raise ValueError(f"{source}: las máscaras de blanco y exterior no coinciden con el texto.")
    if not isinstance(index, list):
        raise ValueError(f"{source}: el índice de relleno por texto debe ser una lista.")
    combined = np.zeros(shape, dtype=bool)
    target = job["exterior_dir"]
    target.mkdir(parents=True)
    for number, item in enumerate(index, 1):
        filename = f"texto_{number:04}.png"
        if item["numero"] != number or item["mascara"] != filename:
            raise ValueError(f"{source}: numeración inválida en el índice.")
        path = index_path.parent / filename
        region = read_binary_mask(path)
        if region.shape != shape or not region.any() or (combined & region).any():
            raise ValueError(f"{path}: selección inválida o superpuesta.")
        combined |= region
        shutil.copyfile(path, target / filename)
    if not np.array_equal(combined, exterior):
        raise ValueError(f"{source}: las selecciones individuales no coinciden con la máscara exterior.")
    shutil.copyfile(index_path, target / "indice.json")
    shutil.copyfile(source / "pincel_blanco.png", job["white"])
    if black.any():
        shutil.copyfile(black_path, job["white"].with_name("pincel_negro.png"))
    protected_path = source / "zonas_protegidas.png"
    protected = read_binary_mask(protected_path) if protected_path.is_file() else np.zeros_like(text)
    if protected.shape != shape:
        raise ValueError(f"{protected_path}: dimensiones incorrectas.")
    build_generation_masks(target, index, balloons, text | protected, job["feather"])
    atomic_write(job["ready"], f"{int(white.any())},{len(index)}")
    return {"blanco": bool(white.any()), "textos_generativos": len(index),
            "mascaras_por_texto": str(index_path.parent), "lienzos_reutilizados": str(source)}


def fondo_blanco_exterior(gray, rgb, zona):
    """Usa el fondo pegado al trazo, con evidencia suficiente para aplicar blanco."""
    mask = segment_text(gray, rgb, zona)
    x, y, w, h = cv2.boundingRect(mask)
    if not w:
        return False
    roi = np.s_[max(0, y - 6):y + h + 6, max(0, x - 6):x + w + 6]
    core = mask[roi]
    ring = (grow(core, 6) > 0) & (grow(core, 2) == 0)
    pixels = rgb[roi][ring]
    if len(pixels) < 24:
        return False
    white = (pixels.min(axis=1) >= 231) & (np.ptp(pixels, axis=1) <= 15)
    return float(white.mean()) >= .94


def escoger_fondo_blanco(gray, rgb, profile):
    fondos = {b["id"]: b.get("fondo") for b in profile.get("balloons", [])}
    decisiones = []
    for zona in profile.get("text", []):
        if (zona.get("limpieza") not in (None, "blanco") or zona.get("role") in NON_TEXT_ROLES
                or zona.get("role") == "sfx" and not zona.get("balloon")):
            continue
        enlace = zona.get("balloon")
        es_fondo_blanco = fondo_blanco_exterior(gray, rgb, zona)
        if fondos.get(enlace) in {"tramado", "transparente"} or not es_fondo_blanco:
            zona["limpieza"] = "generativa"
            decisiones.append({"id": zona["id"], "limpieza": "generativa",
                               "motivo": "el blanco cubriría un fondo no uniforme o con dibujo"})
    return decisiones


def prepare(job):
    work = job["white"].parent
    regions = []
    profile_path = job["profile"]
    profile = json.loads(profile_path.read_text(encoding="utf-8-sig"))
    decisions = []
    backgrounds = {b["id"]: b.get("fondo") for b in profile.get("balloons", [])}
    with Image.open(job["image"]) as image:
        gray = np.asarray(image.convert("L"))
        rgb = np.asarray(image.convert("RGB"))
        for zone in profile.get("text", []):
            if (zone.get("balloon") in backgrounds and not backgrounds[zone["balloon"]]
                    and not zone.get("limpieza") and zone.get("role") not in {"sfx", "decoracion", "vacio", "respiracion"}
                    and flat_black_dialogue(gray, rgb, zone)):
                zone["limpieza"] = "negro"
                decisions.append({"id": zone.get("id"), "limpieza": "negro"})
            elif backgrounds.get(zone.get("balloon")) in {"transparente", "tramado"}:
                zone["limpieza"] = "generativa"
                decisions.append({"id": zone.get("id"), "limpieza": "generativa", "motivo": "globo transparente o tramado"})
        if job.get("estilos"):
            decisions.extend(aplicar(image, profile, job["estilos"]))
        decisions.extend(escoger_fondo_blanco(gray, rgb, profile))
    if decisions or job.get("estilos"):
        work.mkdir(parents=True, exist_ok=True)
        profile_path = work / "perfil_aplicado.json"
        profile_path.write_text(json.dumps(profile, ensure_ascii=False), encoding="utf-8")
    textured_balloons = {zone["id"] for zone in profile.get("balloons", [])
                        if zone.get("fondo") in {"transparente", "tramado"}}
    generative = {zone.get("id") for zone in profile.get("text", [])
                  if zone.get("balloon") in textured_balloons or zone.get("limpieza") == "generativa"}
    if None in generative:
        raise ValueError("Las regiones de relleno generativo necesitan un ID de texto.")

    def collect(key, mask, balloon):
        if not mask.any():
            return
        x, y, width, height = cv2.boundingRect(mask)
        roi = np.s_[y:y + height, x:x + width]
        regions.append((key or f"region_{len(regions) + 1}", x, y, mask[roi] > 0,
                        None if balloon is None else balloon[roi] > 0, key in generative))

    result = render(job["image"], profile_path, work, on_text_mask=collect,
                    preserve_balloon_overflow=True)
    backgrounds = {b["id"]: b.get("fondo") for b in profile.get("balloons", [])}
    fills = {z["id"]: z["limpieza"] for z in profile.get("text", [])
             if z.get("limpieza") in {"negro", "blanco"} and z["id"] not in generative}
    for z in profile.get("text", []):
        if backgrounds.get(z.get("balloon")) == "negro":
            fills[z["id"]] = "negro"
        elif backgrounds.get(z.get("balloon")) in {"transparente", "tramado"}:
            fills.pop(z.get("id"), None)
    fills["acabado/blanco"] = "blanco"
    zonas_editables = {z.get("id") for z in profile.get("text", [])
                      if z.get("role") not in NON_TEXT_ROLES and (z.get("role") != "sfx" or z.get("balloon"))}
    sin_trazos = sorted(z for z in result["regiones_sin_trazos"]
                       if isinstance(z, str) and z in zonas_editables)
    if sin_trazos:
        raise ValueError("Zonas editables sin trazos detectados; coteja la RAW: " + ", ".join(sin_trazos))
    white, index = split_masks(work, regions, fills)
    generados = {entry["id_texto"] for entry in index}
    sin_redibujo = sorted({key for key, _, _, _, _, necesita_redibujo in regions
                          if necesita_redibujo and fills.get(key) != "negro" and key not in generados})
    if sin_redibujo:
        raise ValueError("Zonas marcadas para redibujo sin máscara propia: " + ", ".join(sin_redibujo))
    balloons = read_binary_mask(work / "mascara_globos.png")
    text = read_binary_mask(work / "mascara_texto.png")
    from revision_bloques import revisar_bloques
    protected_mask = np.zeros_like(text)
    for z in profile.get("text", []):
        if (z.get("role") in NON_TEXT_ROLES | {"sfx"} and z.get("balloon") is None
                and len(z.get("polygon", [])) >= 3):
            protected_mask |= polygon_mask(text.shape, z["polygon"]) > 0
    with Image.open(job["image"]) as original:
        review = revisar_bloques(original, text, ignorar=protected_mask if protected_mask.any() else None)
    result["revision_bloques"] = review
    if protected_mask.any():
        Image.fromarray(protected_mask.astype(np.uint8) * 255).save(work / "zonas_protegidas.png", compress_level=4)
    build_generation_masks(work / "genfill_por_texto", index, balloons, text | protected_mask,
                           job.get("feather", DEFAULT_FEATHER_PX))
    job["masks"].mkdir(parents=True, exist_ok=True)
    destino = job["masks"].resolve()
    target = destino / job["ready"].parent.parent.name
    with lock_lienzos(destino):
        # Conserva la versión anterior hasta publicar la nueva completa.
        for image in work.glob("*.png"):
            output = destino / image.name
            temp = output.with_suffix("." + target.name + ".tmp")
            shutil.copyfile(image, temp)
            temp.replace(output)
        shutil.copytree(work / "genfill_por_texto", target)
        for name in CLEANING_MASKS + ("pincel_negro.png", "zonas_protegidas.png"):
            if (work / name).is_file():
                shutil.copyfile(work / name, target / name)
            else:
                (destino / name).unlink(missing_ok=True)
        atomic_write(destino / MASKS_READY, target.name)
        for version in destino.glob("cola_ps_*"):
            if (version != target and version.is_dir() and not version.is_symlink()
                    and version.resolve().parent == destino and (version / "indice.json").is_file()):
                try:
                    shutil.rmtree(version)
                except OSError as error:
                    print(f"No se pudo retirar la versión anterior {version}: {error}", flush=True)
    if job.get("input"):
        atomic_write(job["ready"], f"{int(white)},{len(index)}")
    return result | {"blanco": bool(white), "textos_generativos": len(index),
                     "mascaras_por_texto": str(target), "clasificacion_aprendida": decisions}


def read_status(path):
    if not path.is_file():
        return None
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    if not lines or lines[0] not in {"completo", "parcial", "error", "omitido"}:
        return None
    return lines[0], "\n".join(lines[1:])


def queue_config(root, jobs, args):
    config = dict(
        action=args.accion, actionSet=args.grupo, whiteOnly=args.solo_blanco,
        inPageOrder=bool(args.esperar_perfiles or args.esperar_lienzos is not None),
        minPhotoshopMajor=MIN_PHOTOSHOP_MAJOR,
        started=str(root / "photoshop_iniciado"), finished=str(root / "photoshop_finalizado"),
        cancel=str(root / "cancelar"), saving=str(root / "guardando"),
        pages=[{name: str(j[name]) for name in ("input", "input_ready", "white", "exterior_dir",
                                               "progress", "ready", "status", "out", "partial")}
               for j in jobs],
    )
    template = Path(__file__).with_name("cola_photoshop.jsx").read_text(encoding="utf-8")
    script = root / "cola.jsx"
    script.write_text("#target photoshop\nvar config = " + json.dumps(config, ensure_ascii=True) + ";\n" + template,
                      encoding="utf-8")
    return script


def pipeline(args):
    if args.entrada.is_file():
        images = [args.entrada.resolve()]
        if args.perfiles.is_file():
            profiles = [args.perfiles.resolve()]
        else:
            profiles = [args.perfiles.resolve() / (images[0].stem + ".json")]
    else:
        images = sorted(p.resolve() for p in args.entrada.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_TYPES)
        profiles = [args.perfiles.resolve() / (p.stem + ".json") for p in images]
    if not images or len({p.stem.casefold() for p in images}) != len(images):
        raise ValueError("La entrada debe contener imágenes con nombres distintos.")

    model_path = getattr(args, "modelo_estilos", None)
    estilos = {}
    if not args.usar_lienzos and not getattr(args, "sin_aprendizaje", False):
        if model_path is not None or MODELO.is_file():
            estilos = cargar(model_path or MODELO)["modelos"]
    dest = args.salida.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    trabajo = getattr(args, "trabajo", None) or dest
    trabajo.mkdir(parents=True, exist_ok=True)
    trabajo = trabajo.resolve()
    colas_previas = [p for p in trabajo.glob("cola_ps_*")
                     if p.is_dir() and not p.is_symlink() and p.resolve().parent == trabajo
                     and (p / "informe.json").is_file()] if getattr(args, "trabajo", None) else []
    root = Path(mkdtemp(prefix="cola_ps_", dir=trabajo)).resolve()
    lienzos_salida = getattr(args, "lienzos_salida", None) or (dest / "lienzos")
    cache = args.perfiles.resolve()
    if args.usar_lienzos and (cache / "lienzos").is_dir():
        cache /= "lienzos"
    jobs = []
    report = {}
    for index, (image, profile) in enumerate(zip(images, profiles), 1):
        stage = root / str(index)
        stage.mkdir()
        progress = stage / "progreso"
        progress.mkdir()
        local_masks = stage / "lienzos"
        masks = lienzos_salida / image.stem
        final = dest / (image.stem + ".psd")
        parciales = root if getattr(args, "trabajo", None) and not args.solo_blanco else dest
        pending = parciales / (image.stem + ("_blanco.psd" if args.solo_blanco else "_pendiente_genfill.psd"))
        if args.reanudar and final.is_file():
            with final.open("rb") as psd:
                if psd.read(4) != b"8BPS":
                    raise ValueError(f"El PSD existente no es válido: {final}")
            report[image.name] = dict(estado="completo", psd=str(final), reutilizado=True)
            continue
        if args.reanudar and pending.exists():
            pending = root / pending.name
        if not args.solo_mascaras and (final.exists() or pending.exists()):
            raise ValueError(f"Ya hay un PSD para {image.name}. Elige otra carpeta de salida.")
        cached = cache / image.stem
        if len(images) == 1 and (cache / "pincel_blanco.png").is_file():
            cached = cache
        jobs.append(dict(image=image,profile=profile,masks=masks,final=final,pending=pending,
                         cached=cached,feather=args.difuminado_exterior,estilos=estilos,
                         input=None if args.solo_mascaras else stage / image.name,
                         input_ready=stage/"entrada_lista",
                         white=local_masks/"pincel_blanco.png",exterior_dir=local_masks/"genfill_por_texto",
                         progress=progress,ready=stage/"listo",status=stage/"estado",
                         out=final,partial=pending))

    if not jobs:
        atomic_write(root / "informe.json", json.dumps(report, ensure_ascii=False, indent=2))
        print(f"Todos los PSD ya están guardados. Informe: {root / 'informe.json'}", flush=True)
        return 0

    saving = root / "guardando"
    finished = root / "photoshop_finalizado"
    warning = None
    if not args.solo_mascaras:
        from aviso_guardado_ps import SaveWarning

        exe, already_running = photoshop_exe(args.photoshop)
        warning = SaveWarning(exe)
        launch = start_photoshop(exe, queue_config(root, jobs, args), already_running)
        state = "Reutilizando la instalación abierta" if already_running else "Iniciando la instalación minimizada"
        print(f"{state} de Photoshop ({exe.parent.name}).", flush=True)
        if args.esperar_lienzos is not None:
            print(f"Esperando lienzos en {cache}", flush=True)
        try:
            for job in jobs:
                shutil.copyfile(job["image"], job["input"])
                atomic_write(job["input_ready"], "1")
        except OSError:
            atomic_write(root / "cancelar", "1")
            raise

    waiting = {j["image"].name: j for j in jobs}
    active = {}
    ready_ps = {}
    seen_progress = set()
    profile_deadline = monotonic() + args.esperar_perfiles
    mask_deadline = (monotonic() + args.esperar_lienzos
                     if args.esperar_lienzos else float("inf"))
    started = False
    all_reported = False
    last_signal = monotonic()
    threads = cv2.getNumThreads()
    try:
        cv2.setNumThreads(1)
        with ThreadPoolExecutor(max_workers=args.trabajadores) as pool:
            while waiting or active or ready_ps or (warning and not finished.exists()):
                now = monotonic()
                if warning and finished.is_file():
                    final_state = finished.read_text(encoding="utf-8-sig").strip()
                    if final_state.startswith("error"):
                        raise RuntimeError(final_state)
                for name, job in list(waiting.items()):
                    state = read_status(job["status"])
                    if state is not None and state[0] == "error":
                        report[name] = dict(estado="error", mensaje=state[1])
                    elif args.esperar_lienzos is not None:
                        if (job["cached"] / MASKS_READY).is_file():
                            active[name] = (job, pool.submit(prepare_cached, job))
                        elif now >= mask_deadline:
                            report[name] = dict(estado="error", mensaje="Venció la espera de los lienzos.")
                            atomic_write(job["ready"], "omitir")
                        else:
                            continue
                    elif args.usar_lienzos:
                        active[name] = (job, pool.submit(prepare_cached, job))
                    elif job["profile"].is_file():
                        active[name] = (job, pool.submit(prepare, job))
                    elif now >= profile_deadline:
                        report[name] = dict(estado="error",mensaje=f"Falta el perfil {job['profile'].name}")
                        if not args.solo_mascaras:
                            atomic_write(job["ready"], "omitir")
                    else:
                        continue
                    del waiting[name]

                for name, (job, future) in list(active.items()):
                    if not future.done():
                        continue
                    del active[name]
                    try:
                        report[name] = {"estado": "mascaras listas"} | future.result()
                        if not args.solo_mascaras:
                            ready_ps[name] = job
                        last_signal = now
                    except (OSError, ValueError, KeyError, TypeError, RuntimeError, cv2.error) as error:
                        report[name] = dict(estado="error",mensaje=str(error))
                        if not args.solo_mascaras:
                            atomic_write(job["ready"], "omitir")

                if not args.solo_mascaras and not started and (root/"photoshop_iniciado").exists():
                    started = True
                    last_signal = now
                    version = (root / "photoshop_iniciado").read_text(encoding="utf-8-sig").strip()
                    print(f"Photoshop {version} listo para recibir páginas.", flush=True)
                if warning and saving.is_file():
                    warning.poll()
                for name, job in list(ready_ps.items()):
                    for step in job["progress"].glob("texto_*"):
                        if step not in seen_progress and step.suffix != ".tmp":
                            seen_progress.add(step)
                            last_signal = now
                            print(f"{name}: relleno {step.name}", flush=True)
                    state = read_status(job["status"])
                    if state is None:
                        continue
                    status, detail = state
                    report[name].update(estado=status,mensaje=detail)
                    if status in {"completo", "parcial"}:
                        target = job["out"] if status == "completo" else job["partial"]
                        try:
                            with target.open("rb") as psd:
                                if psd.read(4) != b"8BPS":
                                    raise ValueError("Photoshop no produjo un PSD válido.")
                            report[name]["psd"] = str(target)
                        except (OSError, ValueError) as error:
                            report[name].update(estado="error", mensaje=str(error))
                    print(f"{name}: {report[name]['estado']}", flush=True)
                    last_signal = now
                    del ready_ps[name]

                if args.esperar_perfiles or args.esperar_lienzos is not None:
                    next_name = next((j["image"].name for j in jobs
                                      if j["image"].name in waiting or j["image"].name in active
                                      or j["image"].name in ready_ps), None)
                    can_process = next_name is None or next_name in ready_ps
                else:
                    can_process = bool(ready_ps) or not (waiting or active)
                await_photoshop = warning and not finished.exists() and (not started or can_process)
                if await_photoshop and now-last_signal > args.timeout_photoshop:
                    explanation = "Photoshop no confirmó el inicio." if not started else "Photoshop no confirmó el resultado."
                    if not started and launch.poll() not in (None, 0):
                        explanation += f" El ejecutable terminó con código {launch.returncode}."
                    for name in ready_ps:
                        report[name].update(estado="error", mensaje=explanation)
                    raise RuntimeError(explanation)
                if waiting or active or ready_ps or (warning and not finished.exists()):
                    sleep(.12)
        all_reported = True
    finally:
        cv2.setNumThreads(threads)
        if not args.solo_mascaras and not all_reported and not (root/"photoshop_finalizado").is_file():
            atomic_write(root/"cancelar", "1")
        atomic_write(root/"informe.json", json.dumps(report,ensure_ascii=False,indent=2))
        if args.solo_mascaras or all_reported:
            for job in jobs:
                staging = job["white"].parent.resolve()
                try:
                    if staging.is_relative_to(root) and staging.is_dir():
                        shutil.rmtree(staging)
                    if job["input"] is not None and all_reported and report[job["image"].name]["estado"] == "completo":
                        job["input"].unlink(missing_ok=True)
                        if not args.solo_blanco:
                            for cola_anterior in colas_previas:
                                (cola_anterior / f"{job['image'].stem}_pendiente_genfill.psd").unlink(missing_ok=True)
                except OSError as error:
                    print(f"Quedó un archivo temporal en {root}: {error}", flush=True)
        print(f"Informe: {root/'informe.json'}", flush=True)

    failed = [k for k,v in report.items() if v["estado"] in {"error", "parcial"}]
    return 1 if failed and not args.solo_blanco else int(any(v["estado"]=="error" for v in report.values()))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("entrada",type=Path)
    cli.add_argument("perfiles",type=Path)
    cli.add_argument("-o","--salida",type=Path,default=Path("salida_photoshop"))
    cli.add_argument("--trabajo", type=Path, help="Carpeta de colas, informes y PSD parciales de recuperación.")
    cli.add_argument("--lienzos-salida", type=Path, help="Destino único de las máscaras publicadas.")
    cli.add_argument("--photoshop", type=Path, help="Ruta a Photoshop.exe de Photoshop 2025 o posterior.")
    cli.add_argument("--accion",default="GenFillAuto")
    cli.add_argument("--grupo",default="MangaAuto")
    cli.add_argument("--trabajadores",type=int,default=min(4,os.cpu_count() or 1))
    learning = cli.add_mutually_exclusive_group()
    learning.add_argument("--modelo-estilos", type=Path, help="Estado de aprendizaje de otro lote o serie.")
    learning.add_argument("--sin-aprendizaje", action="store_true", help="Usa solo las reglas explícitas del perfil.")
    cli.add_argument("--esperar-perfiles",type=int,default=0,metavar="SEGUNDOS")
    cli.add_argument("--timeout-photoshop",type=int,default=240,metavar="SEGUNDOS")
    cli.add_argument("--usar-lienzos", action="store_true",
                     help="El segundo argumento contiene las máscaras ya generadas por página.")
    cli.add_argument("--esperar-lienzos", nargs="?", const=0, type=int, metavar="SEGUNDOS",
                     help="Espera la publicación de los lienzos por página. Sin segundos, espera hasta Ctrl+C.")
    cli.add_argument("--difuminado-exterior", type=int, default=DEFAULT_FEATHER_PX, metavar="PX",
                     help="Ancho del borde suave de GenFill (0 desactiva el suavizado).")
    cli.add_argument("--reanudar", action="store_true",
                     help="Continúa el lote conservando los PSD completos existentes.")
    mode=cli.add_mutually_exclusive_group()
    mode.add_argument("--solo-blanco",action="store_true")
    mode.add_argument("--solo-mascaras",action="store_true")
    args=cli.parse_args()
    if args.esperar_lienzos is not None:
        if args.esperar_lienzos < 0 or args.solo_mascaras or args.esperar_perfiles:
            cli.error("--esperar-lienzos requiere el modo de limpieza y una espera válida.")
        args.usar_lienzos = True
    if args.trabajadores<1 or args.esperar_perfiles<0 or args.timeout_photoshop<1:
        cli.error("Los tiempos o trabajadores son inválidos.")
    if not 0 <= args.difuminado_exterior <= 32:
        cli.error("El difuminado exterior debe estar entre 0 y 32 px.")
    if args.solo_mascaras and (args.usar_lienzos or args.reanudar):
        cli.error("--usar-lienzos y --reanudar requieren un modo de limpieza.")
    try:
        return pipeline(args)
    except (OSError, ValueError, RuntimeError) as error:
        cli.exit(2,f"Error: {error}\n")
if __name__=="__main__":
    raise SystemExit(main())
