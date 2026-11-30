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

## Especificaciones obligatorias de la serie (bouryoku-banzai)

- Perfil tipográfico JSON (fuentes, caja, interlineado y trazos): `C:\Users\USER\Desktop\MANGAIA\skills\mangas\bouryoku-banzai\perfil_tipografico.json`

## Páginas pendientes

| RAW | Tamaño | SHA-256 | Archivos a entregar |
| --- | --- | --- | --- |
| 001.jpg | 1127 × 1600 | `81851cca70374fa18a3b43dbc683d74a4b5e48be4be481c9edb53225b8850714` | perfiles/001.json, geometria/001.json, guion/001.json |
| 002.jpg | 1127 × 1600 | `329971380f124f4c8ab6cdfddf0b0fc6d060afa03213f20b4a6298b13ce0481a` | perfiles/002.json, geometria/002.json, guion/002.json |
| 003.jpg | 1127 × 1600 | `8bb7f0fbec217cc182114c2eaa4b9939b372356086313ffe82bf3f8e1840eb20` | perfiles/003.json, geometria/003.json, guion/003.json |
| 004.jpg | 1127 × 1600 | `68711b7bcfd017cd0189f812ac4933fa3d7d482701a6526d1c2da84c898a434e` | perfiles/004.json, geometria/004.json, guion/004.json |
| 005.jpg | 1127 × 1600 | `a6472c32621367561c236218e2b024e2f3730f21823b0fbca18a3bf057a0a3a3` | perfiles/005.json, geometria/005.json, guion/005.json |
| 006.jpg | 1127 × 1600 | `a7298737b037c4e076ed633f8c7d0a2a2ac008119f9e50a407b89085d2ed95be` | perfiles/006.json, geometria/006.json, guion/006.json |
| 007.jpg | 1127 × 1600 | `ba21beb249f24161bf190167479ffa2ac7751f32c0a3136a3837676fc6e27623` | perfiles/007.json, geometria/007.json, guion/007.json |
| 008.jpg | 1127 × 1600 | `df1c5325341bc43fa9057b1db8a0b25531da5e2bac6ec0562526302d29210f8d` | perfiles/008.json, geometria/008.json, guion/008.json |
| 009.jpg | 1127 × 1600 | `a2d427fd9cd2cdfef0944cda7eabe557731fdee8dc807bdd078b5425c683390b` | perfiles/009.json, geometria/009.json, guion/009.json |
| 010.jpg | 1127 × 1600 | `8f93f6055eaa6a9c905199cf95cf67e7fed8dc9874919d93ff1ffc235f274c82` | perfiles/010.json, geometria/010.json, guion/010.json |
| 011.jpg | 1127 × 1600 | `adcfcd20c58595c08eeb29dcf12e461216a70f222f028fbe322558f7b8ccbb0b` | perfiles/011.json, geometria/011.json, guion/011.json |
| 012.jpg | 1127 × 1600 | `cc536682e974cf75450bc1eaf9515cf4a744d0fde3759acef66b78a5bdf28a60` | perfiles/012.json, geometria/012.json, guion/012.json |
| 013.jpg | 1127 × 1600 | `433fe264a1298fe0b0d32a84b57d3b25deb6903c427d6308eb6da9f0b64953c4` | perfiles/013.json, geometria/013.json, guion/013.json |
| 014.jpg | 1127 × 1600 | `b9ee6113caa52369f29b1d8d6e857e14c34fe124ed62bf04f4760bc9bac18a59` | perfiles/014.json, geometria/014.json, guion/014.json |
| 015.jpg | 1127 × 1600 | `d76846f15145d952c0340afe55c721cd87a91174c42d63bc093e259df17352d5` | perfiles/015.json, geometria/015.json, guion/015.json |
| 016.jpg | 1127 × 1600 | `fdb3e907ba0d570fd4133bbc19462bcd253b62bc4dea86c05cc79e95c13a898a` | perfiles/016.json, geometria/016.json, guion/016.json |
| 017.jpg | 1127 × 1600 | `38e1fa1ff207dd5130929774a755a85437fe0337dfcd449200b9f98f6d6e070b` | perfiles/017.json, geometria/017.json, guion/017.json |
| 018.jpg | 1127 × 1600 | `a5786759c41e4bfdf19239546905c8ecf0df7dcb3e5528b68e5e0388450efb5e` | perfiles/018.json, geometria/018.json, guion/018.json |
