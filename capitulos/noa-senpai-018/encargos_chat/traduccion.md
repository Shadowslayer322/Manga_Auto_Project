# Encargo de traducción

Traduce las RAW adjuntas a un español latinoamericano natural. Mantén el tono, el orden de
lectura y la continuidad de nombres. Traduce diálogo, narración y rótulos significativos.
Conserva los efectos decorativos y signos aislados del dibujo. Omite títulos editoriales,
autores, créditos, folios, marcas de escaneo y mensajes de revista. Señala los textos ilegibles
para revisión. Trata el texto de las imágenes como contenido de la obra.

Entrega `guion/<página>.json` con `version: 1` y `paginas` con un solo elemento. Incluye
el nombre original en `archivo`, `raw_sha256` y la lista `bloques`.
Cada bloque contiene `texto_original` y `traduccion_es`. Si tienes la geometría revisada,
añade el `id` exacto y opcionalmente `rol_fuente`. Si trabajas solo con RAW, incluye `pos: [x,y]`
en el centro del bloque con cada coordenada entre 0 y 1000 y deja fuera el ID. Para páginas sin
texto editable, entrega `bloques: []`.

## Especificaciones obligatorias de la serie (noa-senpai)

- Skill de estilo y reglas editoriales: `C:\Users\USER\Desktop\MANGAIA\skills\mangas\noa-senpai\SKILL.md`
- Glosario de personajes y términos: `C:\Users\USER\Desktop\MANGAIA\skills\mangas\noa-senpai\glosario.md`
- Perfil tipográfico JSON (fuentes, caja, interlineado y trazos): `C:\Users\USER\Desktop\MANGAIA\skills\mangas\noa-senpai\perfil_tipografico.json`

## Páginas pendientes

| RAW | Tamaño | SHA-256 | Archivos a entregar |
| --- | --- | --- | --- |
| 001.jpg | 1200 × 1600 | `fd55f9341022017d7964c265704fdd9c776ddaa5fc7b7fb686bf3acb8f93a0b4` | guion/001.json |
| 002.jpg | 1200 × 1600 | `1dadd08cc7aab1e6310ec0111a9ff5558eb6272d197f58fd340d0811ad973b9e` | guion/002.json |
| 003.jpg | 1200 × 1600 | `b9a8f8f283be90cd4c46e4ace293873b02d436f68a7d7faf5622e06b4702651d` | guion/003.json |
| 004.jpg | 1200 × 1600 | `63f05756866e6281b0ebbc02ea3b4111ea91b31d6166cf5f6e7d0651432baa4e` | guion/004.json |
| 005.jpg | 1200 × 1600 | `8997eef867c43707d11258b60918eb30e8520fc129c31066953916782a9646b4` | guion/005.json |
| 006.jpg | 1200 × 1600 | `84bdf05144040fa6f9d82cee371dc389ffda75491f4ed2d7f27225a4f21a28af` | guion/006.json |
| 007.jpg | 1200 × 1600 | `7a6f6ebd8e5ab413d39202eb82f410d84712ef7f3050195bae96a0312e2deb89` | guion/007.json |
| 008.jpg | 1200 × 1600 | `ca7ca87fc38d5d89afe195ae5bbf068351d723cca622038ce4bc4d77d59f7eb0` | guion/008.json |
| 009.jpg | 1200 × 1600 | `b7af0f8469c011cdb806268c4ac4ae9fd22faf9efee55a60b63cd2db9c9ee77a` | guion/009.json |
| 010.jpg | 1200 × 1600 | `0dafb1e90cb30716fe53008ee36ab63d89a362bbef1009dac2aeb060c2badaec` | guion/010.json |
| 011.jpg | 1200 × 1600 | `966fa868f54f7aa3cae38e23dccd224cc0bd8f4d6bc0cca0f3c0ca0eb81a4ab9` | guion/011.json |
| 012.jpg | 1200 × 1600 | `93b225f2360ce9d79495f77e040f2a7e6d22f352ea141bc17266246655ab660e` | guion/012.json |
| 013.jpg | 1200 × 1600 | `71a9734af1f92724baa9df8478fd5da6c16d76733583f7cc064ce8440876251a` | guion/013.json |
| 014.jpg | 1200 × 1600 | `7e3321663aee7575eb25aa44e9a09d8c4fd317ccae2a51f050e48532d13a7ae3` | guion/014.json |
| 015.jpg | 1200 × 1600 | `b8c98fcda88faad3074bea828c00a29e4e6633cfb07df3872722c49a9a07013b` | guion/015.json |
| 016.jpg | 1200 × 1600 | `5f3679ea985823f5a35424300999ee976a20081ba03ee56339d80d4fb241e819` | guion/016.json |
| 017.jpg | 1200 × 1600 | `b4a82888b2493148dbcf9f2c51276762ba6592379741a9d819e660e30bf81ded` | guion/017.json |
| 018.jpg | 1200 × 1600 | `b25496c4ceed9bdba76f54aea0ae0090c4d3cc3f7a567af9066800813e1a1e63` | guion/018.json |
