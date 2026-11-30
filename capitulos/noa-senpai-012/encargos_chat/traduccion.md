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
| 001.jpg | 1200 × 1600 | `483db4db3bd4d0fbea463e29de4b76c79fe0c2d9f15aaeccea139f0597184f52` | guion/001.json |
| 002.jpg | 1200 × 1600 | `576cc2f1b4667a56328f33c7ea6aca8c81c2e01164157e5d2a576d021f384dfb` | guion/002.json |
| 003.jpg | 1200 × 1600 | `66980966a90cc8b394c30f559477df2f4e947f0e9d00af3231584445156f81e0` | guion/003.json |
| 004.jpg | 1200 × 1600 | `f17cc197ad1fe2abbb598a32ecae8bf8f369f9a2557b30749add4db5fe4baf61` | guion/004.json |
| 005.jpg | 1200 × 1600 | `d82df169267037b1d13b4e14dd743ac81b87bafde3d987e3ba0d3f292dc849c2` | guion/005.json |
| 006.jpg | 1200 × 1600 | `296787cafeb3315031c84d6d81f7af4b3e62737e4dbc89a610df717a97eeeec8` | guion/006.json |
| 007.jpg | 1200 × 1600 | `f89642d80396f527936fcb3de3167b563a0043e8a8fa709764a8bced6b80f20f` | guion/007.json |
| 008.jpg | 1200 × 1600 | `66b0519de296eb9db23f950baa30f0a03de6b14264284966bb7f673967b95ef1` | guion/008.json |
| 009.jpg | 1200 × 1600 | `6f9e13adbaed6fa7dbcd0158eb923e7643087536b19362b040aabe60e3cb47a2` | guion/009.json |
| 010.jpg | 1200 × 1600 | `947033cc56d06e515f2a7d5df9a09f1a0ee0227ab6bdab4c747dfe1887db83e7` | guion/010.json |
| 011.jpg | 1200 × 1600 | `97bafcb8283786c30e0ff9fe08cfc1e67a15f53ebeca8555013e14be774bf5dc` | guion/011.json |
| 012.jpg | 1200 × 1600 | `f6553daf4f11dbd3a8f8dc2fa13c19a798614dcc161dfdad317a31694b72d8d2` | guion/012.json |
| 013.jpg | 1200 × 1600 | `9ce445c363afeb2ffbba74c70f8b6da220d28760de025c91e66c629506075ba7` | guion/013.json |
| 014.jpg | 1200 × 1600 | `c8fb1a442b37b230f070dabc6a71e7036a0932163f0a647f435bd20ddc3682c3` | guion/014.json |
| 015.jpg | 1200 × 1600 | `a9295487887e769d7f16d8c003d1db6c79a26fd49d6eb5056ac409741df64c07` | guion/015.json |
| 016.jpg | 1200 × 1600 | `7d39c5ef848e6ea3670828c55fd603fb1d38a6f12f7baa186cca9558bc36d44b` | guion/016.json |
| 017.jpg | 1200 × 1600 | `13c894cee7c031638973db324f91e6b21a599defac3ddbe231b79403426ffee0` | guion/017.json |
| 018.jpg | 1200 × 1600 | `9c06747d8df7db92bca2c6b1a6459d792fb36100a394e7ac239f16930706dc15` | guion/018.json |
