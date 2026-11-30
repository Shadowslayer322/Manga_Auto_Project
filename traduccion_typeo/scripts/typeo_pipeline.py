"""Integracion de traduccion, composicion y Photoshop con resultados verificables."""
from __future__ import annotations
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
import time
import uuid

from typeo_core import BASE, TypeoError, bind_translation, build_items, detect_series_from_name, load_series_profile, load_translation, point_in_polygon, read_json, resolve_photoshop_exe, sha256, write_json
from typeo_memoria import VERSION as VERSION_MEMORIA, registrar, sugerir


def _infer_series(serie=None, raw_dir=None, geometria=None):
    if serie:
        return detect_series_from_name(serie) or serie
    candidates = []
    if raw_dir is not None:
        raw_p = Path(raw_dir).resolve()
        candidates.append(raw_p.parent.name if raw_p.name.lower() in {'raw', '01_raw'} else raw_p.name)
    if geometria is not None:
        geo_p = Path(geometria).resolve()
        if geo_p.is_file():
            candidates.append(geo_p.parent.parent.name if geo_p.parent.name.lower() == 'geometria' else geo_p.parent.name)
        else:
            candidates.append(geo_p.parent.name if geo_p.name.lower() == 'geometria' else geo_p.name)
    for cand in candidates:
        found = detect_series_from_name(cand)
        if found:
            return found
    return None


def compose_pages(guion, geometria, base=BASE, selected=None, *, raw_dir=None, require_roles=False,
                  require_inventory=False, serie=None):
    geometry, translation = read_json(geometria), load_translation(guion)
    serie_resuelta = _infer_series(serie, raw_dir, geometria)
    return compose_documents(translation, geometry, base, selected, raw_dir=raw_dir,
                             require_roles=require_roles, require_inventory=require_inventory, serie=serie_resuelta)


def compose_documents(translation, geometry, base=BASE, selected=None, *,
                      raw_dir=None, require_roles=False, require_inventory=False, serie=None):
    if selected:
        keep = set(selected)
        known = {Path(p['archivo']).stem for p in geometry['paginas']}
        if not keep <= known:
            raise TypeoError('Paginas desconocidas: ' + ', '.join(sorted(keep-known)))
        geometry = {**geometry, 'paginas': [p for p in geometry['paginas'] if Path(p['archivo']).stem in keep]}
        translation = {**translation, 'paginas': [p for p in translation['paginas'] if Path(p['archivo']).stem in keep]}
    serie_resuelta = serie or _infer_series(raw_dir=raw_dir)
    perfil = load_series_profile(serie_resuelta)
    if perfil:
        print(f"[TYPEO][SERIE] Perfil tipográfico activo: {perfil['serie']} ({perfil['_path']})", flush=True)
    contract = bind_translation(translation, geometry, base, raw_dir=raw_dir, require_roles=require_roles,
                                require_inventory=require_inventory)
    pages = build_items(contract, geometry, serie=serie_resuelta)
    for page, translated in zip(pages, contract['paginas']):
        actual = {item['id'] for item in page['items']}
        missing = {row['id'] for row in translated['bloques']} - actual
        if missing:
            raise TypeoError(f"{page['archivo']}: revisar fuentes o composición de {', '.join(sorted(missing))}")
    sugerir(pages)
    fuera = []
    for page in pages:
        for item in page['items']:
            if item.get('permite_fuera_panel_raw'):
                continue
            x0, y0, x1, y1 = item.get('box_composicion') or item['box_contenedor']
            centro = item.get('centro_composicion') or [(x0 + x1) / 2, (y0 + y1) / 2]
            if not point_in_polygon(*centro, item['poligono_panel']):
                fuera.append(f"{page['archivo']} {item['id']}")
    if fuera:
        raise TypeoError("Centro de typeo fuera de su viñeta. Revisa la geometría: " + ", ".join(fuera))
    return contract, pages


def prepare_job(guion, geometria, output_root=None, base=BASE, selected=None, *,
                raw_dir=None, clean_dir=None, composition=None, final_dir=None, en_vivo=False,
                in_place=False, generar_preview=False, estado_path=None, serie=None, cerrar_guardados=()):
    base, guion, geometria = Path(base), Path(guion), Path(geometria)
    contract, pages = composition if composition is not None else compose_pages(
        guion, geometria, base, selected, raw_dir=raw_dir, serie=serie)
    output_root = (Path(output_root) if output_root else base/'08_RESULTADOS_TYPEO').resolve()
    # No permitir que una salida se confunda con un original o con los datos de entrada.
    target = output_root.resolve()
    for protected in ('01_RAW', '02_TRABAJO_PSD', '03_TRADUCCIONES', 'scripts', 'config'):
        if target == (base/protected).resolve() or (base/protected).resolve() in target.parents:
            raise TypeoError('La salida no puede estar dentro de ' + protected)
    clean_dir = Path(clean_dir) if clean_dir is not None else base/'02_TRABAJO_PSD'
    for source_dir in (raw_dir, None if in_place else clean_dir):
        if source_dir is not None and target.is_relative_to(Path(source_dir).resolve()):
            raise TypeoError('Guardar el typeo en una carpeta separada de la RAW y de los PSD limpios.')
    for p in pages:
        clean = clean_dir/(Path(p['archivo']).stem+'.psd')
        if not clean.is_file():
            raise TypeoError('Falta PSD limpio: ' + str(clean))
        with clean.open('rb') as source:
            header = source.read(22)
        if (header[:6] != b'8BPS\x00\x01' or len(header) != 22 or
                int.from_bytes(header[14:18], 'big') != p['height'] or
                int.from_bytes(header[18:22], 'big') != p['width']):
            raise TypeoError('PSD inválido o de dimensiones distintas a la RAW: ' + str(clean))
    job_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'_'+uuid.uuid4().hex[:8]
    folder = output_root/job_id
    folder.mkdir(parents=True)
    final_dir = Path(final_dir).resolve() if final_dir is not None else None
    if final_dir is not None:
        checked_dirs = (raw_dir,) if in_place else (raw_dir, clean_dir)
        if any(final_dir.is_relative_to(Path(path).resolve()) for path in checked_dirs if path):
            raise TypeoError('La salida final debe estar fuera de las carpetas fuente.')
        final_dir.mkdir(parents=True, exist_ok=True)
    configs, hashes = [], {}
    for p in pages:
        name = Path(p['archivo']).stem
        sub = folder/name
        sub.mkdir()
        clean = clean_dir/(name+'.psd')
        if in_place:
            entrada_psd = clean
            destino = final_dir / (name + '.psd') if final_dir is not None else clean
        else:
            copied = sub/(name+'_BASE.psd')
            before = sha256(clean)
            shutil.copy2(clean, copied)
            if sha256(copied) != before or sha256(clean) != before:
                raise TypeoError('El PSD cambio mientras se copiaba: ' + str(clean))
            hashes[str(clean)] = before
            entrada_psd = copied
            destino = final_dir / (name + '.psd') if final_dir is not None else sub/(name+'_TRADUCIDO.psd')
        cfg = {'page': p['archivo'], 'job_id': job_id, 'width': p['width'], 'height': p['height'],
               'raw_sha256': p.get('raw_sha256'),
               'input': entrada_psd.as_posix(), 'output': destino.as_posix(),
               'preview': (sub/(name+'_PREVIEW.jpg')).as_posix() if generar_preview else None,
               'log': (sub/'typeo_ps.txt').as_posix(), 'done': (sub/'EXITO.txt').as_posix(),
               'result': (sub/'estado.json').as_posix(),
               'revision_log': (sub/'revision.json').as_posix(), 'items': p['items'],
               'regiones_protegidas': [z['poligono'] for z in p.get('zonas_protegidas', [])
                                       if z.get('poligono')]}
        if in_place:
            cfg['in_place'] = True
            cfg['reemplazar'] = True
        if en_vivo:
            cfg['entrada_typeo'] = (sub/'composicion.json').as_posix()
        configs.append(cfg)
    job = {'version': 1, 'job_id': job_id, 'status': 'prepared', 'folder': str(folder.resolve()),
           'guion': str(guion.resolve()), 'geometria': str(geometria.resolve()),
           'original_sha256': hashes, 'pages': configs, 'version_memoria': VERSION_MEMORIA,
           'in_place': bool(in_place)}
    rutas_cierre = [Path(path).resolve().as_posix() for path in cerrar_guardados]
    if rutas_cierre:
        job['cierre_lote'] = True
    if final_dir is not None:
        job['final_dir'] = str(final_dir)
    if estado_path is not None:
        job['estado_path'] = str(Path(estado_path).resolve())
    write_json(folder/'contrato_traduccion.json', contract)
    write_json(folder/'trabajo.json', job)
    renderer = (base/'scripts/typeo_ps.jsx').read_text(encoding='utf-8')
    wrapper = r'''
function leerComposicion(datos){
    if(typeof JSON!=='undefined'&&JSON.parse)return JSON.parse(datos);
    var tokens=datos.replace(/\\(?:["\\\/bfnrt]|u[0-9a-fA-F]{4})/g,'@')
                    .replace(/"[^"\\\n\r]*"|true|false|null|-?\d+(?:\.\d*)?(?:[eE][+\-]?\d+)?/g,']')
                    .replace(/(?:^|:|,)(?:\s*\[)+/g,'');
    if(!/^[\],:{}\s]*$/.test(tokens))throw new Error('Composición JSON inválida.');
    return eval('('+datos+')');
}
var jobs=__JOBS__, tabs=[], dialogsLote=app.displayDialogs;
var rutasCierre=__RUTAS_CIERRE__;
var cancelarLote=new File(__CANCELAR__);
try {
    app.displayDialogs=DialogModes.NO;
    for(var p=0;p<jobs.length;p++){
        if(cancelarLote.exists)throw new Error('Typeo cancelado.');
        tabs.push(app.open(new File(jobs[p].input)));
    }
    var abierto=new File(__ABIERTO__);
    if(!abierto.open('w'))throw new Error('No se pudo anunciar la apertura del lote.');
    abierto.close();
    for(var p=0;p<jobs.length;p++){
        if(jobs[p].entrada_typeo){
            var entrada=new File(jobs[p].entrada_typeo);
            while(!entrada.exists&&!cancelarLote.exists)$.sleep(120);
            if(cancelarLote.exists)throw new Error('Typeo cancelado.');
            entrada.encoding='UTF8';
            if(!entrada.open('r'))throw new Error('No se pudo leer '+entrada.fsName);
            var datos=entrada.read();
            entrada.close();
            // Archivo local publicado por el orquestador mediante un renombrado atómico.
            var composicion=leerComposicion(datos);
            jobs[p].items=composicion.items;
            jobs[p].regiones_protegidas=composicion.regiones_protegidas;
        }
        if(cancelarLote.exists)throw new Error('Typeo cancelado.');
        if(!renderTypeo(jobs[p],tabs[p]))break;
    }
    if(p===jobs.length&&rutasCierre.length){
        var delCapitulo={};
        for(var r=0;r<rutasCierre.length;r++){
            delCapitulo[new File(rutasCierre[r]).fsName.toLowerCase()]=true;
        }
        for(var i=app.documents.length-1;i>=0;i--){
            var doc=app.documents[i], ruta=null;
            if(!doc.saved)continue;
            try{ruta=doc.fullName.fsName.toLowerCase();}catch(sinRuta){}
            if(ruta&&delCapitulo[ruta])doc.close(SaveOptions.DONOTSAVECHANGES);
        }
        var cierre=new File(__CIERRE__);
        if(!cierre.open('w'))throw new Error('No se pudo confirmar el cierre del capítulo.');
        cierre.close();
    }
}catch(e){resultBatchError(e.message);}
finally{app.displayDialogs=dialogsLote;}
'''.replace('__JOBS__', json.dumps(configs, ensure_ascii=True)).replace(
        '__RUTAS_CIERRE__', json.dumps(rutas_cierre)).replace(
        '__CANCELAR__', json.dumps((folder/'CANCELAR_TYPEO').as_posix())).replace(
        '__ABIERTO__', json.dumps((folder/'LOTE_ABIERTO').as_posix())).replace(
        '__CIERRE__', json.dumps((folder/'LOTE_CERRADO').as_posix()))
    # Si falla la apertura antes de un renderer, el monitor tambien debe enterarse.
    error_path = json.dumps((folder/'ERROR_LOTE.txt').as_posix())
    wrapper = ('function resultBatchError(t){var f=new File('+error_path+
               ');f.encoding="UTF8";f.open("w");f.write(t);f.close();}\n')+wrapper
    (folder/'typeo_lote.jsx').write_text('#target photoshop\n'+renderer+'\n'+wrapper, encoding='utf-8')
    return folder/'trabajo.json'


def verify_job(job):
    from PIL import Image
    count = 0
    for page in job['pages']:
        result = read_json(page['result'])
        if result.get('job_id') != job['job_id'] or result.get('status') != 'complete':
            raise TypeoError('Resultado de otra ejecucion o incompleto: ' + page['page'])
        path = Path(page['output'])
        with path.open('rb') as f:
            if f.read(4) != b'8BPS':
                raise TypeoError('PSD invalido: ' + str(path))
        if page.get('preview'):
            with Image.open(page['preview']) as im:
                im.verify()
        review = read_json(page['revision_log'])
        if len(review) != len(page['items']):
            raise TypeoError('Revision incompleta: ' + page['page'])
        for item, measure in zip(page['items'], review):
            if measure['id'] != item['id'] or measure['font'] != item['font_ps'] or 'myriad' in measure['font'].lower():
                raise TypeoError('Fuente o ID incorrecto: ' + item['id'])
            if not measure['editable'] or abs(measure['rotation']-item.get('rotacion',0))>.1 or max(measure['centerErrorPx']) > 1.1:
                raise TypeoError('Revision de texto fallida: ' + item['id'])
            if item.get('interlineado_ratio') and abs(measure.get('leadingPx',-1)/measure['sizePx']-item['interlineado_ratio'])>.001:
                raise TypeoError('Proporcion de interlineado incorrecta: '+item['id'])
            if 'box_contenedor' in item:
                b, box = measure['after'], item['box_contenedor']
                if b[0] >= b[2] or b[1] >= b[3]:
                    raise TypeoError('Capa de texto sin superficie visible: ' + item['id'])
                zona = item.get('box_composicion') or box
                centro = item.get('centro_composicion') or [(zona[0] + zona[2]) / 2, (zona[1] + zona[3]) / 2]
                ajustado = measure.get('centroAjustado')
                if ajustado is not None:
                    limites = [(zona[2] - zona[0]) * .28, (zona[3] - zona[1]) * .28]
                    if (item.get('rotacion') or len(ajustado) != 2
                            or any(abs(a - c) > limite + .01 for a, c, limite in zip(ajustado, centro, limites))):
                        raise TypeoError('Ajuste fuera del rango previsto: ' + item['id'])
                    poly = item.get('poligono_globo')
                    if poly and any(not point_in_polygon(x, y, poly) for x in (b[0], b[2]) for y in (b[1], b[3])):
                        raise TypeoError('Ajuste renderizado fuera del globo: ' + item['id'])
                    centro = ajustado
                if (item.get('centro_composicion') or ajustado) and item.get('alineacion') == 'centro' and not item.get('rotacion'):
                    cx, cy = centro
                    if max(abs((b[0]+b[2])/2-cx), abs((b[1]+b[3])/2-cy)) > 1.1:
                        raise TypeoError('Centro fuera de la forma prevista: ' + item['id'])
                if b[0] < zona[0]-1 or b[1] < zona[1]-1 or b[2] > zona[2]+1 or b[3] > zona[3]+1:
                    raise TypeoError('Limites renderizados fuera del contenedor: '+item['id'])
                if not item.get('permite_fuera_panel_raw'):
                    for x, y in (measure['corners'] if item.get('rotacion') else ((b[0]-2,b[1]-2),(b[2]+2,b[1]-2),(b[2]+2,b[3]+2),(b[0]-2,b[3]+2))):
                        if not point_in_polygon(x,y,item['poligono_panel']):
                            raise TypeoError('Limites renderizados fuera del panel: '+item['id'])
        count += len(review)
    if not job.get('in_place'):
        for source, digest in job['original_sha256'].items():
            if sha256(source) != digest:
                raise TypeoError('El PSD fuente cambio durante la ejecucion: ' + source)
    return {'paginas': len(job['pages']), 'capas_editables': count, 'originales_sin_cambios': not job.get('in_place')}


def filtrar_pendientes_typeo(estado_path, limpios, paginas):
    """Devuelve solo las páginas aún no completadas ni guardadas para ese estado."""
    if estado_path is None or not Path(estado_path).is_file():
        return list(paginas)
    completadas = read_json(estado_path).get('paginas', {})
    limpios_dir = Path(limpios)
    pendientes = []
    for pagina in paginas:
        reg = completadas.get(pagina.name)
        psd_destino = limpios_dir / (pagina.stem + '.psd')
        if (reg and reg.get('status') == 'complete'
                and reg.get('raw_sha256') == sha256(pagina)
                and psd_destino.is_file()
                and Path(reg.get('psd', '')).resolve() == psd_destino.resolve()):
            continue
        pendientes.append(pagina)
    return pendientes


def _registrar_checkpoint_pagina(job, pagina):
    estado_ruta = job.get('estado_path')
    if not estado_ruta:
        return
    ruta = Path(estado_ruta)
    actual = read_json(ruta) if ruta.is_file() else {'version': 1, 'paginas': {}}
    paginas = actual.setdefault('paginas', {})
    paginas[pagina['page']] = {
        'status': 'complete',
        'psd': pagina['output'],
        'raw_sha256': pagina.get('raw_sha256'),
        'items': len(pagina.get('items', [])),
    }
    write_json(ruta, actual)


def registrar_resultados(job, *, todo_verificado=False):
    if job.get('version_memoria') != VERSION_MEMORIA:
        return
    fuentes = {Path(ruta).stem.casefold(): (ruta, huella)
               for ruta, huella in job['original_sha256'].items()}
    for pagina in job['pages']:
        ruta, huella = fuentes.get(
            Path(pagina['page']).stem.casefold(),
            (pagina['output'], pagina.get('raw_sha256') or ''),
        )
        muestra = pagina.get('raw_sha256') or huella
        try:
            estado = read_json(pagina['result'])
            if estado.get('job_id') != job['job_id']:
                continue
            if estado.get('status') == 'error':
                registrar(muestra, pagina, error=estado.get('message', 'Error de Photoshop'))
            elif estado.get('status') == 'complete':
                if not todo_verificado:
                    verify_job({**job, 'pages': [pagina], 'original_sha256': {} if job.get('in_place') else {ruta: huella}})
                registrar(muestra, pagina, read_json(pagina['revision_log']))
        except FileNotFoundError:
            continue
        except (TypeoError, ValueError, KeyError, OSError) as exc:
            registrar(muestra, pagina, error=str(exc))


def finish_job(job_path, job):
    summary = verify_job(job)
    registrar_resultados(job, todo_verificado=True)
    job['status'], job['summary'] = 'complete', summary
    job.pop('error', None)
    write_json(job_path, job)
    folder = job_path.parent
    write_json(folder/'verificacion_final.json', summary)
    index = ['# Traducción y typeo revisados', '',
             f'{summary["paginas"]} páginas y {summary["capas_editables"]} capas editables.', '']
    for page in job['pages']:
        linea = f'- {page["page"]} · [PSD]({page["output"]})'
        if page.get('preview'):
            linea += f' · [Vista]({page["preview"]})'
        index.append(linea)
    (folder/'RESULTADOS.md').write_text('\n'.join(index), encoding='utf-8')
    if not job.get('in_place'):
        for page in job['pages']:
            nombre = Path(page['page']).stem
            respaldo = folder / nombre / (nombre + '_BASE.psd')
            if Path(page['input']).resolve() == respaldo and respaldo.is_relative_to(folder):
                try:
                    respaldo.unlink(missing_ok=True)
                except OSError as exc:
                    print(f"No se pudo retirar la copia temporal {respaldo}: {exc}", flush=True)
    return summary


def dispatch_job(job_path, timeout=900, photoshop=None, *, entregar=None):
    """Ejecuta únicamente el renderizador de capas de texto."""
    job_path = Path(job_path).resolve()
    job = read_json(job_path)
    if job['status'] != 'prepared':
        raise TypeoError('El trabajo ya fue enviado o terminado; crear una ejecucion nueva')
    folder = job_path.parent
    if Path(job['folder']).resolve() != folder:
        raise TypeoError('Carpeta del trabajo inconsistente')
    destino_final = Path(job['final_dir']).resolve() if 'final_dir' in job else None
    es_en_sitio = bool(job.get('in_place'))
    claves_internas = ('log', 'done', 'result', 'revision_log') if es_en_sitio else ('input', 'log', 'done', 'result', 'revision_log')
    for page in job['pages']:
        if any(not Path(page[key]).resolve().is_relative_to(folder) for key in claves_internas):
            raise TypeoError('Una ruta del trabajo sale de su carpeta')
        if page.get('preview') and not Path(page['preview']).resolve().is_relative_to(folder):
            raise TypeoError('Una ruta del trabajo sale de su carpeta')
        output = Path(page['output']).resolve()
        if destino_final is None:
            if not es_en_sitio and not output.is_relative_to(folder):
                raise TypeoError('Una ruta del trabajo sale de su carpeta')
        elif output != destino_final / (Path(page['page']).stem + '.psd'):
            raise TypeoError('Ruta de PSD final inconsistente')
        if 'entrada_typeo' in page and (entregar is None or not Path(page['entrada_typeo']).resolve().is_relative_to(folder)):
            raise TypeoError('La cola en vivo necesita su publicador local')
        if not es_en_sitio and output.exists():
            raise TypeoError('Un resultado ya existe; no se sobrescribe')
    lock = BASE/'.typeo_photoshop.lock'
    release_lock = True
    try:
        handle = lock.open('x', encoding='utf-8')
    except FileExistsError as exc:
        raise TypeoError('Hay otra ejecucion de typeo en Photoshop; revisar su estado antes de continuar') from exc
    try:
        with handle:
            handle.write(str(job_path))
        queue = folder/'typeo_lote.jsx'
        exe = resolve_photoshop_exe(photoshop)
        job['status'] = 'running'
        write_json(job_path, job)
        # Photoshop puede devolver 1 al reenviar el comando a la instancia abierta.
        # El resultado real se toma de los informes por pagina, no de ese codigo.
        startup = subprocess.STARTUPINFO()
        startup.lpDesktop = r"WinSta0\Default"
        startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startup.wShowWindow = 7
        subprocess.Popen([str(exe), '-r', str(queue)], startupinfo=startup)
        release_lock = False  # Ante tiempo agotado, Photoshop podria seguir trabajando.
        ultima_senal, reported = time.monotonic(), set()
        esperando = None
        while True:
            if (folder/'ERROR_LOTE.txt').exists():
                release_lock = True
                raise TypeoError((folder/'ERROR_LOTE.txt').read_text(encoding='utf-8-sig'))
            if entregar is not None:
                entregar(job['pages'])
            complete = 0
            for p in job['pages']:
                if not Path(p['result']).exists():
                    continue
                try:
                    state = read_json(p['result'])
                except (ValueError, OSError):
                    continue  # Escritura de estado aun en curso.
                if state.get('job_id') != job['job_id']:
                    raise TypeoError('Estado ajeno al trabajo actual')
                if state.get('status') == 'error':
                    release_lock = True
                    raise TypeoError(p['page']+': '+state.get('message', 'Error en Photoshop'))
                if state.get('status') == 'complete':
                    complete += 1
                    if p['page'] not in reported:
                        _registrar_checkpoint_pagina(job, p)
                        print('[TYPEO] Pagina revisada: '+p['page'], flush=True)
                        reported.add(p['page'])
                        ultima_senal = time.monotonic()
            cierre_pendiente = job.get('cierre_lote') and not (folder/'LOTE_CERRADO').is_file()
            if complete == len(job['pages']) and not cierre_pendiente:
                release_lock = True
                summary = finish_job(job_path, job)
                print('[TYPEO] PSD guardados en: '+str(destino_final or folder), flush=True)
                return summary
            if entregar is not None and complete < len(job['pages']) and (folder/'LOTE_ABIERTO').is_file():
                siguiente = next(p for p in job['pages'] if p['page'] not in reported)
                if not Path(siguiente['entrada_typeo']).is_file():
                    ultima_senal = time.monotonic()
                    if esperando != siguiente['page']:
                        esperando = siguiente['page']
                        print(f'[TYPEO] Esperando geometría y traducción: {esperando}', flush=True)
            if time.monotonic()-ultima_senal >= timeout:
                raise TypeoError('Photoshop no terminó dentro del plazo. Revisa sus avisos y el trabajo.')
            time.sleep(.15)
    except KeyboardInterrupt:
        (folder/'CANCELAR_TYPEO').touch()
        registrar_resultados(job)
        raise
    except Exception as exc:
        if not release_lock:
            (folder/'CANCELAR_TYPEO').touch()
        job['status'], job['error'] = 'error', str(exc)
        write_json(job_path, job)
        registrar_resultados(job)
        raise
    finally:
        # Solo se borra nuestro archivo de coordinacion, nunca un PSD ni una capa.
        if release_lock:
            lock.unlink(missing_ok=True)
