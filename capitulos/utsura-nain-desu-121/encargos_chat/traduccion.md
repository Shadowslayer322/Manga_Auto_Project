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
| 001.jpg | 1114 × 1600 | `63dfa4165c8c49fde1edb0cb7d47e98334ec5f6b96d067de9c4ba76a1f79be90` | guion/001.json |
| 002.jpg | 1114 × 1600 | `6851c418b68c30f41df288a5eb6b791750c4260290371954c1f5e77cf82e3d71` | guion/002.json |
| 003.jpg | 1114 × 1600 | `3ac23181d48ccd94a934d6a8d29f57e0ae8fac1cc6e10bd5a5a28faf89c3bf4b` | guion/003.json |
| 004.jpg | 1114 × 1600 | `b04f954204fa478ecf6dbf65602c25feb8b99a85d1b16c53b2e9803b6b5c6d0c` | guion/004.json |
| 005.jpg | 1114 × 1600 | `c9eede4f02ecaed744c9a78541ed385c3296e0933c854c8d4244f249c632f094` | guion/005.json |
| 006.jpg | 1114 × 1600 | `9be6a6150c1b21968489fcf4f80941310fde57f5ba1ce7c4a3d37235c548d8c6` | guion/006.json |
| 007.jpg | 1114 × 1600 | `1384ebd7d6fae3b46397c29b6711a0e5f27896608dc597e6ccc6105e87203a6d` | guion/007.json |
| 008.jpg | 1114 × 1600 | `c985ecdc92f2550bf85f8a32ce41fac1099a0a89a222f83da3d8eced947216ff` | guion/008.json |
| 009.jpg | 1114 × 1600 | `92faaa7cbe6c5b80ef1f4f7732bbcecf61f6ec736edd4bad40514f8e69ec653d` | guion/009.json |
| 010.jpg | 1114 × 1600 | `65857653b220ec4e07e2ed0b3853436c08516a09cf87dde2b497567d7c312072` | guion/010.json |
| 011.jpg | 1114 × 1600 | `77ab5c13386f7a73de1008623c7e34cb5d13a8996de5b6c9ae317c1a1c106756` | guion/011.json |
| 012.jpg | 1114 × 1600 | `574e33f2bc86f56ba3e0f616808d941d8b0f688e4c8015ba955c625dff2ed165` | guion/012.json |
| 013.jpg | 1114 × 1600 | `5e18056c55f44122b568bcc7e57366102a12245ba22c47da1b80a7c01ae09846` | guion/013.json |
| 014.jpg | 1114 × 1600 | `99bc7d5393d1dc6b3efc34b0ec9a0d9556860d237ed1d7fb36e347ab3d8e4ea3` | guion/014.json |
| 015.jpg | 1114 × 1600 | `442c0817555183fbc42feff9d1166ec68c19c6d341c080524cff27b0d5db9c43` | guion/015.json |
| 016.jpg | 1114 × 1600 | `6400498bf4e222f3c9395b732dc5e2d19d6f1cd4c650cbac62d30d32f6223c05` | guion/016.json |
| 017.jpg | 1114 × 1600 | `ca95cb365c1a82a7d6e156098c4b6e07cc952b68f2cff10431272a1abceff4e2` | guion/017.json |
| 018.jpg | 1114 × 1600 | `1eff9521fd95399ebc65ca7b4315dc36c684cee23ad5786fae317abb522ad594` | guion/018.json |
