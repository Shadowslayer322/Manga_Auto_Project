"""Prepara vistas de revisión y combina decisiones breves con propuestas locales."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from lienzos import IMAGE_TYPES


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def compose(profile, decision):
    candidates = {b["id"]: b for b in profile.get("balloons", [])}
    accepted = decision.get("aceptar", [])
    omitted = decision.get("omitir", [])
    choices = accepted + omitted
    if len(set(choices)) != len(choices):
        raise ValueError("Hay IDs duplicados o presentes tanto en aceptar como en omitir.")
    if set(choices) != candidates.keys():
        missing = candidates.keys() - set(choices)
        unknown = set(choices) - candidates.keys()
        raise ValueError(f"Clasifica todos los candidatos. Pendientes: {sorted(missing)}. Desconocidos: {sorted(unknown)}.")
    edits = decision.get("ajustes", {})
    if edits.keys() - set(accepted):
        raise ValueError("Los ajustes solo pueden referirse a candidatos aceptados.")

    balloons = []
    texts = []
    accepted_keys = set(accepted)
    for key in candidates:
        if key not in accepted_keys:
            continue
        edit = edits.get(key, {})
        balloons.append(candidates[key] | edit.get("globo", {}) | {"id": key})
        if "textos" in edit:
            texts.extend(zone | {"balloon": key} for zone in edit["textos"])
        else:
            texts.extend(zone for zone in profile.get("text", []) if zone.get("balloon") == key)
    balloons.extend(decision.get("globos_nuevos", []))
    texts.extend(zone for zone in profile.get("text", []) if "balloon" not in zone)
    texts.extend(decision.get("textos_nuevos", []))

    ids = {b["id"] for b in balloons}
    if len(ids) != len(balloons):
        raise ValueError("Hay IDs de globo repetidos.")
    if any("balloon" in z and z["balloon"] not in ids for z in texts):
        raise ValueError("Un texto hace referencia a un globo que no está en el perfil.")
    return profile | {"balloons": balloons, "text": texts}


def prepare(pictures, proposal_dir, output):
    output.mkdir(parents=True, exist_ok=True)
    images = [p for p in pictures.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_TYPES]
    by_name = {p.stem.casefold(): p for p in images}
    if len(by_name) != len(images):
        raise ValueError("Hay imágenes con nombres base repetidos.")
    index = []
    for path in sorted(proposal_dir.glob("*/perfil.json")):
        name = path.parent.name
        picture = by_name.get(name.casefold())
        if picture is None:
            raise ValueError(f"No se encontró la imagen de {name}.")
        profile = read_json(path)
        with Image.open(picture) as page:
            if tuple(profile["size"]) != page.size:
                raise ValueError(f"Dimensiones distintas en {name}.")
            preview = page.convert("RGB")
        width, height = preview.size
        preview.thumbnail((960, 1200), Image.Resampling.LANCZOS)
        sx, sy = preview.width / width, preview.height / height
        draw = ImageDraw.Draw(preview)
        font = ImageFont.load_default(size=17)
        proposed = []
        for item in profile.get("balloons", []):
            key = item["id"]
            vertices = item.get("polygon")
            if vertices:
                points = [(round(x * sx), round(y * sy)) for x,y in vertices]
                draw.line(points + points[:1], fill="#168dd2", width=2, joint="curve")
                x, y = min(p[0] for p in points), min(p[1] for p in points)
            else:
                x, y = round(item["seed"][0] * sx), round(item["seed"][1] * sy)
            _, _, w, h = draw.textbbox((0,0),key,font=font)
            x = max(2,min(x+3,preview.width-w-8))
            y = max(2,min(y+2,preview.height-h-8))
            draw.rectangle((x-2,y-1,x+w+4,y+h+3),fill="#123759")
            draw.text((x,y),key,fill="white",font=font)
            proposed.append(key)
        filename = name + "_revision.jpg"
        preview.save(output / filename, quality=90)
        index.append(dict(pagina=picture.name,vista=filename,decision=name+".json",size=[width,height],candidatos=proposed))
    if not index:
        raise ValueError("No se encontraron propuestas de revisión.")
    write_json(output/"indice.json", index)
    prompt = Path(__file__).with_name("revision_rapida_ia.md").read_text(encoding="utf-8")
    (output/"encargo.md").write_text(prompt,encoding="utf-8")
    specification = Path(__file__).with_name("instrucciones_ia.md").read_text(encoding="utf-8")
    (output/"formato_excepciones.md").write_text(specification,encoding="utf-8")
    print(f"{len(index)} vistas con candidatos listas.")


def apply_decisions(proposal_dir, decisions, output):
    files = sorted(decisions.glob("*.json"))
    if not files:
        raise ValueError("No hay decisiones JSON.")
    output.mkdir(parents=True, exist_ok=True)
    for file in files:
        source = proposal_dir/file.stem/"perfil.json"
        try:
            result = compose(read_json(source),read_json(file))
        except (ValueError, OSError, TypeError, KeyError) as error:
            raise ValueError(f"{file.name}: {error}") from error
        write_json(output/file.name,result)
    print(f"{len(files)} perfiles compuestos.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="mode",required=True)
    p=sub.add_parser("preparar")
    p.add_argument("imagenes",type=Path)
    p.add_argument("propuestas",type=Path)
    p.add_argument("salida",type=Path)
    a=sub.add_parser("aplicar")
    a.add_argument("propuestas",type=Path)
    a.add_argument("decisiones",type=Path)
    a.add_argument("salida",type=Path)
    args=cli.parse_args()
    try:
        if args.mode=="preparar":
            prepare(args.imagenes,args.propuestas,args.salida)
        else:
            apply_decisions(args.propuestas,args.decisiones,args.salida)
    except (ValueError, OSError, TypeError, KeyError) as error:
        cli.exit(2,f"Error: {error}\n")


if __name__=="__main__":
    main()
