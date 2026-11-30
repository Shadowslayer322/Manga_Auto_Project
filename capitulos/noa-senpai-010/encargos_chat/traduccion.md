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
| 001.jpg | 1200 × 1600 | `8d0eb8ede99eb02fbdf4d6e019050f7c3b1b8a284c6311aa71f98323077b2796` | guion/001.json |
| 002.jpg | 1200 × 1600 | `cfd305a57f28e70e18ec63efde540773fefb71c2811547d0c8fdb95327dcbfe6` | guion/002.json |
| 003.jpg | 1200 × 1600 | `8fb00d341ae2954f01294190ac0b7ed4352d7bf882a43513b9900796fa1a357a` | guion/003.json |
| 004.jpg | 1200 × 1600 | `2a336ee6c5e065f4f2da0f69de01fc264e12e3a98b4875f992b26c3424873b80` | guion/004.json |
| 005.jpg | 1200 × 1600 | `94094adf4f9ca6a4bd4c06ed6de9545f4b24b65c2b2d75c92aebf590a4e402f8` | guion/005.json |
| 006.jpg | 1200 × 1600 | `39c1a8c945f710fa248d868c6cfbfba76815870433e7aea91ef38de3a70eed12` | guion/006.json |
| 007.jpg | 1200 × 1600 | `822254c725b8607bce6a1f1e472a0443a008796ebb9b1086a88fcf95914d3039` | guion/007.json |
| 008.jpg | 1200 × 1600 | `bd897689431d1a85392c0bf59bef0d3e340a7b67ee51e0cb435cdcd37d9a1529` | guion/008.json |
| 009.jpg | 1200 × 1600 | `eeffa13261061699ddcea949e8dd239b0760830f539e299c6add412def182e19` | guion/009.json |
| 010.jpg | 1200 × 1600 | `0a78f1984d24b34d1a2bea9016699ce3b17e014b22fd3bb1306046f018e1180d` | guion/010.json |
| 011.jpg | 1200 × 1600 | `56252fcdc63c6099ba674fcf11d7db415c620dc83835a17ec107b8b690a37e2b` | guion/011.json |
| 012.jpg | 1200 × 1600 | `cd779cc34b8fa55e0f291525ce375eabb07e72b4d592d8d2786d6e997cc38ac0` | guion/012.json |
| 013.jpg | 1200 × 1600 | `232fb937df3618eeeda7c3a3553146d1866aae0e49e6ba0316189ad78820de04` | guion/013.json |
| 014.jpg | 1200 × 1600 | `e26d6f9f671a5b6c319a4e7dc0e06b99f5b8410bb575c9668863d63999190752` | guion/014.json |
| 015.jpg | 1200 × 1600 | `95589c6eb1878a1694ec01d7c8b6c267140bb05c16f0e0a5e58be34ad8d101db` | guion/015.json |
| 016.jpg | 1200 × 1600 | `4a24397c4076b0bce247b33cdc879fcae0524fa4c5ae1d8b7b623f9052714e2d` | guion/016.json |
| 017.jpg | 1200 × 1600 | `91ca2bb69f7925fe36e8911c49bcba5624cf7e42d7f8b9f6176d07a168c9930a` | guion/017.json |
| 018.jpg | 1200 × 1600 | `3ec623d2cd0a5332a013e57a8ced8aa5e04641a69c1bc1f21c33fe6e8ec87fc4` | guion/018.json |
