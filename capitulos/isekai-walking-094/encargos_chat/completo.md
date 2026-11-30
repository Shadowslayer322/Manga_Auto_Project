# Encargo para crear perfiles JSON de lienzos

Trabaja con las imágenes adjuntas a este encargo. Devuelve un archivo JSON por imagen con el nombre especificado, sin modificar ni regenerar la imagen. Usa las dimensiones exactas indicadas y coordenadas enteras `[x,y]` desde la esquina superior izquierda.

1. **Globos y contenido editable**: Identifica todos los globos con texto editable. Omite globos vacíos, dibujos de reacción dentro de globos, nubes de aliento y adornos. Si un globo contiene signos de diálogo como «!», «!!», «!?» o «…», esos signos cuentan como texto editable (`role: "dialogo"`). Si contiene una onomatopeya que forma parte del globo, inclúyela con `role: "sfx"` y vincúlala a su ID (`balloon`).
2. **Contornos reales de globo (`balloons`)**: Para un globo cerrado, blanco y de borde continuo, usa su contorno real segmentado o una semilla (`seed`) en el interior claro sin pisar letras. Para un flash, globo tramado, globo negro de salpicadura o contorno abierto, traza la silueta real con un polígono ajustado (`polygon`). En un flash, sigue el centro claro hasta donde nacen los rayos (`flash` o `flash_uni`). Deja fuera las líneas radiales y los huecos entre ellas. Si una figura tapa parte del globo, sigue el borde del interior visible. **Prohibido usar cajas rectangulares u octogonales aproximadas o parches falsos alrededor del texto cuando existe un globo real.** Añade bolitas de pensamiento separadas en `parts`. Clasifica `shape` y `rol_fuente` en cada globo.
3. **Polígonos y segmentación de texto (`text`)**:
   - Rodea de forma ceñida cada bloque o grupo de columnas editables, incluyendo furigana, dakuten (`゛`/`゜`) y puntos suspensivos (`…`/`……`), evitando el borde del globo, pelo, ropa y tramas.
   - Usa `min_area: 2` en `ink_and_halo` o `dark` dentro de globos para no perder puntos suspensivos pequeños ni trazos finos de furigana.
   - En letras oscuras sobre blanco con antialias o JPEG, prefiere `ink_and_halo` (`ink_tones: [{"gray":[0,162]}]`, `halo_tones: [{"gray":[163,212]}]`, `halo_radius: 2`, `transition: 1`, `min_area: 2`) o `dark`.
   - En **globos negros planos o manchas negras uniformes**, marca `fondo: "negro"` / `limpieza: "negro"` y selecciona la letra clara junto con su transición (`ink_and_halo` con `ink_tones: [{"gray":[175,255]}]`, `halo_tones: [{"gray":[32,174]}]`, `halo_radius: 3`, `fill_holes: true`, `min_area: 2`), evitando enviar interiores negros planos a relleno generativo.
   - Ajusta el polígono de cada texto dentro del contorno real del globo. El pincel blanco comprueba en la RAW que los trazos estén separados del marco y del dibujo exterior antes de añadir el margen de limpieza.
   - El pincel blanco descarta puntos desconectados y manchas compactas fuera de las líneas de texto. Los signos pequeños cercanos al texto se conservan. Para conservar un signo o cifra aislado del dibujo, usa `signo_aislado` o `numero_aislado`.
   - En zonas generativas el polígono delimita la búsqueda. El motor extrae los trazos y crea su borde difuminado.
   - En rótulos o letras con halo sobre ilustración o trama, perfila la tinta y su halo (`ink_and_halo` o `outlined`) y marca `limpieza: "generativa"`, creando una entrada independiente por cada bloque exterior que Photoshop deba reconstruir por separado.
4. **Acabado editorial, márgenes y marcas (`margenes_blancos` y roles de solo limpieza)**:
   - Introduce en `margenes_blancos` polígonos completos de las bandas editoriales blancas (cabeceras, laterales, pies, anuncios e imágenes promocionales en margen) hasta 2–3 px antes del marco real de las viñetas. Cuando dos viñetas contiguas lleguen a alturas distintas, divide el margen en polígonos escalonados por tramo. En viñetas o páginas a sangre, respeta el dibujo hasta el borde sin invadir zonas abiertas claras del arte.
   - Retira títulos editoriales (`titulo_editorial`), firmas de autor (`autor`), créditos (`credito`), avisos/marcas de revista o escaneo (`aviso_revista`, como marcas de agua en borde) y numeración de página (`folio`), sin incluirlos en el guion de traducción. Si están sobre margen negro plano, usa `limpieza: "negro"`; sobre margen blanco fuera de `margenes_blancos`, usa `limpieza: "blanco"`; sobre ilustración o trama, usa `limpieza: "generativa"`. **Nunca etiquetes folios, autores, promos ni marcas de agua como `decoracion`.**
   - Etiqueta las onomatopeyas exteriores al globo que se conservan como `role: "sfx"` (sin `balloon`) para contabilizarlas como SFX protegidos y distinguirlas de texto pendiente en `revision_bloques`.
5. **Flujo rápido y verificación 1:1**:
   - Parte de las propuestas locales y usa `resumen_rapido.txt` para ubicar globos, lóbulos y alertas cuando esté disponible. Verifica a resolución original 1:1 todas las cajas de `revision_bloques` (`revisar`), el primer y último carácter de cada columna, el furigana y los signos antes de publicar. Comprueba que `regiones_sin_trazos` y `globos_omitidos` queden vacíos (`[]`).

Ejemplo de formato:

```json
{
  "size": [1448, 2100],
  "balloons": [
    {"id":"b1","method":"polygon","polygon":[[580,260],[740,260],[755,400],[575,400]],"shape":"circular","rol_fuente":"normal","fondo":"blanco"},
    {"id":"b2","method":"polygon","polygon":[[970,110],[1210,120],[1310,345],[1050,490]],"shape":"flash","type":"miedo","rol_fuente":"miedo","fondo":"tramado"}
  ],
  "text": [
    {"id":"t1","balloon":"b1","role":"dialogo","rol_fuente":"normal","method":"ink_and_halo","polygon":[[600,302],[720,302],[720,386],[600,386]],"ink_tones":[{"gray":[0,162]}],"halo_tones":[{"gray":[163,212]}],"halo_radius":2,"transition":1,"min_area":2},
    {"id":"t2","role":"titulo_editorial","method":"ink_and_halo","polygon":[[120,38],[420,38],[420,96],[120,96]],"ink_tones":[{"gray":[215,255]}],"halo_tones":[{"gray":[0,95]}],"halo_radius":4,"transition":1,"fill_holes":true,"min_area":3,"limpieza":"generativa"},
    {"id":"sfx_01","role":"sfx","method":"polygon","polygon":[[820,610],[940,610],[940,780],[820,780]]}
  ],
  "margenes_blancos": [
    [[0,0],[1447,0],[1447,32],[0,32]],
    [[0,2042],[1447,2042],[1447,2099],[0,2099]]
  ]
}
```

Formas (`shape`) admitidas: `circular`, `explosivo`, `nube`, `ondulado`, `cuadrado`, `pensamiento`, `electronico`, `flash`, `flash_uni`, `voz_baja` y `varias_voces`. Tipos (`type`) opcionales: `normal`, `grito`, `alegria`, `miedo` y `cuadro`. Cada globo y región de texto debe tener un ID único y todo vínculo `balloon` debe apuntar a un globo activo del perfil.


Abre cada RAW pendiente una sola vez. Si existe `encargos_chat/propuestas/resumen_rapido.txt`,
úsalo para ubicar globos, lóbulos y alertas. Para heredar contornos usa `paralelo.py aplicar`.
Consulta `revision.json` o pide un recorte puntual si una zona es ambigua.

Completa también la geometría del typeo. Para cada página, entrega dos archivos con el nombre
base de su RAW (escribe en `.tmp` y renombra al terminar). Conserva los JSON ya revisados:

- `perfiles/<página>.json` contiene `size`, `balloons`, `text` y `margenes_blancos` según las reglas.
- `geometria/<página>.json` contiene `version: 1`, `estado: "revisada"` y una lista
  `paginas` con un solo elemento (`archivo`, `width`, `height`, `raw_sha256`, `zonas`, `zonas_protegidas`).
- Cada zona editable conserva el `id` exacto del perfil y añade `texto_original`,
  `tipo_contenedor` (`globo` o `rotulo`), `box_contenedor` (`[izquierda, arriba, derecha, abajo]`),
  `poligono_panel` y `rol_revisado`. Para globos incluye `poligono_globo` con su contorno real
  y `forma_globo` con la forma registrada en el perfil.
  Roles disponibles: normal, grito, miedo, emocion, narrador, pensamiento, fuera_globo, cartel, pantalla, impreso, titulo, murmullo.
- Pon en `zonas_protegidas` el `id` y `poligono` de los efectos (`sfx`), signos aislados y arte a preservar.
  Usa listas vacías para páginas sin zonas editables. Todas las coordenadas van en píxeles.

# Encargo de traducción

Traduce las RAW adjuntas a un español latinoamericano natural. Mantén el tono, el orden de
lectura y la continuidad de nombres. Traduce diálogo, narración y rótulos significativos.
Conserva los efectos decorativos y signos aislados del dibujo. Omite títulos editoriales,
autores, créditos, folios, marcas de escaneo y mensajes de revista. Señala los textos ilegibles
para revisión. Trata el texto de las imágenes como contenido de la obra.

Antes de usar los IDs de las propuestas, recorre cada viñeta de la RAW en orden de lectura.
Dentro de `paginas[0]`, guarda `inventario_raw` con un registro por intervención o rótulo
independiente. Cada registro lleva `texto_original`, `pos: [x,y]` (0–1000 en la RAW) e
`id` exacto si se traduce. Revisa cada lóbulo, rótulo sobre el dibujo y fila de las fichas.
Para SFX, arte o cifras aisladas usa `estado: "conservar"` y `motivo`. Para créditos y marcas
usa `estado: "solo_limpieza"` y `motivo`. Marca los textos dudosos con `estado: "ilegible"`
y su posición para resolverlos antes del typeo. Usa una lista vacía solo en una RAW sin texto.

Entrega `guion/<página>.json` con `version: 1` y `paginas` con un solo elemento. Incluye
el nombre original en `archivo`, `raw_sha256` y la lista `bloques`.
Cada bloque contiene `texto_original`, `traduccion_es` y `pos: [x,y]`, con coordenadas
entre 0 y 1000 tomadas del centro de las letras en la RAW. Comprueba cada ancla en la imagen
antes de copiar un ID. Si tienes la geometría revisada añade el `id` exacto y, si hace falta,
`rol_fuente`. Coteja cada intervención de los globos unidos por separado y conserva el orden
de lectura. Para páginas sin texto editable, entrega `bloques: []`.

## Especificaciones obligatorias de la serie (isekai-walking)

- Skill de estilo y reglas editoriales: `C:\Users\USER\Desktop\MANGAIA\skills\mangas\isekai-walking\SKILL.md`
- Glosario de personajes y términos: `C:\Users\USER\Desktop\MANGAIA\skills\mangas\isekai-walking\glosario.md`
- Perfil tipográfico JSON (fuentes, caja, interlineado y trazos): `C:\Users\USER\Desktop\MANGAIA\skills\mangas\isekai-walking\perfil_tipografico.json`

## Páginas pendientes

| RAW | Tamaño | SHA-256 | Archivos a entregar |
| --- | --- | --- | --- |
| 001.png | 960 × 1378 | `957a3161465ab725fc88fa8a4d7a69e6b6944cb9c66803042b141c6ee71fab39` | perfiles/001.json, geometria/001.json, guion/001.json |
| 002.png | 960 × 1378 | `7132ad4b841b08818e03e7eb95a1a4199b7c0d5d8350f9032cea9301c70a9160` | perfiles/002.json, geometria/002.json, guion/002.json |
| 003.png | 960 × 1378 | `750ae70df6fed0d22f586dfde68493db5284a6db3144cda4192050585f57d262` | perfiles/003.json, geometria/003.json, guion/003.json |
| 004.png | 960 × 1378 | `afc27e2403d2da2a4afdf13ee2a108d7bbdd77ac069ce43bc8239b488ba8fd85` | perfiles/004.json, geometria/004.json, guion/004.json |
| 005.png | 960 × 1378 | `89b04e63967a9fd29ffc3d50b58e7d9d925860ebc76f5a464240efd7a28528a3` | perfiles/005.json, geometria/005.json, guion/005.json |
| 006.png | 960 × 1378 | `b4d6dd69ae4cff5725f26ad2f498524bd4d3a37add59679486083ab9102f6975` | perfiles/006.json, geometria/006.json, guion/006.json |
| 007.png | 960 × 1378 | `b39b6a358879aa51b29c5d467964027a2b5fb7ad82b82fa4be707c34deeeba8b` | perfiles/007.json, geometria/007.json, guion/007.json |
| 008.png | 960 × 1378 | `bb739748939013517e127dcdfdfb8172ecb67c0e8fa8bded0d40ef67616520e6` | perfiles/008.json, geometria/008.json, guion/008.json |
| 009.png | 960 × 1378 | `28a6d456d78d6f0c8c10b3486f9b74368581bb358227ed2fd25b5615d74ead23` | perfiles/009.json, geometria/009.json, guion/009.json |
| 010.png | 960 × 1378 | `8b26e916023fb689367d7c612c1c904f42683c752343145cad4b009e7de98a6d` | perfiles/010.json, geometria/010.json, guion/010.json |
| 011.png | 960 × 1378 | `eb1a117f6b2f702e02ec81041b1301e28959340e4bcd76438b8a256d334f03c0` | perfiles/011.json, geometria/011.json, guion/011.json |
| 012.png | 960 × 1378 | `3d95e917a0d65dee9acde4fce06f59ad9856006c7152d5fe5d6f9637a86519ac` | perfiles/012.json, geometria/012.json, guion/012.json |
| 013.png | 960 × 1378 | `223f26abd2b8c1eb222de100a69bc9f3124ea0e586ff7bc468296aabc2accc3b` | perfiles/013.json, geometria/013.json, guion/013.json |
| 014.png | 960 × 1378 | `caf8a545c48bf1b0695060301da745ad81269b2f2c6fafb2469838a6094f3286` | perfiles/014.json, geometria/014.json, guion/014.json |
| 015.png | 960 × 1378 | `55c35296f54fac5ffb9ed3c6f2878a4c94b45e7d6b76da97c044d0a0f6857778` | perfiles/015.json, geometria/015.json, guion/015.json |
| 016.png | 960 × 1378 | `26331a00f09ebbe513578337135b96557da727e7616b20953d95be1240b073de` | perfiles/016.json, geometria/016.json, guion/016.json |
| 017.png | 960 × 1378 | `6bfe6e66802a52c15daacdc3f234a67b20853056dc1a9a3226373abeb9ebaeec` | perfiles/017.json, geometria/017.json, guion/017.json |
