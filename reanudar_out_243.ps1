param([switch] $Verificar)
$ErrorActionPreference = 'Stop'
$programa = @"
import json, os, shutil, sys
from pathlib import Path
from tempfile import mkdtemp
from time import monotonic, sleep
from PIL import Image

root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root/'motor_lienzos'), str(root/'traduccion_typeo/scripts')]
from crea_los_lienzos import photoshop_exe, read_status, start_photoshop
from iniciar_capitulo import ejecutar, guardar_resultado, resultado_previo

chapter = root/'capitulos/out-243'
raws = sorted((chapter/'raw').glob('*.jpg'))
cleaned = root/'work/pruebas_mangaia/22f23b0a9aef764e27b65e95/limpieza'
report = json.loads((cleaned/'cola_ps_5yvy2k5n/informe.json').read_text(encoding='utf-8-sig'))
exe = Path(os.environ['ProgramFiles'])/'Adobe/Adobe Photoshop 2025/Photoshop.exe'
if not exe.is_file() or set(report) != {p.name for p in raws} or not resultado_previo(chapter,'lienzos',raws):
    raise SystemExit('Faltan Photoshop 2025, los lienzos o el informe de limpieza del 243.')

def validate(psd, raw):
    with Image.open(psd) as doc, Image.open(raw) as original:
        if doc.format != 'PSD' or doc.size != original.size:
            raise ValueError(f'PSD invalido: {psd}')

pending = []
for raw in raws:
    final = cleaned/(raw.stem+'.psd')
    if final.is_file():
        validate(final, raw)
        continue
    info = report[raw.name]
    checkpoints = sorted(cleaned.glob(f'reanudar_*/{raw.stem}_pendiente_genfill.psd'),
                         key=lambda p:p.stat().st_mtime, reverse=True)
    partial = checkpoints[0] if checkpoints else Path(info['psd'])
    validate(partial, raw)
    masks = Path(info['mascaras_por_texto'])
    index = json.loads((masks/'indice.json').read_text(encoding='utf-8-sig'))
    if not index or any(not (masks/r['mascara']).is_file() for r in index):
        raise ValueError(f'Mascaras incompletas para {raw.name}')
    pending.append((raw,partial,final,masks,len(index)))

print(f'PSD limpios reutilizados: {len(raws)-len(pending)}/{len(raws)}',flush=True)
print('PSD parciales a retomar:', ', '.join(raw.stem for raw,*_ in pending) or 'ninguno',flush=True)

kernel = (root/'motor_lienzos/cola_photoshop.jsx').read_text(encoding='utf-8')
start = kernel.index('        var base = doc.activeLayer;')
end = kernel.index('        if (whiteMask)',start)
kernel = kernel[:start] + "        var base = doc.artLayers.getByName('ORIGINAL');\n" + kernel[end:]
needle = '                var before = doc.activeHistoryState;'
assert kernel.count(needle) == 1
kernel = kernel.replace(needle, r'''
                var alreadyClean = false;
                for (var g = 0; g < doc.layerSets.length; g++) {
                    if (doc.layerSets[g].name === 'LIMPIEZA_GENERATIVA_' + label) alreadyClean = true;
                }
                if (alreadyClean) continue;
                var before = doc.activeHistoryState;
''')
needle = "                    problems.push(label + ': ' + error.message);"
assert kernel.count(needle) == 1
kernel = kernel.replace(needle, r'''
                    try {
                        var filled = base.duplicate();
                        doc.activeLayer = filled;
                        selectMask(doc, mask);
                        var c = charIDToTypeID;
                        var fill = new ActionDescriptor();
                        fill.putEnumerated(c('Usng'), c('FlCn'), stringIDToTypeID('contentAware'));
                        fill.putUnitDouble(c('Opct'), c('#Prc'), 100);
                        fill.putEnumerated(c('Md  '), c('BlnM'), c('Nrml'));
                        executeAction(c('Fl  '), fill, DialogModes.NO);
                        boundLayer(doc, filled, blend.exists ? blend.fsName : mask, label);
                        filled.name = 'Segun_contenido_' + label;
                        put(new File(page.progress + '/' + label + '_segun_contenido'), 'listo');
                    } catch (fallbackError) {
                        doc.activeHistoryState = before;
                        doc.selection.deselect();
                        problems.push(label + ': ' + error.message + ' / ' + fallbackError.message);
                    }
''')

if sys.argv[2] == 'True':
    sys.exit(0)

os.environ['PHOTOSHOP_EXE'] = str(exe)
if pending:
    lock = cleaned/'reanudar_243_activo'
    lock.mkdir()
    run = Path(mkdtemp(prefix='reanudar_',dir=cleaned))
    config = dict(action='GenFillAuto', actionSet='MangaAuto', whiteOnly=False, inPageOrder=True,
                  minPhotoshopMajor=26, started=str(run/'iniciado'), finished=str(run/'finalizado'),
                  cancel=str(run/'cancelar'), saving=str(run/'guardando'), pages=[])
    started = False
    try:
        for raw,partial,final,masks,count in pending:
            stage = run/raw.stem
            stage.mkdir()
            source = stage/partial.name
            shutil.copyfile(partial,source)
            (stage/'entrada_lista').write_text('1',encoding='ascii')
            (stage/'listo').write_text(f'0,{count}',encoding='ascii')
            config['pages'].append(dict(input=str(source),input_ready=str(stage/'entrada_lista'),
                white='',exterior_dir=str(masks),progress=str(stage),ready=str(stage/'listo'),
                status=str(stage/'estado'),out=str(final),
                partial=str(run/(raw.stem+'_pendiente_genfill.psd'))))
        script = run/'reanudar.jsx'
        script.write_text('#target photoshop\nvar config = '+json.dumps(config)+';\n'+kernel,encoding='utf-8')
        selected,running = photoshop_exe(exe)
        start_photoshop(selected,script,running)
        started = True
        print(f'Reparando en Photoshop 2025. Registro: {run}',flush=True)
        last = monotonic()
        signal = None
        seen = set()
        while not (run/'finalizado').is_file():
            current = tuple((str(p),p.stat().st_mtime_ns) for p in sorted(run.glob('*/*'))
                            if p.name in ('estado','listo') or p.name.startswith('texto_'))
            if current != signal:
                last,signal = monotonic(),current
            for page in config['pages']:
                status = Path(page['status'])
                state = read_status(status)
                if state and status not in seen:
                    print(status.parent.name,*state,flush=True)
                    seen.add(status)
            if monotonic()-last > 900:
                raise TimeoutError(f'Photoshop dejo de informar avance. Registro: {run}')
            sleep(1)
        errors = [(p['out'],read_status(Path(p['status']))) for p in config['pages']
                  if (read_status(Path(p['status'])) or (None,))[0] != 'completo']
        if errors:
            raise RuntimeError(f'Selecciones sin reparar: {errors}')
        print('Selecciones reparadas con relleno segun contenido:',
              len(list(run.glob('*/*_segun_contenido'))),flush=True)
    finally:
        if started and not (run/'finalizado').is_file():
            (run/'cancelar').write_text('1',encoding='ascii')
        lock.rmdir()

for raw in raws:
    validate(cleaned/(raw.stem+'.psd'),raw)
guardar_resultado(chapter,'limpieza',cleaned,raws)
ejecutar('out-243','typeo')
"@
$programa | & python - $PSScriptRoot ([string][bool]$Verificar)
exit $LASTEXITCODE
