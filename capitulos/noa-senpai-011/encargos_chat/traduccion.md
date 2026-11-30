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
| 001.jpg | 1200 × 1600 | `a2449f83dcbc13c6f838936c792e73591cade083da31f96dcd6862c2c79ae663` | guion/001.json |
| 002.jpg | 1200 × 1600 | `add2d96c2b86fffe4525569bde7cb1fcabe22ac1272da2404635d5306e0a0331` | guion/002.json |
| 003.jpg | 1200 × 1600 | `e68b70ddce0740d191a24418118d3b30f9a92b31ebf6669231063ecce165cdf7` | guion/003.json |
| 004.jpg | 1200 × 1600 | `f1388dd50d48c9b14f03d766524420bfd4f2d6caad1a4808143a8adfaa86f638` | guion/004.json |
| 005.jpg | 1200 × 1600 | `be1d27eeb5331b377da338e6a83e1a77a44fd5efdd96dbe6a3e3e48ad9f0c5a7` | guion/005.json |
| 006.jpg | 1200 × 1600 | `7d755b8c0603e93912dad7b258b1153728a27d735987fd52b42cf46678a45794` | guion/006.json |
| 007.jpg | 1200 × 1600 | `673d0dc78d89863be08eaf5ab7f5be422bdbf71bbbae6b0c57f1b1186fb751b2` | guion/007.json |
| 008.jpg | 1200 × 1600 | `b8be7a8503a732d0962d0551f81a25fa714cb9c1cff4bfa8b55128e4b01ad8d8` | guion/008.json |
| 009.jpg | 1200 × 1600 | `76b506805e0342b032c1816788d632d5337c8908ab283e604e6c41a8f414ec78` | guion/009.json |
| 010.jpg | 1200 × 1600 | `b37bb35fa2180e5c277621caff48ccf6dd0d2bee97bc7c486e174ccdf092510f` | guion/010.json |
| 011.jpg | 1200 × 1600 | `e4643398a4104a3512d9898a0e4089951b31278c2c21ffb858f662c85bd00c1f` | guion/011.json |
| 012.jpg | 1200 × 1600 | `2ebad1ff54922087471d2fe04d87707386f82a8f7ba1ed2562e08ac853cf05ed` | guion/012.json |
| 013.jpg | 1200 × 1600 | `2c6997a3b628c74df8a9ad21b68efb490bf5ba721b31e36c58bcac44f3b52190` | guion/013.json |
| 014.jpg | 1200 × 1600 | `3d70c6ec198e5bcb46c5e05d0b62f2d4bcbdf18038ef639c5f8b4243543440d6` | guion/014.json |
| 015.jpg | 1200 × 1600 | `95f8768d6cb5ff01dd96be6001d42a6a37f5a6b1d11fe384fe86be9ac7710b0a` | guion/015.json |
| 016.jpg | 1200 × 1600 | `ae82489d095853e9824bcb48ea7e77d2342045d2fba89d48033015f688845057` | guion/016.json |
| 017.jpg | 1200 × 1600 | `124adb5bcdf73d06f95ab18de2c454731106b99d8cc7e114e761ddbef46bd2fa` | guion/017.json |
| 018.jpg | 1200 × 1600 | `70439226eef3f11f5521de38a96d0f27dd0b035dff3a15566ca507084955e996` | guion/018.json |
