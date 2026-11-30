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
| 001.jpg | 1114 × 1600 | `99c02ba9b2115f1bea23169772c4b0c77cddffd7c3aad7b135add4d6c79df8f0` | guion/001.json |
| 002.jpg | 1114 × 1600 | `7e1e1c5b391b7f2ded4f5cb869c058bccdd0530279908110162eb0b9510d5b53` | guion/002.json |
| 003.jpg | 1114 × 1600 | `9724780244f45f0a232c7417ffda107e2614b361aca38c38e68abda073b8d5de` | guion/003.json |
| 004.jpg | 1114 × 1600 | `a0e682927ee845477b40864a573713cf09f9fe204f24ef10b01d6858c36a6cac` | guion/004.json |
| 005.jpg | 1114 × 1600 | `0f2db58b432383a871fc36d14e15f6ecd32f105c8bdd855b07689286cf5c0b96` | guion/005.json |
| 006.jpg | 1114 × 1600 | `2655f4ae955b1bba264d827a0ed28b38366f158ca87e217b15d6fcfc1787d34b` | guion/006.json |
| 007.jpg | 1114 × 1600 | `710a0c34f3d09935eb5779d87bbac583830813e03f0aec0823189e40c8288862` | guion/007.json |
| 008.jpg | 1114 × 1600 | `3258d226c7d3f30ab97f410a0a29ba5b308426c8abc28166b8daa327f8a8773f` | guion/008.json |
| 009.jpg | 1114 × 1600 | `2d4dfeecc053ea735a04f1cb99cea9624aa8afff6779b985d72dc9a896cbf05b` | guion/009.json |
| 010.jpg | 1114 × 1600 | `50dcfbea60fd263cd139513af2f852446f6c26170e86e64389efe9294ac8d92c` | guion/010.json |
| 011.jpg | 1114 × 1600 | `72e64aa83f985b419449046f8bf0c9f1cc69f58f604df8e9a3337b60e5a0e293` | guion/011.json |
| 012.jpg | 1114 × 1600 | `597e4fef0f98d4dd19970d5b2d6741c425ffcc9bcc1ca739ec4e05bea969ff08` | guion/012.json |
| 013.jpg | 1114 × 1600 | `9a011a5365e9cc6b98db785594b39116117d5d68d103afb6091403c94e523707` | guion/013.json |
| 014.jpg | 1114 × 1600 | `1eded193a068700ae5bdcb24612e27b59281f02a5555d025d7d9fa08e75a74c0` | guion/014.json |
| 015.jpg | 1114 × 1600 | `8020745f1600b0f1180962cff82a311b33efaf41aa454df2bebc239c13e9af2f` | guion/015.json |
| 016.jpg | 1114 × 1600 | `f89b051469817b5825b690a8a939688366a7d83e85d1abefd9692bc02ca0e665` | guion/016.json |
| 017.jpg | 1114 × 1600 | `89bb355ae2ed627189690948806b20929331699562b8b71868376c4128a0bbb2` | guion/017.json |
| 018.jpg | 1114 × 1600 | `cd760727af09c21288c8ccc2d3e497be161041a5c6435041363ee01dd45c835f` | guion/018.json |
