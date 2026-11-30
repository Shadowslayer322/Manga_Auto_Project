"""Componer Morino con su perfil editorial y reutilizar los lienzos publicados."""
from functools import lru_cache
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

CAPITULO = Path(__file__).resolve().parent
RAIZ = CAPITULO.parents[1]
sys.path.insert(0, str(RAIZ / "traduccion_typeo/scripts"))

from iniciar_capitulo import ejecutar, leer_paginas, resultado_previo
from salidas import abrir_prueba
import typeo_core as core
from typeo_pipeline import dispatch_job, prepare_job

PERFIL = core.read_json(RAIZ / "skills/mangas/morino/perfil_tipografico.json")
RAW = CAPITULO / "raw"


@lru_cache(maxsize=None)
def fuente(rol):
    estilo = PERFIL["roles_fuentes"][rol]
    archivo = Path(os.path.expandvars(estilo["archivo"]))
    rutas = [archivo, Path.home() / "AppData/Local/Microsoft/Windows/Fonts" / archivo.name,
             Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / archivo.name]
    for ruta in rutas:
        if ruta.is_file():
            return core._load_font_info(str(ruta), estilo["postscript"])
    raise core.TypeoError(f"Falta la fuente de Morino para {rol}: {archivo.name}")


def componer_bloque(pagina, zona, bloque):
    rol, uid = bloque["rol_fuente"], bloque["id"]
    estilo = PERFIL["roles_fuentes"][rol]
    letra = fuente(rol)
    escala = pagina["height"] / PERFIL["resolucion_estandar"][1]
    limites = estilo["tamano_px_rango"]
    if uid in {"logo_serie", "titulo_capitulo"}:
        limites = (95, 120) if uid == "logo_serie" else (52, 68)
    bajo, alto = [round(n * escala) for n in limites]
    if zona.get("tamano_px"):
        alto = min(alto, max(bajo, round(zona["tamano_px"])))
    tinta = zona.get("relleno_rgb", estilo["relleno_rgb"])
    trazo = estilo.get("trazo_px", 0)
    if zona.get("metodo_limpieza") == "relleno_generativo":
        trazo = estilo.get("trazo_px_sobre_trama", trazo)
    borde = zona.get("trazo_px", round(escala * trazo))
    caja = zona.get("box_composicion", zona["box_contenedor"])
    contorno = zona.get("poligono_globo")
    centro = zona.get("centro_composicion")
    if centro is None:
        centro = (core.balloon_center(contorno, caja) if contorno and "box_composicion" not in zona
                  else [(caja[0]+caja[2])/2, (caja[1]+caja[3])/2])
    texto = bloque["traduccion_es"].strip()
    if estilo["caso"] == "upper" and uid != "titulo_capitulo":
        texto = texto.upper()
    ratio = estilo["interlineado_ratio"]
    margen = zona.get("margen_revision_px", 4)
    item = dict(zona, rol=rol, font_ps=letra.postscript, fuente_archivo=str(letra.path),
                traduccion_es=texto, traduccion_recibida=bloque["traduccion_es"],
                centro_composicion=centro, alineacion=zona.get("alineacion", "centro"),
                interlineado_ratio=ratio, trazo_px=borde, relleno_rgb=tinta,
                trazo_rgb=zona.get("trazo_rgb", estilo.get("trazo_rgb", [255, 255, 255])),
                margen_revision_px=margen, rotacion=zona.get("rotacion", 0))
    if uid == "logo_serie":
        lineas = ["MORINO-SAN NO", "ME DEJA EN PAZ"]
        if " ".join(texto.split()) != " ".join(lineas):
            raise core.TypeoError("Verifica las dos líneas del logo en el guion.")
        tamano = alto
        while tamano > 8:
            medida = core._font_measurer(str(letra.path), tamano)
            if (max(map(medida, lineas)) <= caja[2]-caja[0]-2*(margen+borde) and
                    tamano*(2*ratio+.3) <= caja[3]-caja[1]-2*(margen+borde)):
                break
            tamano -= 1
        forma, corte = "logo_dos_lineas", False
        item["acento_logo_rgb"] = PERFIL["color_acento_titulo_rgb"]
    else:
        # El motor usa la altura visible de referencia para calcular el máximo.
        referencia = alto * core._font_ag_height(str(letra.path)) / 100
        caja_globo = zona["box_contenedor"]
        ancho_globo = caja_globo[2]-caja_globo[0]
        ultimo_error = None
        opciones = [(0.60, bajo), (0.80, bajo), (1.0, bajo), (1.0, max(10, min(bajo, 16)))]
        for fraccion, minimo in opciones:
            izquierda, arriba, derecha, abajo = caja
            if contorno:
                izquierda = max(izquierda, centro[0]-ancho_globo*fraccion/2)
                derecha = min(derecha, centro[0]+ancho_globo*fraccion/2)
            ajuste = dict(item, box_composicion=[izquierda, arriba, derecha, abajo],
                          alto_letra_ingles_px=referencia, minimo_px=minimo)
            try:
                lineas, tamano, forma, corte = core.compose(texto, letra, ajuste, rol)
                break
            except core.TypeoError as exc:
                ultimo_error = exc
        else:
            raise core.TypeoError(f"{pagina['archivo']} {uid}: {ultimo_error}")
    if "".join("".join(lineas).split()).replace("-", "") != "".join(texto.split()).replace("-", ""):
        raise core.TypeoError(f"El texto compuesto difiere del guion: {uid}")
    simbolos = fuente("murmullo")
    for caracter in "".join(lineas):
        if ord(caracter) not in letra.cmap and ord(caracter) not in simbolos.cmap:
            raise core.TypeoError(f"{uid}: falta el glifo {caracter!r} en las fuentes de Morino.")
    rangos = core.symbol_ranges(lineas, letra, simbolos)
    if rangos:
        item.update(rangos_simbolos=rangos, fuente_simbolos_ps=simbolos.postscript)
    item.update(lineas=lineas, tamano_px=tamano, minimo_px=min(tamano, bajo),
                interlineado_px=tamano*ratio, forma_composicion=forma, particion_utilizada=corte)
    return item


def componer(geometria, guion):
    contrato = core.bind_translation(guion, geometria, raw_dir=RAW, require_roles=True)
    paginas = []
    for pagina, original, traduccion in zip(geometria["paginas"], guion["paginas"], contrato["paginas"]):
        zonas = {z["id"]: z for z in pagina["zonas"] if not z.get("no_procesar")}
        if set(zonas) != {b["id"] for b in original["bloques"]} or set(zonas) != {b["id"] for b in traduccion["bloques"]}:
            raise core.TypeoError(f"Falta conciliar el guion y la geometría de {pagina['archivo']}.")
        items = [componer_bloque(pagina, zonas[b["id"]], b) for b in traduccion["bloques"]]
        paginas.append(dict(pagina, items=items))
        print(f"{pagina['archivo']}: {len(items)} cuadros compuestos.", flush=True)
    return contrato, paginas


def procesar(etapa):
    raws = sorted(RAW.glob("*.jpg"))
    if etapa != "verificar":
        os.environ["PHOTOSHOP_EXE"] = core.resolve_photoshop_exe()
    if etapa == "limpieza":
        ejecutar(CAPITULO.name, etapa)
        return
    geo, guion = [leer_paginas(CAPITULO / sub, raws) for sub in ("geometria", "guion")]
    composicion = componer(geo, guion)
    if etapa == "verificar":
        return
    if etapa == "completo":
        ejecutar(CAPITULO.name, "limpieza")
    limpios = CAPITULO / "psd_limpios"
    if etapa == "completo" or not limpios.is_dir():
        limpios = resultado_previo(CAPITULO, "limpieza", raws)
    if not limpios:
        raise core.TypeoError("Ejecuta primero la limpieza del capítulo.")
    prueba, trabajo = abrir_prueba(RAIZ / "outputs", CAPITULO.name)
    destino = prueba / "psd_capitulo"
    gpath, tpath = trabajo / "geometria.json", trabajo / "guion.json"
    core.write_json(gpath, geo)
    core.write_json(tpath, guion)
    # Añadir el color de tramo al renderizador de esta ejecución exclusivamente.
    with TemporaryDirectory(dir=trabajo) as temporal:
        base = Path(temporal)
        (base / "scripts").mkdir()
        motor = (core.BASE / "scripts/typeo_ps.jsx").read_text(encoding="utf-8")
        extension = (CAPITULO / "color_logo.jsx").read_text(encoding="utf-8")
        ancla = "var actualFont=auditFontAndStroke(layer,it);"
        if motor.count(ancla) != 1:
            raise core.TypeoError("Ha cambiado el renderizador de cuadros de Photoshop.")
        motor = motor.replace(ancla, "if(it.acento_logo_rgb)colorLogoMorino(layer,it);\n" + ancla)
        (base / "scripts/typeo_ps.jsx").write_text(extension+"\n"+motor, encoding="utf-8")
        lote = prepare_job(tpath, gpath, trabajo / "typeo", base=base, raw_dir=RAW,
                           clean_dir=limpios, composition=composicion, final_dir=destino)
    print(f"PSD finales: {destino}", flush=True)
    dispatch_job(lote)


if __name__ == "__main__":
    try:
        procesar(sys.argv[1])
    except Exception as exc:
        sys.exit(str(exc))
