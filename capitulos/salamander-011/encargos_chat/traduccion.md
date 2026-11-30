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
| 01.jpg | 1389 × 2100 | `93ef2a24f3d72e3fc640e042c7b5fec47cd5309307549a9df258e4d8e55ee233` | guion/01.json |
| 02.jpg | 1389 × 2100 | `2796988220887326939b3656cb2ca9e714b5be1ba8ba8c5b4637259fbddd3967` | guion/02.json |
| 03.jpg | 1389 × 2100 | `b91547e6f576704979b1abf5d901277f62bda065bed95ef88a35e1676f6ad57e` | guion/03.json |
| 04.jpg | 1389 × 2100 | `f2794be76128ca63d2321354c6e78a64eba094aece54bb971476c821c4b2fbdb` | guion/04.json |
| 05.jpg | 1389 × 2100 | `fe7ea7ebd031f883fad2384364d2d775270d64fbd9dd5a45f3944486b33a04f0` | guion/05.json |
| 06.jpg | 1389 × 2100 | `db2e8a7817a5a5e929d5b1298603f86c762047adfa095aa9e3ad6af3fc4adaad` | guion/06.json |
| 07.jpg | 1389 × 2100 | `344153e27c3e90ef25faceb03ac416ac72dddb6c1560acf31166f742fbd3a59a` | guion/07.json |
| 08.jpg | 1389 × 2100 | `aeb3f373649a79a50d1de59d1d21141b7fb3bdc3841c1bd498e06ffdaf1c52c7` | guion/08.json |
| 09.jpg | 1389 × 2100 | `b87d50015239f6db57ddabc5f702fba2927418cdc49b5571bf1d7fe7971b6aa2` | guion/09.json |
| 10.jpg | 1389 × 2100 | `89c7d43f85039fd20e44b4958ff9f554f0873b34449b62564261afea8c2154d2` | guion/10.json |
| 11.jpg | 1389 × 2100 | `28a90a14949797e744a50d2f9a24072ff4488fd383987068851d6c6de6f16562` | guion/11.json |
| 12.jpg | 1389 × 2100 | `c3f2ace47138e702ebf9032cd4cccdbdfe2c943587d1f18da5ad9a9fdf8dcbde` | guion/12.json |
| 13.jpg | 1389 × 2100 | `c02075f5099ac6a64c5989ebcad7dd0bfda2e0a843fe883a5d1fd1bf51cd7796` | guion/13.json |
| 14.jpg | 1389 × 2100 | `8b380183613f1605397d1362fc846380090db92865a8e6e3794ee96b55347926` | guion/14.json |
| 15.jpg | 1389 × 2100 | `984a6d9cb6ac07ffde644b20c406b4654f6299113d84d06984966253de63a980` | guion/15.json |
| 16.jpg | 1389 × 2100 | `cdc356bd0b09c7fe8fb6b5bdadacd54929cc6464caf7b4e26a766cb705938d80` | guion/16.json |
| 17.jpg | 1389 × 2100 | `449e9587c59b8f5d8472beeb8663f1b443817d9e2d8745852559a240ec6acde9` | guion/17.json |
| 18.jpg | 1389 × 2100 | `a9f1dba5f619358f11c68f0c0de735fec76091375ce4e2bf4558c0b26dde4f5b` | guion/18.json |
