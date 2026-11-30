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
| 001.jpg | 1200 × 1600 | `580dc3c3c482513141715b933aa669d647ba84ab9ce210de27f39e7f30f2dc4c` | guion/001.json |
| 002.jpg | 1200 × 1600 | `17e63ac56a2277795ee22e59003c026829f4af7a255dfe73c40dbd4fd8ea063c` | guion/002.json |
| 003.jpg | 1200 × 1600 | `408e211f824f21b563596272a2a99237207712d9eb899b3b3fba21795270c035` | guion/003.json |
| 004.jpg | 1200 × 1600 | `5338be0f93fab7e22f129f35964a35718dcc6120f8e9bf40336b8f3fe3bc0e88` | guion/004.json |
| 005.jpg | 1200 × 1600 | `a8134cb0482aae9bbf3f151841cf5054e28842b6b2532a3d923dc3cb0afc2e7a` | guion/005.json |
| 006.jpg | 1200 × 1600 | `4d4c5c203146ba4ffa70fe94f8e19f72f56eb7d2b0254f850eb4fc3bd62f0232` | guion/006.json |
| 007.jpg | 1200 × 1600 | `c8cde270db3b468a7088d1d2f251c9c0fc0db33e12241d66f9027ac4397ad6b4` | guion/007.json |
| 008.jpg | 1200 × 1600 | `d7512cdcc7673857c9f0bc49d5366b1792d3820ee5d99bc901d0e46801ac7785` | guion/008.json |
| 009.jpg | 1200 × 1600 | `c639add34bcd8426d5fe76c5c9b8453db7e496e40aa929292c8dae03ab507fc6` | guion/009.json |
| 010.jpg | 1200 × 1600 | `b48eb76b384456c7e2fa38a6bb077eccc3d873c1ee72423000f9ac9347bd6596` | guion/010.json |
| 011.jpg | 1200 × 1600 | `b9fc0068a93dd086a12d51225b1d4fdeb76359d5ea6b596b306012a54be610ed` | guion/011.json |
| 012.jpg | 1200 × 1600 | `7a5431488bef25400a079e31daf9d2c9049345ac5f46e54f47f7c005aad1836c` | guion/012.json |
| 013.jpg | 1200 × 1600 | `985296ec14c41c4449b3be6f5a52ccde0ab5785101335f2ed73bdc70e9cb8c9f` | guion/013.json |
| 014.jpg | 1200 × 1600 | `6044ea293afb5684dcd435e11ad007894040ed208c744c3a55c2952b98cd12e5` | guion/014.json |
| 015.jpg | 1200 × 1600 | `84ee0fabfe89f405fc62d992418c1fa3e34f48148fa1e258685b0ddf60307a22` | guion/015.json |
| 016.jpg | 1200 × 1600 | `e1fb1be558e70a3cb6ae4a68e296bdb31d54f17e26f85adcb38ed22a3c84d0d8` | guion/016.json |
| 017.jpg | 1200 × 1600 | `36826bb1c16f2cc6826ebca307e2e3d8bf0d37f19b9d413b81a590d0e8e67f82` | guion/017.json |
| 018.jpg | 1200 × 1600 | `83c9c77027ee41f5ad8fcc6966ba0f56db9c9a0c3394e7e360a5cb5b9a8ba936` | guion/018.json |
