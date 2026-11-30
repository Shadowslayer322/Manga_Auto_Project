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
| 001.jpg | 1200 × 1600 | `f6fd21565a196b0741a6295d008c34dcc6ae6cfd315a8f47e37200fbc54ae5e8` | guion/001.json |
| 002.jpg | 1200 × 1600 | `5f4198cc0f0bbf9daed168d7232b15d1711a72a438044aab7ad02078b3143f57` | guion/002.json |
| 003.jpg | 1200 × 1600 | `39ce0ef8ad9d0fe0959d89bd85bd70c92305daa515cfdb3a45582edf87bc7503` | guion/003.json |
| 004.jpg | 1200 × 1600 | `85fd34aad63e21e6633e129859b05964fbe8eff9597f269ca97e2967a6757928` | guion/004.json |
| 005.jpg | 1200 × 1600 | `cc7ff662ec572fac7af87bfd9f7644998b8de664d2d2e7e884d5b49b6d4f58fd` | guion/005.json |
| 006.jpg | 1200 × 1600 | `47b0688283e6e8d95206e8eb0158e316926fa35cced741ac71971d273349084a` | guion/006.json |
| 007.jpg | 1200 × 1600 | `3d3c9a2d6858c7a4a04276af6d8b56ca9bbe95ae97f9a8bf08d344da219b6492` | guion/007.json |
| 008.jpg | 1200 × 1600 | `58153ee298ab2f2b47212c832e5857cfac8d3c4f5a4b06335428a337fd4ae8a1` | guion/008.json |
| 009.jpg | 1200 × 1600 | `cf9a78d668f72984f53bc379de407bded893a3c1b35e171dc9c7b4077fe715c4` | guion/009.json |
| 010.jpg | 1200 × 1600 | `654ee03ca909264acd3b5045e73eb6cf688fd672da9b3ebfcd63b94a9a221fb9` | guion/010.json |
| 011.jpg | 1200 × 1600 | `a07db7f3670ffbe8f0abd4b724c7be109f2da828e8dd5908ce958e43f71e277c` | guion/011.json |
