import argparse
import json
from pathlib import Path

from PIL import Image

from lienzos import IMAGE_TYPES


def main():
    parser = argparse.ArgumentParser(description="Prepara grupos de páginas para que una IA redacte los perfiles.")
    parser.add_argument("imagenes", type=Path)
    parser.add_argument("-o", "--salida", type=Path, default=Path("cola_ia"))
    parser.add_argument("--por-grupo", type=int, default=4, help="Páginas por encargo")
    parser.add_argument("--perfiles", type=Path, help="Omite páginas que ya tienen un perfil del mismo nombre")
    args = parser.parse_args()
    if not args.imagenes.is_dir() or args.por_grupo < 1:
        parser.exit(2, "Indica una carpeta de imágenes y un tamaño de grupo positivo.\n")

    images = sorted(p for p in args.imagenes.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_TYPES)
    if len({p.stem.casefold() for p in images}) != len(images):
        parser.exit(2, "Hay imágenes con el mismo nombre base.\n")
    tasks = []
    for image in images:
        if args.perfiles and (args.perfiles / (image.stem + ".json")).is_file():
            continue
        with Image.open(image) as page:
            size = list(page.size)
        tasks.append(dict(imagen=image.name, perfil=image.stem + ".json", size=size))

    args.salida.mkdir(parents=True, exist_ok=True)
    prompt = Path(__file__).with_name("instrucciones_ia.md").read_text(encoding="utf-8")
    groups = []
    for offset in range(0, len(tasks), args.por_grupo):
        group = tasks[offset:offset+args.por_grupo]
        target = f"grupo_{offset//args.por_grupo+1:03}.md"
        body = "\n".join(f"- {t['imagen']} → {t['perfil']} ({t['size'][0]} × {t['size'][1]} px)" for t in group)
        (args.salida/target).write_text(prompt + "\n\n## Páginas de este encargo\n\n" + body + "\n", encoding="utf-8")
        groups.append(dict(encargo=target,paginas=group))
    (args.salida/"cola.json").write_text(json.dumps(groups,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"{len(tasks)} páginas pendientes en {len(groups)} grupos independientes.")


if __name__ == "__main__":
    main()
