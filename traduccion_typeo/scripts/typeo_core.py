"""Contrato traduccion-geometria, fuentes y composicion del typeo de produccion.

No detecta globos de nuevo ni deduce su ubicacion a partir del metodo de limpieza.
La geometria se valida contra la RAW antes de aceptar una traduccion.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import hashlib
import json
import math
import os
from pathlib import Path
import re
import unicodedata
import uuid
from text_policy import protected_reason

BASE = Path(__file__).resolve().parents[1]
SERIES_DIR = BASE.parent / 'skills' / 'mangas'
SERIES_ALIASES = {
    'bkue-ursus': 'blue-ursus',
    'kanoka': 'ayakashikari',
    'no-senpai': 'noa-senpai',
    'noasenpai': 'noa-senpai',
    'noa': 'noa-senpai',
    'noa-senpai-wa-tomodachi': 'noa-senpai',
    'noa-senpai-es-mi-amiga': 'noa-senpai',
    'isekai-que-caminas': 'isekai-walking',
    'isekaiwalking': 'isekai-walking',
    'lets-take-a-walk-in-another-world': 'isekai-walking',
}
ROLES = {
    'normal': ('CC-KISSANDTELL-REGULAR.TTF','CCKissAndTell'),
    **{r:('CC-KISSANDTELL-ITALIC.TTF','CCKissAndTell-Italic') for r in ('grito','miedo','emocion','narrador','pensamiento')},
    **{r:('CC-KISSANDTELL-BOLD-ITALIC.TTF','CCKissAndTell-BoldItalic') for r in ('fuera_globo','cartel','pantalla','impreso')},
    'titulo': ('Bebas Neue.otf','BebasNeue'),
    'murmullo': ('NeetsHand-Modificado.otf','NeetsHandRegular'),
}


def normalize_series_slug(serie):
    if not serie:
        return None
    slug = re.sub(r'[^a-z0-9]+', '-', str(serie).strip().lower()).strip('-')
    return SERIES_ALIASES.get(slug, slug) if slug else None


def detect_series_from_name(name):
    if not name:
        return None
    base = normalize_series_slug(name)
    if not base:
        return None
    parts = base.split('-')
    for end in range(len(parts), 0, -1):
        cand = '-'.join(parts[:end])
        slug = SERIES_ALIASES.get(cand, cand)
        if (SERIES_DIR / slug / 'perfil_tipografico.json').is_file():
            return slug
    return None


@lru_cache(maxsize=32)
def _load_series_profile_cached(slug):
    series_dir = SERIES_DIR / slug
    profile_path = series_dir / 'perfil_tipografico.json'
    if not profile_path.is_file():
        return None
    data = read_json(profile_path)
    data['_dir'] = str(series_dir)
    data['_path'] = str(profile_path)
    skill_path = series_dir / 'SKILL.md'
    glosario_path = series_dir / 'glosario.md'
    data['_skill_path'] = str(skill_path) if skill_path.is_file() else None
    data['_glosario_path'] = str(glosario_path) if glosario_path.is_file() else None
    return data


def load_series_profile(serie):
    if not serie:
        return None
    slug = detect_series_from_name(serie)
    return _load_series_profile_cached(slug) if slug else None


def role_spec(role, serie=None):
    profile = load_series_profile(serie)
    if not profile:
        return {}
    return (profile.get('roles_fuentes') or {}).get(role) or {}

SYLLABLES = {
    'descansando': 'des-can-san-do',
    'recibiré': 're-ci-bi-ré', 'exorcizaré': 'ex-or-ci-za-ré',
    'migradores': 'mi-gra-do-res', 'poseída': 'po-se-í-da',
    'experimento': 'ex-pe-ri-men-to', 'transferencia': 'trans-fe-ren-cia',
    'originalmente': 'o-ri-gi-nal-men-te', 'incendiaria': 'in-cen-dia-ria',
    'escándalo': 'es-cán-da-lo', 'personas': 'per-so-nas', 'mental': 'men-tal',
    'definitivamente': 'de-fi-ni-ti-va-men-te', 'enemigos': 'e-ne-mi-gos',
    'difíciles': 'di-fí-ci-les', 'autoproclamada': 'au-to-pro-cla-ma-da',
    'exorcista': 'ex-or-cis-ta', 'condena': 'con-de-na',
    'ejecutora': 'e-je-cu-to-ra', 'malditas': 'mal-di-tas',
    'iniciador': 'i-ni-cia-dor', 'realidad': 're-a-li-dad',
    'hermana': 'her-ma-na', 'ruidoso': 'rui-do-so', 'sagrada': 'sa-gra-da',
    'presentimiento': 'pre-sen-ti-mien-to', 'conveniencia': 'con-ve-nien-cia',
}


class TypeoError(ValueError):
    """Datos pendientes de revision: no iniciar Photoshop."""


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def write_json(path, data, compact=False, *, exclusive=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.'+uuid.uuid4().hex+'.tmp')
    try:
        dumped = json.dumps(data, ensure_ascii=False, separators=(',', ':') if compact else None, indent=None if compact else 2)
        temp.write_text(dumped, encoding='utf-8')
        if exclusive:
            if os.name == 'nt':
                temp.rename(path)
            else:
                os.link(temp, path)
        else:
            temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def sha256(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def original_key(text):
    # Solo normalizar espacios/signos. Nunca aproximar palabras ni usar el orden de filas.
    text = unicodedata.normalize('NFKC', text)
    return ''.join(c for c in text if unicodedata.category(c)[0] in 'LN').casefold()


def infer_role(location):
    t = unicodedata.normalize('NFKD', location.lower())
    t = ''.join(c for c in t if not unicodedata.combining(c))
    for words, role in [(('celular','telefono','pantalla','mensaje','interfaz'), 'pantalla'),
                        (('cartel','letrero','senal','anuncio'), 'cartel'),
                        (('impreso','etiqueta','documento'), 'impreso'),
                        (('titulo',), 'titulo'), (('narrador', 'narracion', 'recuadro'), 'narrador'),
                        (('pensamiento',), 'pensamiento'), (('grito',), 'grito'),
                        (('susurro', 'murmullo'), 'murmullo'), (('miedo', 'temblor'), 'miedo'),
                        (('emocion', 'alegria'), 'emocion'), (('fuera', 'flotante'), 'fuera_globo')]:
        if any(w in t for w in words):
            return role
    return 'normal'


def parse_markdown(text):
    pages, page, in_sfx, headers = [], None, False, None
    for raw in text.splitlines():
        line = raw.strip()
        match = re.search(r'P[áa]gina\s+(\d+)\s*-\s*Archivo:\s*([^\s()]+)', line, re.I)
        if match:
            page = {'archivo': match[2], 'numero': int(match[1]), 'bloques': []}
            pages.append(page)
            in_sfx, headers = False, None
            continue
        if page is None:
            continue
        if line.startswith('#'):
            in_sfx = bool(re.search(r'sfx|onomatopeya', line, re.I))
            headers = None
        if in_sfx or not line.startswith('|'):
            continue
        cells = [c.strip().replace(r'\|', '|') for c in re.split(r'(?<!\\)\|', line.strip('|'))]
        if cells and all(re.fullmatch(r':?-+:?', c.replace(' ', '')) for c in cells):
            continue
        if any('original' in c.lower() for c in cells) and any('traducci' in c.lower() for c in cells):
            headers = [c.lower() for c in cells]
            continue
        if len(cells) < 3:
            continue
        if headers and len(cells) != len(headers):
            raise TypeoError(f'Tabla invalida en {page["archivo"]}: revisar barras | y columnas')
        def field(fragment, default):
            if headers:
                return next((cells[i] for i, h in enumerate(headers) if fragment in h), default)
            return default
        location = field('ubicaci', cells[0])
        original = field('original', cells[1])
        translated = field('traducci', cells[2])
        if translated.lower() == 'sin texto':
            continue
        zone_id = field('zona', '') or field('id', '')
        page['bloques'].append({'id': zone_id, 'texto_original': original,
                                 'traduccion_es': translated, 'ubicacion': location})
    if not pages:
        raise TypeoError('No hay paginas reconocibles en el guion')
    return {'version': 1, 'paginas': pages}


def load_translation(path):
    path = Path(path)
    data = read_json(path) if path.suffix.lower() == '.json' else parse_markdown(path.read_text(encoding='utf-8-sig'))
    if not isinstance(data, dict) or not isinstance(data.get('paginas'), list):
        raise TypeoError('El guion debe contener paginas y bloques')
    return data


def validate_geometry(data, base=BASE, *, raw_dir=None):
    from PIL import Image
    if data.get('estado') == 'pendiente_revision':
        raise TypeoError('La geometria todavia esta pendiente de revision')
    seen = set()
    for page in data.get('paginas', []):
        name = page['archivo']
        if Path(name).name != name or '/' in name or '\\' in name or name in seen:
            raise TypeoError('Nombre de pagina invalido o repetido: ' + name)
        seen.add(name)
        raw = (Path(raw_dir) if raw_dir is not None else Path(base) / '01_RAW') / name
        if not raw.is_file() or sha256(raw) != page.get('raw_sha256'):
            raise TypeoError(f'{name}: RAW nueva o modificada; revisar geometria antes de typear')
        with Image.open(raw) as im:
            if im.size != (page['width'], page['height']):
                raise TypeoError('Dimensiones de RAW incompatibles: ' + name)
        ids = set()
        for z in page['zonas']:
            if z['id'] in ids:
                raise TypeoError('Zona duplicada: ' + z['id'])
            ids.add(z['id'])
            if z.get('tipo_contenedor') not in ('globo', 'rotulo'):
                raise TypeoError('Tipo de contenedor pendiente de revision: ' + z['id'])
            b = z.get('box_contenedor', [])
            if len(b) != 4 or not (0 <= b[0] < b[2] <= page['width'] and 0 <= b[1] < b[3] <= page['height']):
                raise TypeoError('Contenedor invalido: ' + z['id'])
            if len(z.get('poligono_panel', [])) < 3:
                raise TypeoError('Falta panel revisado: ' + z['id'])
            if z.get('tipo_contenedor') == 'globo' and len(z.get('poligono_globo') or []) < 3:
                raise TypeoError('Falta contorno de globo revisado: ' + z['id'])
            angle=z.get('rotacion',0)
            if not isinstance(angle,(int,float)) or not math.isfinite(angle) or abs(angle)>180:
                raise TypeoError('Rotacion invalida: '+z['id'])
            if z.get('alineacion','centro') not in {'centro','izquierda','derecha'}:
                raise TypeoError('Alineacion invalida: '+z['id'])
    if not seen:
        raise TypeoError('Geometria sin paginas')


def validate_raw_inventory(page, zones, *, required=False):
    name = page['archivo']
    inventory = page.get('inventario_raw')
    if inventory is None and not required:
        return
    if not isinstance(inventory, list):
        raise TypeoError(f'{name}: falta inventario_raw de la lectura de la RAW. Usa [] solo si no contiene texto.')
    reviewed = {}
    for entry in inventory:
        if not isinstance(entry, dict):
            raise TypeoError(f'{name}: entrada inválida en inventario_raw.')
        source = entry.get('texto_original', '')
        pos = entry.get('pos')
        if not isinstance(source, str) or not source.strip() or not (
            isinstance(pos, list) and len(pos) == 2
            and all(type(v) in (int, float) and 0 <= v <= 1000 for v in pos)
        ):
            raise TypeoError(f'{name}: cada hallazgo requiere texto_original y pos [x,y] entre 0 y 1000.')
        state = entry.get('estado', 'traducir')
        if state == 'ilegible':
            raise TypeoError(f'{name}: texto pendiente de lectura en {pos}. Revisa el recorte de la RAW.')
        if state in ('conservar', 'solo_limpieza'):
            if not isinstance(entry.get('motivo'), str) or not entry['motivo'].strip():
                raise TypeoError(f'{name}: falta explicar por qué se excluye «{source}» en {pos}.')
            continue
        uid = entry.get('id')
        if state != 'traducir' or not isinstance(uid, str) or uid not in zones:
            raise TypeoError(f'{name}: «{source}» en {pos} necesita una zona editable y su traducción ({uid or "sin ID"}).')
        if uid in reviewed:
            raise TypeoError(f'{name}: {uid} reúne dos hallazgos de la RAW. Revisa si requieren bloques separados.')
        reviewed[uid] = entry
    if zones.keys() - reviewed.keys():
        raise TypeoError(f'{name}: faltan en el inventario RAW {", ".join(sorted(zones.keys() - reviewed.keys()))}.')
    return reviewed


def bind_translation(translation, geometry, base=BASE, *, raw_dir=None, require_roles=False,
                     require_inventory=False):
    validate_geometry(geometry, base, raw_dir=raw_dir)
    required_pages = {}
    if raw_dir is not None:
        coverage = Path(raw_dir).parent / 'encargos_chat' / 'cobertura_traduccion.json'
        if coverage.is_file():
            required_pages = read_json(coverage)
    gp = {p['archivo']: p for p in geometry['paginas']}
    tp = {}
    for p in translation['paginas']:
        if p['archivo'] in tp:
            raise TypeoError('Pagina duplicada en traduccion: ' + p['archivo'])
        tp[p['archivo']] = p
    if set(tp) != set(gp):
        raise TypeoError(f'Paginas de traduccion y geometria diferentes: faltan {sorted(set(gp)-set(tp))}; sobran {sorted(set(tp)-set(gp))}')
    result = []
    for name, pg in gp.items():
        if tp[name].get('raw_sha256') and tp[name]['raw_sha256'] != pg['raw_sha256']:
            raise TypeoError('La traduccion pertenece a otra RAW: ' + name)
        excluded={z['id'] for z in pg.get('zonas_protegidas',[])}
        excluded.update(z['id'] for z in pg['zonas'] if z.get('no_procesar') or protected_reason(z.get('texto_original'),z.get('tipo_texto')))
        zones = {z['id']: z for z in pg['zonas'] if z['id'] not in excluded}
        review = validate_raw_inventory(tp[name], zones,
                                        required=require_inventory or required_pages.get(name) == pg['raw_sha256'])
        if review is not None and tp[name].get('raw_sha256') != pg['raw_sha256']:
            raise TypeoError(f'{name}: el inventario RAW requiere la huella de la página revisada.')
        originals = {}
        for z in zones.values():
            for text in [z.get('texto_original', ''), *z.get('original_aliases', [])]:
                key = original_key(text)
                if key:
                    originals.setdefault(key, set()).add(z['id'])
        blocks, used = [], set()
        for row in tp[name].get('bloques', []):
            if row.get('id') in excluded or protected_reason(row.get('texto_original'),row.get('tipo')):continue
            if row.get('tipo') == 'sfx':
                continue
            text = (row.get('traduccion_es') or '').strip()
            if review is not None and re.fullmatch(
                r'\s*(?:\[|\()?\s*(?:sin traducir|por traducir|traducci[oó]n pendiente|ilegible)\s*(?:\]|\))?[.!]?\s*',
                text, re.IGNORECASE
            ):
                raise TypeoError(f'{name} {row.get("id", "sin ID")}: falta resolver la traducción del guion.')
            if not text or text == '...' or re.search(r'[\u3040-\u30ff\u4e00-\u9fff]', text):
                print(f'[TYPEO][OMITIDO] Traduccion pendiente o no localizada en {name}: {row.get("id") or row.get("texto_original", "")}', flush=True)
                continue
            uid = row.get('id') or ''
            if uid and uid not in zones:
                pos = row.get('pos') or (review.get(uid, {}).get('pos') if review else None)
                if pos is not None and isinstance(pos, (list, tuple)) and len(pos) == 2:
                    px = float(pos[0]) * pg['width'] / 1000
                    py = float(pos[1]) * pg['height'] / 1000
                else:
                    px, py = pg['width'] / 2, pg['height'] / 2
                hw, hh = max(60, int(pg['width'] * 0.10)), max(80, int(pg['height'] * 0.08))
                x0, y0 = max(0, int(px - hw)), max(0, int(py - hh))
                x1, y1 = min(pg['width'] - 1, int(px + hw)), min(pg['height'] - 1, int(py + hh))
                fallback_zone = {
                    'id': uid,
                    'texto_original': row.get('texto_original', ''),
                    'rol_revisado': row.get('rol_fuente') or 'dialogo',
                    'tipo_contenedor': 'rotulo',
                    'box_contenedor': [x0, y0, x1, y1],
                    'box_composicion': [x0, y0, x1, y1],
                    'centro_composicion': [px, py],
                    'poligono_globo': None,
                    'poligono_panel': [0, 0, pg['width'] - 1, pg['height'] - 1],
                    'forma_globo': None,
                    'metodo_limpieza': 'relleno_generativo',
                    'globo_perfil': None,
                    'trazo_px': 5,
                    'trazo_rgb': [255, 255, 255],
                    'relleno_rgb': [0, 0, 0],
                    'permite_fuera_panel_raw': True,
                }
                zones[uid] = fallback_zone
            texto_fuente = original_key(row.get('texto_original', ''))
            candidatos = originals.get(texto_fuente, set())
            pos = row.get('pos')
            if review is not None and uid in review:
                evidence = review[uid]
                if texto_fuente != original_key(evidence['texto_original']):
                    raise TypeoError(f'{name} {uid}: el original del guion difiere de la lectura de la RAW en {evidence["pos"]}.')
                if pos is not None and pos != evidence['pos']:
                    raise TypeoError(f'{name} {uid}: el ancla del guion difiere del inventario de la RAW.')
                pos = evidence['pos']
            zonas_en_posicion = None
            if pos is not None:
                if (not isinstance(pos, (list, tuple)) or len(pos) != 2
                        or not all(isinstance(v, (int, float)) and 0 <= v <= 1000 for v in pos)):
                    raise TypeoError(f'{name}: pos debe contener dos coordenadas entre 0 y 1000.')
                px = float(pos[0]) * pg['width'] / 1000
                py = float(pos[1]) * pg['height'] / 1000
                zonas_en_posicion = set()
                for cand_id, zona in zones.items():
                    poly = zona.get('poligono_globo')
                    x0, y0, x1, y1 = zona['box_contenedor']
                    if x0 <= px <= x1 and y0 <= py <= y1 and (not poly or point_in_polygon(px, py, poly)):
                        zonas_en_posicion.add(cand_id)
            if uid:
                fuente_zona = original_key(zones[uid].get('texto_original', ''))
                conflicto = texto_fuente and fuente_zona and uid not in candidatos
                if conflicto and (require_roles or len(candidatos) == 1):
                    destino = ', '.join(sorted(candidatos)) or 'ninguna zona'
                    raise TypeoError(f'{name} {uid}: el original del guion corresponde a {destino}. Coteja el globo en la RAW.')
                if zonas_en_posicion is not None and uid not in zonas_en_posicion:
                    raise TypeoError(f'{name} {uid}: la posicion verificada del texto queda fuera de su zona.')
            else:
                posibles = candidatos if zonas_en_posicion is None else (
                    candidatos & zonas_en_posicion if candidatos else zonas_en_posicion)
                if len(posibles) != 1:
                    raise TypeoError(f'{name}: correspondencia ausente o ambigua para {row.get("texto_original", "")}. Indica el ID revisado en la RAW.')
                uid = next(iter(posibles))
            if uid in used:
                raise TypeoError(f'{name}: dos traducciones para la misma zona: {uid}')
            if review is not None and row.get('id') != uid:
                raise TypeoError(f'{name} {uid}: el guion debe indicar el ID exacto del inventario RAW.')
            used.add(uid)
            z = zones[uid]
            role = row.get('rol_fuente') or z.get('rol_revisado')
            if not role:
                if require_roles:
                    raise TypeoError(f'{name}: falta clasificar el rol tipográfico de {uid}')
                role = infer_role(row.get('ubicacion', ''))
                if z.get('tipo_texto') in {'pantalla','cartel','texto_escena'} and role not in {'pantalla','cartel','impreso'}:
                    role = 'impreso'
                if z.get('tipo_contenedor') == 'globo' and role == 'fuera_globo':
                    role = 'normal'
                if re.search(r'chapter|cap[ií]tulo', row.get('texto_original', '') + ' ' + text, re.I):
                    role = 'titulo'
            if role not in ROLES:
                raise TypeoError(f'{name}: rol tipográfico desconocido ({role}) en {uid}')
            blocks.append({'id': uid, 'texto_original': row.get('texto_original') or z.get('texto_original', ''),
                           'traduccion_es': text, 'ubicacion': row.get('ubicacion', ''),
                           'rol_fuente': role})
        if used != set(zones):
            missing = ', '.join(sorted(set(zones) - used))
            raise TypeoError(f'{name}: faltan traducciones válidas para {missing}.')
        result.append({'archivo': name, 'raw_sha256': pg['raw_sha256'], 'bloques': blocks})
    return {'version': 1, 'paginas': result}


@dataclass
class FontInfo:
    path: Path
    postscript: str
    cmap: frozenset
    changes_case: bool


@lru_cache(maxsize=256)
def _load_truetype(path_str, size):
    from PIL import ImageFont
    return ImageFont.truetype(path_str, size)


@lru_cache(maxsize=256)
def _font_measurer(path_str, size):
    return lru_cache(maxsize=4096)(_load_truetype(path_str, size).getlength)


@lru_cache(maxsize=32)
def _font_ag_height(path_str):
    probe = _load_truetype(path_str, 100).getbbox('Ag')
    return max(1, probe[3] - probe[1])


@lru_cache(maxsize=32)
def _load_font_info(path_str, expected):
    from fontTools.ttLib import TTFont
    path = Path(path_str)
    font = TTFont(path)
    actual = {n.toUnicode() for n in font['name'].names if n.nameID == 6}
    cmap = frozenset(font.getBestCmap() or {})
    font.close()
    normalized_actual = actual | {n.replace(' ', '-') for n in actual}
    if expected not in normalized_actual or 'myriad' in expected.lower():
        raise TypeoError('Archivo de fuente incorrecto: ' + str(path))
    rendered = _load_truetype(path_str, 100)
    different = False
    for char in 'abcdefghijklmnopqrstuvwxyzñáéíóúü':
        if ord(char) not in cmap or ord(char.upper()) not in cmap:
            continue
        a, b = rendered.getmask(char), rendered.getmask(char.upper())
        if a.size != b.size or bytes(a) != bytes(b):
            different = True
            break
    return FontInfo(path, expected, cmap, different)


def _font_roots():
    return [
        Path(os.environ.get('LOCALAPPDATA', str(Path.home() / 'AppData/Local'))) / 'Microsoft/Windows/Fonts',
        Path.home() / 'AppData/Local/Microsoft/Windows/Fonts',
        Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts',
    ]


def _find_font_path(archivo):
    spec_path = Path(os.path.expandvars(archivo))
    candidates = [spec_path] + [r / spec_path.name for r in _font_roots()]
    return next((p for p in candidates if p.is_file()), None)


@lru_cache(maxsize=64)
def resolve_font(role, serie=None):
    spec = role_spec(role, serie)
    if spec.get('archivo') and spec.get('postscript'):
        expected = spec['postscript']
        path = _find_font_path(spec['archivo'])
        if path is None:
            raise TypeoError(f'Fuente obligatoria de {serie} no instalada: {expected}; no se permite Myriad')
        return _load_font_info(str(path), expected)
    name, expected = ROLES[role]
    configured = read_json(BASE/'config/typeo_fuentes.json') if (BASE/'config/typeo_fuentes.json').exists() else {}
    candidates = ([Path(os.path.expandvars(configured[role]))] if role in configured else []) + [r/name for r in _font_roots()]
    path = next((p for p in candidates if p.is_file()), None)
    if path is None:
        raise TypeoError(f'Fuente obligatoria no instalada: {expected}; no se permite Myriad')
    return _load_font_info(str(path), expected)


def resolve_photoshop_exe(explicit=None):
    """Localiza Photoshop.exe en una ruta explicita, variable de entorno o Program Files."""
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    env_exe = os.environ.get('PHOTOSHOP_EXE')
    if env_exe:
        candidates.append(Path(os.path.expandvars(env_exe)))
    adobe_root = Path(os.environ.get('ProgramFiles', 'C:/Program Files')) / 'Adobe'
    for year in ('2025', '2026', '2024'):
        candidates.append(adobe_root / f'Adobe Photoshop {year}' / 'Photoshop.exe')
    if adobe_root.exists():
        candidates.extend(sorted(adobe_root.glob('Adobe Photoshop */Photoshop.exe'), reverse=True))
    found = next((p for p in candidates if p.is_file()), None)
    if found is None:
        raise TypeoError('No se encontro Photoshop.exe; configurar la variable de entorno PHOTOSHOP_EXE')
    return str(found)


def _symbol_font(serie=None):
    profile = load_series_profile(serie)
    sym_spec = (profile or {}).get('fuente_simbolos') or {}
    if sym_spec.get('archivo') and sym_spec.get('postscript'):
        path = _find_font_path(sym_spec['archivo'])
        if path is not None:
            try:
                return _load_font_info(str(path), sym_spec['postscript'])
            except TypeoError:
                pass
    try:
        return resolve_font('murmullo', serie=serie)
    except TypeoError:
        return None


def symbol_ranges(lines, font, sym_font):
    if sym_font is None or sym_font.postscript == font.postscript:
        return []
    text = '\r'.join(lines)
    ranges = []
    start = None
    for idx, ch in enumerate(text):
        is_sym = not ch.isspace() and ord(ch) not in font.cmap and ord(ch) in sym_font.cmap
        if is_sym and start is None:
            start = idx
        elif not is_sym and start is not None:
            ranges.append([start, idx])
            start = None
    if start is not None:
        ranges.append([start, len(text)])
    return ranges


def typography_text(text, font, *, case_mode=None, serie=None):
    if case_mode == 'lower':
        text = text.lower()
    elif case_mode == 'upper':
        text = text.upper() if font.changes_case else text.lower()
    else:
        if not font.changes_case or text.isupper():
            text = text.lower()
        if font.changes_case:
            ellipsis_length = 3 if text.startswith('...') else 1 if text.startswith('…') else 0
            start = not ellipsis_length
            chars = list(text[:ellipsis_length])
            for c in text[ellipsis_length:]:
                if start and c.isalpha():
                    c, start = c.upper(), False
                elif c.isdigit():
                    start = False
                chars.append(c)
                if c in '.!?\n':
                    start = True
            text = ''.join(chars)
    equivalents = {'«': '"', '»': '"', '“': '"', '”': '"', '‘': "'", '’': "'", '…': '...', '—': '-', '–': '-', 'ü': 'u', 'Ü': 'U'}
    sym_font = _symbol_font(serie)
    result, quote_open = [], True
    for c in text:
        # Photoshop convierte comillas ASCII a tipograficas incluso al asignar contents.
        # Elegir de antemano un par que exista en esta fuente evita cambios y fallbacks.
        if c == '"':
            curly = '“' if quote_open else '”'
            replacement = curly if ord(curly) in font.cmap else ('(' if quote_open else ')')
            quote_open = not quote_open
        elif c in ('«', '»') and ord(c) not in font.cmap:
            curly = '“' if c == '«' else '”'
            replacement = curly if ord(curly) in font.cmap else ('(' if c == '«' else ')')
        else:
            replacement = c if c.isspace() or ord(c) in font.cmap else equivalents.get(c)
        if replacement is None or any(not x.isspace() and ord(x) not in font.cmap for x in replacement):
            if sym_font is not None and not c.isspace() and ord(c) in sym_font.cmap:
                replacement = c
            else:
                print(f'[TYPEO][AVISO] Simbolo {c!r} omitido (no soportado por {font.postscript})', flush=True)
                continue
        result.append(replacement)
    return re.sub(r' {2,}', ' ', ''.join(result)).strip()


def horizontal_spans(poly, y):
    xs = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] <= y < b[1]) or (b[1] <= y < a[1]):
            xs.append(a[0] + (y-a[1]) * (b[0]-a[0]) / (b[1]-a[1]))
    xs.sort()
    return list(zip(xs[::2], xs[1::2]))


def polygon_width(poly, y, cx):
    for lo, hi in horizontal_spans(poly, y):
        if lo <= cx <= hi:
            return 2 * min(cx-lo, hi-cx)
    return 0


def point_in_polygon(x, y, poly):
    inside = False
    for a, b in zip(poly, poly[1:]+poly[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:
            inside = not inside
    return inside


def shape_profile(poly, box, cx=None):
    if cx is None:
        cx = (box[0]+box[2])/2
    values = [polygon_width(poly, box[1]+(box[3]-box[1])*f, cx) for f in (.15, .5, .85)]
    top, mid, bottom = values
    if min(values) <= 0:
        return 'rectangular'
    if mid > max(top, bottom)*1.12:
        return 'ovalada'
    if bottom > top*1.25:
        return 'triangular_ensancha_abajo'
    if top > bottom*1.25:
        return 'triangular_ensancha_arriba'
    return 'rectangular'


def balloon_center(poly, box):
    """Promedia el cuerpo central del contorno, con menos peso en las puntas."""
    x1, y1, x2, y2 = box
    cx, cy = (x1+x2)/2, (y1+y2)/2
    sections = []
    for step in range(3, 18):
        y = y1 + (y2-y1)*step/20
        for lo, hi in horizontal_spans(poly, y):
            lo, hi = max(lo, x1), min(hi, x2)
            if hi > lo:
                sections.append(((lo+hi)/2, y, hi-lo))
    if not sections:
        return cx, cy
    total = sum(width for _, _, width in sections)
    x = sum(px*width for px, _, width in sections)/total
    y = sum(py*width for _, py, width in sections)/total
    if polygon_width(poly, y, x) > 0:
        return x, y
    x, y, _ = max(sections, key=lambda s: s[2] - abs(s[1]-cy)*.5)
    return x, y


def shape_factor(shape, i, n):
    if n <= 2:
        return 1
    t = i/(n-1)
    if shape == 'ovalada':
        return max(.8, math.sqrt(1-.65*(2*t-1)**2))
    if shape == 'triangular_ensancha_abajo':
        return .58+.42*t
    if shape == 'triangular_ensancha_arriba':
        return 1-.42*t
    return 1


_SYLLABLE_SUFFIXES = {}
for _syl in SYLLABLES.values():
    _parts = _syl.split('-')
    for _start in range(len(_parts)):
        _suffix = _parts[_start:]
        _key = ''.join(_suffix)
        if _key not in _SYLLABLE_SUFFIXES:
            _SYLLABLE_SUFFIXES[_key] = tuple(len(''.join(_suffix[:_i])) for _i in range(1, len(_suffix)))


_VOWELS_STRONG = frozenset('aeoáéóAEOÁÉÓ')
_VOWELS_WEAK = frozenset('iuüIUÜ')
_VOWELS_HIATUS_WEAK = frozenset('íúÍÚ')
_VOWELS_ALL = _VOWELS_STRONG | _VOWELS_WEAK | _VOWELS_HIATUS_WEAK
_ONSET_PAIRS = frozenset(
    'pr br tr dr cr gr fr pl bl cl gl fl ch ll rr qu gu'.split()
)


def _spanish_syllable_cuts(word: str) -> tuple[int, ...]:
    """Calcula puntos de particion silabica en español sin dependencias externas."""
    n = len(word)
    if n < 4 or '-' in word:
        return ()
    low = word.lower()
    if any(not ('a' <= c <= 'z' or c in 'áéíóúüñ') for c in low):
        return ()

    # Agrupar vocales en nucleos vocalicos (diptongos/triptongos vs hiatos).
    # Cada nucleo es (inicio, fin_exclusivo).
    nuclei: list[tuple[int, int]] = []
    i = 0
    while i < n:
        if low[i] in _VOWELS_ALL:
            start = i
            i += 1
            while i < n and low[i] in _VOWELS_ALL:
                prev_ch, cur_ch = low[i - 1], low[i]
                # Hiato: dos fuertes, o acentuada debil (í/ú) junto a otra vocal.
                prev_strong = prev_ch in _VOWELS_STRONG or prev_ch in _VOWELS_HIATUS_WEAK
                cur_strong = cur_ch in _VOWELS_STRONG or cur_ch in _VOWELS_HIATUS_WEAK
                if prev_strong and cur_strong:
                    break
                i += 1
            nuclei.append((start, i))
        else:
            i += 1

    if len(nuclei) < 2:
        return ()

    cuts: list[int] = []
    for idx in range(len(nuclei) - 1):
        _, end1 = nuclei[idx]
        start2, _ = nuclei[idx + 1]
        if end1 == start2:
            # Hiato directo entre dos vocales contiguas.
            cuts.append(end1)
            continue
        cons = low[end1:start2]
        m = len(cons)
        if m == 1:
            cuts.append(end1)
        elif m == 2:
            if cons in _ONSET_PAIRS:
                cuts.append(end1)
            else:
                cuts.append(end1 + 1)
        elif m == 3:
            if cons[1:] in _ONSET_PAIRS:
                cuts.append(end1 + 1)
            else:
                cuts.append(end1 + 2)
        else:
            if cons[-2:] in _ONSET_PAIRS:
                cuts.append(start2 - 2)
            else:
                cuts.append(start2 - 1)
    return tuple(c for c in cuts if 2 <= c <= n - 2)


@lru_cache(maxsize=1)
def _spanish_hyphenator():
    # Un silabeador instalado puede ampliar el vocabulario; no es obligatorio.
    try:
        import pyphen
    except ImportError:
        return None
    return pyphen.Pyphen(lang='es')


@lru_cache(maxsize=4096)
def _split_positions_cached(word):
    cached = _SYLLABLE_SUFFIXES.get(word.casefold())
    if cached is not None:
        return cached
    hyphenator = _spanish_hyphenator()
    if hyphenator is not None:
        return tuple(hyphenator.positions(word))
    return _spanish_syllable_cuts(word)


def split_positions(word):
    return list(_split_positions_cached(word))


def english_reference_size(font_info,zone):
    reference=zone.get('alto_letra_ingles_px')
    if not reference:return None
    return max(8,round(reference*100/_font_ag_height(str(font_info.path))))


def compose(text, font_info, zone, role):
    leading_ratio = zone.get("interlineado_ratio",20/(22 if role in {"titulo","murmullo"} else 18))
    box = zone.get('box_composicion',zone['box_contenedor'])
    bw, bh = box[2]-box[0], box[3]-box[1]
    border = zone.get('trazo_px', 5 if zone.get('metodo_limpieza') == 'relleno_generativo' else 0)
    margin = zone.get('margen_revision_px', 6)
    maxw, maxh = bw-2*border-2*margin, bh-2*border-2*margin
    if min(maxw, maxh) < 8:
        raise TypeoError('Area insuficiente: ' + zone['id'])
    words = tuple(text.split())
    if not words:
        raise TypeoError('Texto vacio: ' + zone['id'])
    rango_serie = zone.get('tamano_rango_serie')
    strict_max = bool(zone.get('tamano_max_estricto'))
    minsize = zone.get('minimo_px', 18)
    if rango_serie and len(rango_serie) == 2 and 'minimo_px' not in zone:
        minsize = min(minsize, max(12, int(rango_serie[0])))
    reference=zone.get('alto_letra_ingles_px')
    if reference:
        cap=english_reference_size(font_info,zone)
        minsize=min(minsize,cap)
        # No encoger toda la frase para evitar un guion. Agotar primero las
        # composiciones legibles a escala inglesa, y dividir solo al final.
        # La fuente nueva puede requerir otra escala para caber en el mismo contorno.
        # Se conserva la proporcion tipografica durante el ajuste.
    elif rango_serie and len(rango_serie) == 2 and 'tamano_px' not in zone:
        hi = int(round(rango_serie[1]))
        if strict_max:
            cap = max(8, hi)
        elif role in {'grito', 'emocion', 'miedo', 'cartel', 'pantalla', 'impreso', 'titulo', 'fuera_globo'}:
            cap = max(28, min(120, hi))
        else:
            cap = min(max(28, hi), 76)
        minsize = min(minsize, cap)
    else:
        cap=min(max(34, zone.get('tamano_px', 34)),76)
        if strict_max and rango_serie and len(rango_serie) == 2:
            cap = min(cap, max(8, int(round(rango_serie[1]))))
    font_path_str = str(font_info.path)
    poly = zone.get('poligono_globo') if zone.get('tipo_contenedor') == 'globo' else zone.get('poligono_objeto')
    cx, cy = zone.get('centro_composicion', [(box[0]+box[2])/2, (box[1]+box[3])/2])
    letters = lambda w: sum(c.isalpha() for c in w)
    short_stack = role not in {'cartel','pantalla','impreso'} and 1 < len(words) <= 4 and all(letters(w) <= 3 for w in words)
    if short_stack or (len(words) == 1 and letters(words[0]) <= 6):
        lines = list(words) if short_stack else [text]
        if short_stack and not reference:
            cap = max(cap, 72) if role in {'grito', 'emocion', 'fuera_globo'} or not rango_serie else min(max(cap, 34), 72)
        elif not reference and 'ancho objetivo' not in zone.get('criterio_tamano', ''):
            if rango_serie and len(rango_serie) == 2 and role in {'grito', 'emocion', 'miedo', 'cartel', 'pantalla', 'impreso', 'titulo', 'fuera_globo'}:
                cap = max(28, min(cap, 90))
            else:
                cap = 38 if role == 'grito' else 28
        if strict_max and rango_serie and len(rango_serie) == 2:
            cap = min(cap, max(8, int(round(rango_serie[1]))))
        minsize = min(minsize, cap)
        for size in range(cap, minsize-1, -1):
            measure = _font_measurer(font_path_str, size)
            fits = max(measure(s) for s in lines) <= maxw and len(lines)*size*leading_ratio+size*.4 <= maxh
            if fits and poly:
                for i, linea in enumerate(lines):
                    y = cy + (i-(len(lines)-1)/2)*size*leading_ratio
                    if measure(linea) > min(polygon_width(poly, yy, cx) for yy in (y-size*.5, y, y+size*.5))-2*(margin+border):
                        fits = False
                        break
            if fits:
                return lines, size, 'apilado_vertical' if short_stack else 'palabra_aislada', False
    shape = shape_profile(poly, box, cx) if poly else 'rectangular'
    if zone.get('forma_globo') in {'circular', 'nube', 'ondulado', 'pensamiento'}:
        shape = 'ovalada'
    elif zone.get('forma_globo') in {'cuadrado', 'electronico'}:
        shape = 'rectangular'
    oval_dialogue = shape == 'ovalada' and zone.get('tipo_contenedor') == 'globo' and zone.get('alineacion', 'centro') == 'centro'
    target_ratio = max(.5, min(1., .8*bw/bh)) if oval_dialogue else max(.65, min(1.3, bw/bh))
    # Probar un corte silabico si un globo ovalado obliga a reducir mucho la letra.
    # Conservar la version sin guion si el corte no recupera suficiente escala.
    whole_word_fit = None
    profiles = tuple(dict.fromkeys([shape, 'rectangular']))
    max_lines_cap = min(24, len(words)+10, zone.get('lineas_maximas',24))
    for allow_split in (False, True):
        best = None
        minimum = max(minsize, math.ceil(cap*.8)) if allow_split and whole_word_fit else minsize
        for size in range(cap, minimum-1, -1):
            measure = _font_measurer(font_path_str, size)
            for nlines in range(1, max_lines_cap+1):
                if nlines*size*leading_ratio+size*.3 > maxh:
                    continue
                block_height = (nlines - 1)*size*leading_ratio + size*.8 if oval_dialogue else nlines*size*leading_ratio
                preferred_width = block_height*target_ratio
                base_limits = []
                for i in range(nlines):
                    y = cy + (i-(nlines-1)/2)*size*leading_ratio
                    available = maxw
                    if poly:
                        available = min(available, min(polygon_width(poly, yy, cx) for yy in (y-size*.5, y, y+size*.5))-2*border-2*margin)
                    base_limits.append(max(0, available))
                if min(base_limits) < 8:
                    continue
                for profile in profiles:
                    limits = [avail*shape_factor(profile, i, nlines) for i, avail in enumerate(base_limits)]
                    if min(limits) < 8:
                        continue
                    desired_widths = [(limit+min(limit, preferred_width))/2 if oval_dialogue else limit for limit in limits]
                    @lru_cache(None)
                    def dp(rest, idx):
                        if idx == nlines:
                            return (0, 0., ()) if not rest else None
                        if not rest:
                            return None
                        choices, limit = [], limits[idx]
                        desired = desired_widths[idx]
                        for take in range(1, len(rest)+1):
                            line = ' '.join(rest[:take])
                            width = measure(line)
                            if width <= limit:
                                tail = dp(rest[take:], idx+1)
                                if tail:
                                    penalty = ((desired-width)/desired)**2 + (1 if width < desired*.35 else 0)
                                    choices.append((tail[0], tail[1]+penalty, (line,)+tail[2]))
                            if allow_split:
                                token = rest[take-1]
                                plain = token.strip('¡!¿?,.…"«»():;')
                                if len(plain) >= 4:
                                    off = token.index(plain)
                                    split_candidates = [
                                        (token[:off] + plain[:cut] + '-', plain[cut:] + token[off + len(plain):])
                                        for cut in split_positions(plain)
                                        if min(cut, len(plain) - cut) >= 2
                                    ]
                                    if '-' in plain and len(plain) >= 5:
                                        for h_idx, ch in enumerate(plain):
                                            if ch == '-' and 2 <= h_idx <= len(plain) - 3:
                                                split_candidates.append(
                                                    (token[:off] + plain[:h_idx + 1], plain[h_idx + 1:] + token[off + len(plain):])
                                                )
                                    for first, remaining in split_candidates:
                                        split_line = ' '.join(rest[:take-1]+(first,))
                                        split_width = measure(split_line)
                                        if split_width <= limit:
                                            tail = dp((remaining,)+rest[take:], idx+1)
                                            if tail:
                                                choices.append((tail[0]+1, tail[1]+((desired-split_width)/desired)**2, (split_line,)+tail[2]))
                            if width > limit:
                                break
                        return min(choices) if choices else None
                    candidate = dp(words, 0)
                    if not candidate:
                        continue
                    cuts, cost, lines = candidate
                    ratio = max(measure(x) for x in lines)/block_height
                    scale_penalty = (cap-size)*(.055 if oval_dialogue else .025)
                    score = cost/nlines+abs(math.log(ratio/target_ratio))*.35+scale_penalty
                    if profile != shape:
                        score += .15
                    rank = (cuts, score)
                    if best is None or rank < best[0]:
                        best = (rank, list(lines), size, profile, bool(cuts))
        if best:
            if not allow_split and oval_dialogue and reference and best[2] < cap*.8:
                whole_word_fit = best[1:]
                continue
            return best[1:]
    if whole_word_fit:
        return whole_word_fit
    raise TypeoError(f'{zone["id"]}: no cabe en un tamano legible; revisar contenedor o redaccion')


def opening_punctuation(text):
    def repair(m):
        body=m[2];ending=re.search(r'[!?]+$',body)[0]
        prefix=('¡' if '!' in ending and '¡' not in body else '')+('¿' if '?' in ending and '¿' not in body else '')
        return m[1]+prefix+body
    return re.sub(r'(^|(?<=[.!?])\s+)([^.!?]*[!?]+)',repair,text)


def typography_ratio(role, serie=None):
    spec = role_spec(role, serie)
    if spec.get('interlineado_ratio') is not None:
        return float(spec['interlineado_ratio'])
    return 20/(22 if role in {'titulo','murmullo'} else 18)


def compose_proportional(text,font_info,zone,role,*,serie=None):
    """Componer al espacio RAW con la proporcion tipografica del estilo."""
    spec = role_spec(role, serie)
    layout={
        **zone,
        'interlineado_ratio':zone.get('interlineado_ratio',typography_ratio(role,serie=serie)),
        'tamano_max_estricto': bool(zone.get('tamano_max_estricto', spec.get('tamano_max_estricto', False))),
    }
    if 'tamano_rango_serie' not in layout:
        if spec.get('tamano_px_rango') and len(spec['tamano_px_rango']) == 2:
            layout['tamano_rango_serie'] = list(spec['tamano_px_rango'])
    return compose(text,font_info,layout,role)


def build_items(contract, geometry, *, serie=None):
    series_profile = load_series_profile(serie)
    gp = {p['archivo']: p for p in geometry['paginas']}
    output = []
    for p in contract['paginas']:
        page = gp[p['archivo']]
        zones = {z['id']: z for z in page['zonas']}
        items = []
        for row in p['bloques']:
            zone = zones.get(row['id'])
            if zone is None:
                pos = row.get('pos')
                pw = page.get('width', 1000)
                ph = page.get('height', 1500)
                if pos and isinstance(pos, (list, tuple)) and len(pos) == 2:
                    px = float(pos[0]) * pw / 1000
                    py = float(pos[1]) * ph / 1000
                else:
                    px, py = pw / 2, ph / 2
                hw, hh = max(60, int(pw * 0.10)), max(80, int(ph * 0.08))
                x0, y0 = max(0, int(px - hw)), max(0, int(py - hh))
                x1, y1 = min(pw - 1, int(px + hw)), min(ph - 1, int(py + hh))
                zone = {
                    'id': row['id'],
                    'texto_original': row.get('texto_original', ''),
                    'rol_revisado': row.get('rol_fuente') or 'dialogo',
                    'tipo_contenedor': 'rotulo',
                    'box_contenedor': [x0, y0, x1, y1],
                    'box_composicion': [x0, y0, x1, y1],
                    'centro_composicion': [px, py],
                    'poligono_globo': None,
                    'poligono_panel': [0, 0, pw - 1, ph - 1],
                    'forma_globo': None,
                    'metodo_limpieza': 'relleno_generativo',
                    'globo_perfil': None,
                    'trazo_px': 5,
                    'trazo_rgb': [255, 255, 255],
                    'relleno_rgb': [0, 0, 0],
                    'permite_fuera_panel_raw': True,
                }
            if zone.get('no_procesar') or protected_reason(zone.get('texto_original'),zone.get('tipo_texto')):continue
            role = row['rol_fuente']
            spec = role_spec(role, serie=serie)
            try:
                poly = zone.get('poligono_globo')
                pos_bloque = row.get('pos')
                if pos_bloque and isinstance(pos_bloque, (list, tuple)) and len(pos_bloque) == 2:
                    pw = page.get('width', 1000)
                    ph = page.get('height', 1500)
                    px = float(pos_bloque[0]) * pw / 1000
                    py = float(pos_bloque[1]) * ph / 1000
                    zone = {**zone, 'centro_composicion': [px, py]}
                elif zone.get('tipo_contenedor') == 'globo' and poly and not zone.get('box_composicion') and not zone.get('centro_composicion'):
                    zone = {**zone, 'centro_composicion': balloon_center(poly, zone['box_contenedor'])}
                font = resolve_font(role, serie=serie)
                text = typography_text(opening_punctuation(row['traduccion_es']), font, case_mode=spec.get('caso'), serie=serie)
                if not text.strip():
                    print(f'[TYPEO][OMITIDO] {row["id"]}: texto vacio tras omitir simbolos no soportados', flush=True)
                    continue
                ratio = zone.get('interlineado_ratio', typography_ratio(role, serie=serie))
                relleno_rgb = zone.get('relleno_rgb', spec.get('relleno_rgb', [0, 0, 0]))
                trazo_rgb = zone.get('trazo_rgb', spec.get('trazo_rgb', [255, 255, 255]))
                if 'trazo_px' in zone:
                    trazo_px = zone['trazo_px']
                elif zone.get('metodo_limpieza') == 'relleno_generativo':
                    if role == 'titulo' and 'trazo_px' in spec:
                        trazo_px = spec['trazo_px']
                    elif 'trazo_px_sobre_trama' in spec:
                        trazo_px = spec['trazo_px_sobre_trama']
                    elif 'trazo_px_sobre_arte' in spec:
                        trazo_px = spec['trazo_px_sobre_arte']
                    else:
                        trazo_px = spec.get('trazo_px') or 5
                else:
                    trazo_px = spec.get('trazo_px', 0)
                layout = {
                    **zone,
                    'interlineado_ratio': ratio,
                    'trazo_px': trazo_px,
                    'tamano_max_estricto': bool(zone.get('tamano_max_estricto', spec.get('tamano_max_estricto', False))),
                }
                if spec.get('tamano_px_rango') and len(spec['tamano_px_rango']) == 2:
                    base_w = (series_profile.get('resolucion_estandar') or [page.get('width') or 1])[0] if series_profile else (page.get('width') or 1)
                    page_w = page.get('width') or base_w
                    scale = (page_w / base_w) if base_w > 0 else 1.0
                    layout['tamano_rango_serie'] = [
                        max(8, round(spec['tamano_px_rango'][0] * scale)),
                        max(8, round(spec['tamano_px_rango'][1] * scale)),
                    ]
                lines, size, shape, split = compose_proportional(text, font, layout, role, serie=serie)
                if ''.join(lines).replace('-', '').replace(' ', '') != ''.join(text.split()).replace('-', ''):
                    raise TypeoError('La composicion altero el contenido: ' + row['id'])
            except TypeoError as exc:
                print(f'[TYPEO][OMITIDO] {row["id"]}: {exc}', flush=True)
                continue
            item = {**zone, 'rol': role, 'font_ps': font.postscript, 'fuente_archivo': str(font.path),
                    'faux_bold': bool(zone.get('faux_bold', spec.get('faux_bold', False))),
                    'faux_italic': bool(zone.get('faux_italic', spec.get('faux_italic', False))),
                    'traduccion_es': text, 'traduccion_recibida': row['traduccion_es'],
                    'lineas': lines, 'tamano_px': size, 'forma_composicion': shape,
                    'particion_utilizada': split, 'tamano_fijo':False, 'interlineado_ratio':ratio, 'interlineado_px':size*ratio, 'rotacion': zone.get('rotacion',0),
                    'alineacion': zone.get('alineacion', spec.get('alineacion', 'izquierda' if role == 'pantalla' else 'centro')),
                    'trazo_px': trazo_px,
                    'trazo_rgb': trazo_rgb,
                    'relleno_rgb': relleno_rgb, 'margen_revision_px': zone.get('margen_revision_px', 6)}
            sym_font = _symbol_font(serie)
            sym_ranges = symbol_ranges(lines, font, sym_font)
            if sym_ranges:
                item['fuente_simbolos_ps'] = sym_font.postscript
                item['rangos_simbolos'] = sym_ranges
            target=english_reference_size(font,zone)
            if target and not item.get('tamano_fijo'):
                item['tamano_objetivo_ingles_px']=target
                if role not in {'cartel','pantalla','impreso'}:item['minimo_px']=max(min(zone.get('minimo_px',18),target),round(target*.8))
            item['minimo_px']=min(zone.get('minimo_px',12),size)
            items.append(item)
        output.append({**page, 'items': items})
    return output
