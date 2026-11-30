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
| 001.jpg | 1200 × 1600 | `309818718c0fa2ad164b37fbd3acc55a24d2ef25ec1980719d07ed2af7d12c7b` | guion/001.json |
| 002.jpg | 1200 × 1600 | `38040b3c1ce9db329a57bee14425f73983112ff60aed140600ba2a1bfb005434` | guion/002.json |
| 003.jpg | 1200 × 1600 | `462be1c20ea04f4646f20b24f4ad3620736a05ad71c99cd3bf3d94fb4e446be5` | guion/003.json |
| 004.jpg | 1200 × 1600 | `784f449e5df5b98c8cb04a9b8252e03feffc356071ebc3775a6239b7eacfc56d` | guion/004.json |
| 005.jpg | 1200 × 1600 | `c118b3896ce2e4e0e9e22bad5e8c2eb3f5f2752f5620062b0d77eb710270e888` | guion/005.json |
| 006.jpg | 1200 × 1600 | `2b71f16a64741bf8cee2c6253e5f43f90a0a4775a8ac4488d3d1666f52cd800c` | guion/006.json |
| 007.jpg | 1200 × 1600 | `64ad862ba6590199b5fe5a38be9729cfbaf1f06b316fb1747c8b34fc073a1a34` | guion/007.json |
| 008.jpg | 1200 × 1600 | `74907cca2376b2817e29a375ea00289714639690a4663147303fbb8942855845` | guion/008.json |
| 009.jpg | 1200 × 1600 | `679610193bcccfb9bdc01dff941a4e167470a55756a673fa27b5c23705af74bd` | guion/009.json |
| 010.jpg | 1200 × 1600 | `814215a8abd896a13b6a78199a519e32007b05e38ab5693094a8b5c41bd16cc1` | guion/010.json |
| 011.jpg | 1200 × 1600 | `c3087dc308cb76f6f718bbe511572f74ecc5fe153ae2b1c05a94135c6eefe6c8` | guion/011.json |
| 012.jpg | 1200 × 1600 | `d5a4c3252e5bf0923775d6d101ad92faadc34a258be896f0bcc00c4d2898108d` | guion/012.json |
| 013.jpg | 1200 × 1600 | `2cb403fc9aaa1143677ecfcf944f688c9dc91824fe362248c4d177b0bd0c22f1` | guion/013.json |
| 014.jpg | 1200 × 1600 | `4e470b4dde4f4ce834b9f38b48783a90124916575a942ef2e6f7a0d79ecdf938` | guion/014.json |
| 015.jpg | 1200 × 1600 | `1f36a2fe1283b7a70727ddce8af3dfb0f916ebed657ba5fe6b244674ae9a188a` | guion/015.json |
| 016.jpg | 1200 × 1600 | `08961022c19aa10c7a9041c8a7c88c9299ee9cf191faa92b43574fce2459eb57` | guion/016.json |
| 017.jpg | 1200 × 1600 | `dd46ba01f74e248a66f6f0094318ffe997fa592e96398cf5324087b23311d5d8` | guion/017.json |
| 018.jpg | 1200 × 1600 | `5c8a7ed558c9ed330d0a9225c75a458b9e6877feba08a38a4c73d7c463061e86` | guion/018.json |
