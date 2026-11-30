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
| 001.jpg | 1200 × 1600 | `06827223c60b58778f7ce7786762b674f2a80a145189968a57fbef8f78a60015` | guion/001.json |
| 002.jpg | 1200 × 1600 | `022ebbb0a4049915c88a6be4ab86aaebee7dcf49b2fa2a465cd7dc4f707970c7` | guion/002.json |
| 003.jpg | 1200 × 1600 | `1ee0070c98a01009a8cbbe154a4586aed49fb72439ec67582fac1b23d602822a` | guion/003.json |
| 004.jpg | 1200 × 1600 | `70870d2f9325427efa48bd6dd46b38a9ac4a884a7f846d51ca6ed3c9cb6ddcc6` | guion/004.json |
| 005.jpg | 1200 × 1600 | `3366749215060936bf819ea0910b06132b55691d4c06992d743169c0f952355b` | guion/005.json |
| 006.jpg | 1200 × 1600 | `60ccee1fd2ce7c7a307f202bc2a145734181ff70c80b6adb9bc5db33bf0a9920` | guion/006.json |
| 007.jpg | 1200 × 1600 | `c67d4e4bc56392f001d309945b023dcd22991fae49ea0b6e1ac9150c33de8e43` | guion/007.json |
| 008.jpg | 1200 × 1600 | `508b11b7e9c541e8ea105a7054c550883a12494ad300470e465518e255ad98f7` | guion/008.json |
| 009.jpg | 1200 × 1600 | `31ed2e3c1c4c1264647ff7f7a3e649719cfe9fd7cc440b33c3f927263581225a` | guion/009.json |
| 010.jpg | 1200 × 1600 | `3a512889521a1eb405559657f8b0e0adc66af17f5ef97b1db2844c553c2e47d5` | guion/010.json |
| 011.jpg | 1200 × 1600 | `e1fb820ddb214ca090f5ff868cae4767828035a5315961c7e9b0cc492f9101a8` | guion/011.json |
| 012.jpg | 1200 × 1600 | `a2a889890cb78fa09c1ee14f24790eeb48e6403060346978202a93901d84d101` | guion/012.json |
| 013.jpg | 1200 × 1600 | `08a89103f537278fbb9696d93ed1a83e43cf23fac7859f384ed99d315203efa1` | guion/013.json |
| 014.jpg | 1200 × 1600 | `bb190e0b69c37c41fcefffcd7c5f84c34bbcb64ceaa27f2b9cb378996ca60ab4` | guion/014.json |
| 015.jpg | 1200 × 1600 | `92bc7406bd9721dc61f4d5c2b5549068818630a4d99570f09834bdff58d2fe16` | guion/015.json |
| 016.jpg | 1200 × 1600 | `f64795bdc2824982c8c398b4a5a12f8e8fbee78914638e0caa33e7d2e7b5a67e` | guion/016.json |
| 017.jpg | 1200 × 1600 | `072e8990ada8124e2fc67e2b3fdb569d5f0d38e13c24e5cf3ce16201d896d284` | guion/017.json |
| 018.jpg | 1200 × 1600 | `98848d3e856a8c4eb569d5c4adad6ed1fdb45638ad38d5df31c58d6e54b1a002` | guion/018.json |
