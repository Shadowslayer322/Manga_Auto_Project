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
| 001.jpg | 1200 × 1600 | `d1f755bec85f97df858deddbd66e2934272a8aa830fd8964c22dc22bc5535b8e` | guion/001.json |
| 002.jpg | 1200 × 1600 | `e5901a2d591c8646c3a11dacd7ac2f146f45b802f313599d73f643bb6c9619a0` | guion/002.json |
| 003.jpg | 1200 × 1600 | `4193006874a60d8cfd518a2bd31627c7253dcbfb44fab791eeae70692a99c515` | guion/003.json |
| 004.jpg | 1200 × 1600 | `80567321ec7da0d697b645b1664c1e95367d71d7f83ae286394fe0688f24bf50` | guion/004.json |
| 005.jpg | 1200 × 1600 | `060d293472ff6f6fb07457e69f304b4b9be07efcdf7200322218ab6883c37421` | guion/005.json |
| 006.jpg | 1200 × 1600 | `549e4bed0978b9ae5d49e88566a126a1fa7172a651cb60743396fdd2189573e8` | guion/006.json |
| 007.jpg | 1200 × 1600 | `6e1dac548643648851a287bea99ea8e9b4b3a0b074f7dd518bef9fec2fb0ad62` | guion/007.json |
| 008.jpg | 1200 × 1600 | `00abfa5f0fe3440f51a95ae76a772e429d4df0779ef7cd09608dfb53677fed7d` | guion/008.json |
| 009.jpg | 1200 × 1600 | `66ae4a39547c07572c33eb4ac28f4dc84c79d2c56be222011dc800de3adbfa61` | guion/009.json |
| 010.jpg | 1200 × 1600 | `def92b76ecf357ee83729325c2dbb5dd75b1b7596d87239ac7de8b7b2f3a68b7` | guion/010.json |
| 011.jpg | 1200 × 1600 | `2cd186886e75d4ac8a2ce394efc9f4a98decf75a2a2d092cb7cf61bc55fe9712` | guion/011.json |
| 012.jpg | 1200 × 1600 | `433c169bb4ccdc6ea25bc78be6307931ec3ac2b404a994590440224536fb57f4` | guion/012.json |
| 013.jpg | 1200 × 1600 | `379e09c1cea1ef673c34e02d6c27ea41cf1ec1d6a38f85ad794fdd22554df71e` | guion/013.json |
| 014.jpg | 1200 × 1600 | `d52d932c95c29360f2c398940765e15b8b069cad20fdbf323355358a04967b07` | guion/014.json |
| 015.jpg | 1200 × 1600 | `5f8aa3154a2d9295bc8b1647461cda53d4d0e4a712a17eedff59b05f3bad0ae9` | guion/015.json |
| 016.jpg | 1200 × 1600 | `cb33663a07cb8c53c1cf3809331ba4051c28eb08f0059e99dc809ce8b0fa513b` | guion/016.json |
| 017.jpg | 1200 × 1600 | `ceedcaf2dadb6d9a1e455c751ba539dd09c8aae262918ab6c8fa1307b8e13a4d` | guion/017.json |
| 018.jpg | 1200 × 1600 | `f2d50d05f3b1211fc1c7b20b7f5e3a3b12eff13ba6cffac2c8d2f071075e6134` | guion/018.json |
