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
| 001.jpg | 1200 × 1600 | `fc964d96eb8b26d068f23aad62acba78d9d1ae16c48e47ae82b3bd36af96bea0` | guion/001.json |
| 002.jpg | 1200 × 1600 | `8a4cc87c25692fadfdc8f6e7facca42b31b415266c366013bf41272b68f6eb1b` | guion/002.json |
| 003.jpg | 1200 × 1600 | `e8de3e3c804323490404b52dea048d4188fa8d7e873bd317e19656c509aa54c2` | guion/003.json |
| 004.jpg | 1200 × 1600 | `e38f34d86b54459cf09c7437224ee0efa49801cff6de385a9d3859719c868807` | guion/004.json |
| 005.jpg | 1200 × 1600 | `7adf35078b120c7f12fad46d3b2b1cb83ca51b0280737bfea22a4580dffca27e` | guion/005.json |
| 006.jpg | 1200 × 1600 | `94e4a23c3d19054f407cfd99d1f318de661d75929fe637a163e10be38f873f8e` | guion/006.json |
| 007.jpg | 1200 × 1600 | `03182de7f3c7f7577a16db9ae6fa6641bac6a3684285d7f775cf2f065a0364f0` | guion/007.json |
| 008.jpg | 1200 × 1600 | `565aa6b1bf41b83c6c40c579a3c64fa7dab41a9fc43b5dcc74c4136f78b35758` | guion/008.json |
| 009.jpg | 1200 × 1600 | `1e807989c93a9fa402e768a9abd8b3d607cec9c0e502c6bf03fdb0dee6552410` | guion/009.json |
| 010.jpg | 1200 × 1600 | `65d22e0b54a512d6b49b424264afe4464d78c68a92d5238fe43da228ca6fc817` | guion/010.json |
| 011.jpg | 1200 × 1600 | `dca3930301855d84364fd48e380eb4b0b6c753dba9e0025396a0da71d7511f0c` | guion/011.json |
| 012.jpg | 1200 × 1600 | `4f7ea782d4782d6630bdf96e567f0de27012072a2122727cbc1eeda79962ec3a` | guion/012.json |
| 013.jpg | 1200 × 1600 | `937ec22b93db20963b621f56ed9762ec3d4f2cbe05f57535a66308bda923f130` | guion/013.json |
| 014.jpg | 1200 × 1600 | `46607de615c9765eadad081c127857d7721c269cb41f7aebfd6076c62329891b` | guion/014.json |
| 015.jpg | 1200 × 1600 | `c527e7424e2545eaa3b5d88bbf194282a58409c3dab4f16c894e508f9e5956b4` | guion/015.json |
| 016.jpg | 1200 × 1600 | `2a2c24111a594b9db01bac028dca92a915897c68dbea841d6b3b108e3e8f3575` | guion/016.json |
| 017.jpg | 1200 × 1600 | `5d4c9a0591da74c832c1bbed11e68090e0288eac90c8be15ff8515f99c5b4961` | guion/017.json |
| 018.jpg | 1200 × 1600 | `088a2a8df9561d7b7264137121af417ec4b22023461f31ab0bf48ef66ea3394f` | guion/018.json |
