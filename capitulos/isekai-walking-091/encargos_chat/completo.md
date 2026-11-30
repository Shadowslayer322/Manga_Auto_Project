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
| 001.png | 960 × 1378 | `96fa32bbc4a3f47f3d6167abc3dc815c5cd89290cca5f4b86092d73317542c5d` | perfiles/001.json, geometria/001.json, guion/001.json |
| 002.png | 960 × 1378 | `2263c2ccd6a1a2d1f04b9dd1a7184169fba6cc1aa4bae9a5df455c9c9a2cebb3` | perfiles/002.json, geometria/002.json, guion/002.json |
| 003.png | 960 × 1378 | `00c62452b860d313301c8eff927dab6d1dd7738c4cc7ab8e5ab74fa4ae51a6af` | perfiles/003.json, geometria/003.json, guion/003.json |
| 004.png | 960 × 1378 | `e632b0f48caf503cdfacc13d4c9f5e31349eceeeabf8029fb5450dce1f34a34c` | perfiles/004.json, geometria/004.json, guion/004.json |
| 005.png | 960 × 1378 | `1fc39b5c2ae173d6283f517dbf85ed2da4bb26b39de9f43f6cef661c04c5413b` | perfiles/005.json, geometria/005.json, guion/005.json |
| 006.png | 960 × 1378 | `5688688ffdac9dc33c6631a0a8d5d0536a1658448d2de0fed1425ebb5209d27d` | perfiles/006.json, geometria/006.json, guion/006.json |
| 007.png | 960 × 1378 | `424141e48a3cd51e4a9c445090e680c855b6309fcf894e1755d3a8d0873ec43b` | perfiles/007.json, geometria/007.json, guion/007.json |
| 008.png | 960 × 1378 | `f28ed7939202911df461420b1b0119924df1342d7cd359d27938306e4a4053f0` | perfiles/008.json, geometria/008.json, guion/008.json |
| 009.png | 960 × 1378 | `352dcb903c346613cef9b510903998c66443fbae0b6c88aa5b692d46eb707897` | perfiles/009.json, geometria/009.json, guion/009.json |
| 010.png | 960 × 1378 | `48566c60955a8573884c96765a11d98ca5cd69949099a17be262257d8ffe962e` | perfiles/010.json, geometria/010.json, guion/010.json |
| 011.png | 960 × 1378 | `25fb0bcd82a4f2861e752b975eadb407f8639cd57dd6aba1fe6e997a4dd9f30c` | perfiles/011.json, geometria/011.json, guion/011.json |
| 012.png | 960 × 1378 | `bb055cc5aaae5ea2d2bd44e43c2e245111496cee777f5e3376c8fabdaa502b5a` | perfiles/012.json, geometria/012.json, guion/012.json |
| 013.png | 960 × 1378 | `de1fedeaf2e6d4eb105bc2ae3caf9e11111b03d4f1b38f041e2c638a9c20bf6d` | perfiles/013.json, geometria/013.json, guion/013.json |
| 014.png | 960 × 1378 | `030809586369796d4c3453fe869ba85177339b8b1d91bc11ccb7b4801e3f5735` | perfiles/014.json, geometria/014.json, guion/014.json |
