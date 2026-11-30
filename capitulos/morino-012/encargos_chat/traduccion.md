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

## Páginas pendientes

| RAW | Tamaño | SHA-256 | Archivos a entregar |
| --- | --- | --- | --- |
| 01.jpg | 1402 × 2100 | `e0e04021ede0568bf190c991d3ab7f46a4669595fa3c0f00d36887f8b8f03445` | guion/01.json |
| 02.jpg | 1401 × 2100 | `ea10c7da318e761729bf019812da0c2b30608c7a594e3cc66e77d68af1ff85c2` | guion/02.json |
| 03.jpg | 1401 × 2100 | `b5ecc57014e9b8ce97e1e5ffc629c1bc6ca9d785b98f85cb6005c988f7288a30` | guion/03.json |
| 04.jpg | 1403 × 2100 | `6566d3463904ac8b45d1d360b1c683971fa5cc9c39b4e82f22e79f6d315b69a9` | guion/04.json |
| 05.jpg | 1400 × 2100 | `b97124c78a7da86479527f400d95d367b762418e203e2c9ded45c840c4634790` | guion/05.json |
| 06.jpg | 1402 × 2100 | `e762bdaaab9c7505bc92c905162d79707db0e380eec8bcf0150e9631ed83f5c1` | guion/06.json |
| 07.jpg | 1402 × 2100 | `ab90876f324c8d268be5813f90a26f0501a27025572b6f3f412a694230a19edf` | guion/07.json |
| 08.jpg | 1402 × 2100 | `b2fec9e485aa819f559c4c2a34cb6a6ce4da1a14f6434b7b47d612b73792f087` | guion/08.json |
| 09.jpg | 1402 × 2100 | `927a6475af5a228eb54379ad747a36f9a3311a7957a029c4ccccdb75a4f6387e` | guion/09.json |
| 10.jpg | 1402 × 2100 | `b143f19e95cf393174486ad06ca2e45171b9bbeb3524f4ad3ba047d0e32826b7` | guion/10.json |
| 11.jpg | 1402 × 2100 | `ade8332cfba969825731f88dfad5555ff2836b981b7375cf93665d2553d5ea50` | guion/11.json |
