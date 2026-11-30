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
| 001.jpg | 1200 × 1600 | `88b0e78850cd36edd08d107aeeeaa30461074aea7bc655802747ea8d46858eec` | guion/001.json |
| 002.jpg | 1200 × 1600 | `9d2aca1bd915aa1e40441c4091515ee9da3a86ed137d39313a38ee3a07a05c04` | guion/002.json |
| 003.jpg | 1200 × 1600 | `65565b85c31d5aeb52a781e33feaf0998a872a74ad1caf0725abb9ea23b99642` | guion/003.json |
| 004.jpg | 1200 × 1600 | `e8fcf6c2c69c5347456cdead013b08e0ad0a9f3dc14dc6760b1f6a4ab155f35d` | guion/004.json |
| 005.jpg | 1200 × 1600 | `23186e1cb5e7e30459b1a526a7a096cebe09150733def861828a16a567c4727d` | guion/005.json |
| 006.jpg | 1200 × 1600 | `fac7ca2dafb63e4c84a37b6bb8c8e023dd081b720537dbeca8847b0e5d4fa799` | guion/006.json |
| 007.jpg | 1200 × 1600 | `de2bf9fc32427605ff4559335be30b8cf5ef1ce2469162e0716bc9e2d2450e19` | guion/007.json |
| 008.jpg | 1200 × 1600 | `ade1e3c834d7b07fcb50f3c0a52e589cab492b867702416bb02692053dc80264` | guion/008.json |
| 009.jpg | 1200 × 1600 | `57b839f847ab91eaa7defe3cbddd8795fb50a13681645b5ca539bfeec86e221e` | guion/009.json |
| 010.jpg | 1200 × 1600 | `83c2d9d2bd9408325692a92d1453e7a88740240844ef5a71308d17dd610e1683` | guion/010.json |
| 011.jpg | 1200 × 1600 | `853ed890b8f455675932063739b3047272f9241986f2c59803b0401a5154b33a` | guion/011.json |
| 012.jpg | 1200 × 1600 | `ffec96ea9872557cd33c81516125db6d2b2ea24a507b33bb3c48d378713330fe` | guion/012.json |
| 013.jpg | 1200 × 1600 | `0678b2430cf0aaa8a257dc84d9b9263955edecce0c6beee2fb15cc83f7d5eace` | guion/013.json |
| 014.jpg | 1200 × 1600 | `a7b01335dec88a9cdcf4ae6d8aaa6c45a1e316588590b7d12dfd729a0d09dcca` | guion/014.json |
| 015.jpg | 1200 × 1600 | `9d1af721e0569845c58042bd6ea616653b16352bf43ad6394f8e19dc5bba8589` | guion/015.json |
| 016.jpg | 1200 × 1600 | `aa0cccc019819984ccefec6aa52684e709dd34ed6600f6bc06905e99b116ca2f` | guion/016.json |
| 017.jpg | 1200 × 1600 | `33c39ee23c09cebcf1c3a6eb8c4d2d2353be103f068df81b638fe637a6286c2a` | guion/017.json |
| 018.jpg | 1200 × 1600 | `e973a3ed601cbb2c64211f22bdc02ffe3cac2ec8a4f8177c68576aa473036eb3` | guion/018.json |
