# Encargo para crear perfiles JSON de lienzos

Trabaja con las imágenes adjuntas a este encargo. Devuelve un archivo JSON por imagen con el nombre especificado, sin modificar ni regenerar la imagen. Usa las dimensiones exactas indicadas y coordenadas enteras `[x,y]` desde la esquina superior izquierda.

1. **Globos y contenido editable**: Identifica todos los globos con texto editable. Omite globos vacíos, dibujos de reacción dentro de globos, nubes de aliento y adornos. Si un globo contiene signos de diálogo como «!», «!!», «!?» o «…», esos signos cuentan como texto editable (`role: "dialogo"`). Si contiene una onomatopeya que forma parte del globo, inclúyela con `role: "sfx"` y vincúlala a su ID (`balloon`).
2. **Contornos reales de globo (`balloons`)**: Para un globo cerrado, blanco y de borde continuo, usa su contorno real segmentado o una semilla (`seed`) en el interior claro sin pisar letras. Para un flash, globo tramado, globo negro de salpicadura o contorno abierto, traza la silueta real con un polígono ajustado (`polygon`). En un flash, sigue el centro claro hasta la base de los rayos (`flash` o `flash_uni`). **Prohibido usar cajas rectangulares u octogonales aproximadas o parches falsos alrededor del texto cuando existe un globo real.** Añade bolitas de pensamiento separadas en `parts`. Clasifica `shape` y `rol_fuente` en cada globo.
3. **Polígonos y segmentación de texto (`text`)**:
   - Rodea de forma ceñida cada bloque o grupo de columnas editables, incluyendo furigana, dakuten (`゛`/`゜`) y puntos suspensivos (`…`/`……`), evitando el borde del globo, pelo, ropa y tramas.
   - Usa `min_area: 2` en `ink_and_halo` o `dark` dentro de globos para no perder puntos suspensivos pequeños ni trazos finos de furigana.
   - En letras oscuras sobre blanco con antialias o JPEG, prefiere `ink_and_halo` (`ink_tones: [{"gray":[0,162]}]`, `halo_tones: [{"gray":[163,212]}]`, `halo_radius: 2`, `transition: 1`, `min_area: 2`) o `dark`.
   - En **globos negros planos o manchas negras uniformes**, marca `fondo: "negro"` / `limpieza: "negro"` y selecciona la letra clara junto con su transición (`ink_and_halo` con `ink_tones: [{"gray":[175,255]}]`, `halo_tones: [{"gray":[32,174]}]`, `halo_radius: 3`, `fill_holes: true`, `min_area: 2`), evitando enviar interiores negros planos a relleno generativo.
   - En rótulos o letras con halo sobre ilustración o trama, perfila la tinta y su halo (`ink_and_halo` o `outlined`) y marca `limpieza: "generativa"`, creando una entrada independiente por cada bloque exterior que Photoshop deba reconstruir por separado.
4. **Acabado editorial, márgenes y marcas (`margenes_blancos` y roles de solo limpieza)**:
   - Introduce en `margenes_blancos` polígonos completos de las bandas editoriales blancas (cabeceras, laterales, pies, anuncios e imágenes promocionales en margen) hasta 2–3 px antes del marco real de las viñetas. Cuando dos viñetas contiguas lleguen a alturas distintas, divide el margen en polígonos escalonados por tramo. En viñetas o páginas a sangre, respeta el dibujo hasta el borde sin invadir zonas abiertas claras del arte.
   - Retira títulos editoriales (`titulo_editorial`), firmas de autor (`autor`), créditos (`credito`), avisos/marcas de revista o escaneo (`aviso_revista`, como marcas de agua en borde) y numeración de página (`folio`), sin incluirlos en el guion de traducción. Si están sobre margen negro plano, usa `limpieza: "negro"`; sobre margen blanco fuera de `margenes_blancos`, usa `limpieza: "blanco"`; sobre ilustración o trama, usa `limpieza: "generativa"`. **Nunca etiquetes folios, autores, promos ni marcas de agua como `decoracion`.**
   - Etiqueta las onomatopeyas exteriores al globo que se conservan como `role: "sfx"` (sin `balloon`) para contabilizarlas como SFX protegidos y distinguirlas de texto pendiente en `revision_bloques`.
5. **Flujo rápido y verificación 1:1**:
   - Parte de las propuestas locales (`automatico.py --solo-propuestas` y las láminas `vista_revision_*.jpg` / `resumen_ia.json`). Verifica a resolución original 1:1 todas las cajas de `revision_bloques` (`revisar`), el primer y último carácter de cada columna, el furigana y los signos antes de publicar. Comprueba que `regiones_sin_trazos` y `globos_omitidos` queden vacíos (`[]`).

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


Consulta `encargos_chat/propuestas/resumen_ia.json`, las láminas `vista_revision_*.jpg` y cada
`encargos_chat/propuestas/<página>/perfil.json` junto con `revision.json`.
Revisa en 1:1 sobre la RAW únicamente las cajas marcadas con alerta (`A1`, `A2`...), rótulos sobre
ilustración, furigana, puntos suspensivos (`…`), globos negros y márgenes escalonados.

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

## Especificaciones obligatorias de la serie (noa-senpai)

- Skill de estilo y reglas editoriales: `C:\Users\USER\Desktop\MANGAIA\skills\mangas\noa-senpai\SKILL.md`
- Glosario de personajes y términos: `C:\Users\USER\Desktop\MANGAIA\skills\mangas\noa-senpai\glosario.md`
- Perfil tipográfico JSON (fuentes, caja, interlineado y trazos): `C:\Users\USER\Desktop\MANGAIA\skills\mangas\noa-senpai\perfil_tipografico.json`

## Páginas pendientes

| RAW | Tamaño | SHA-256 | Archivos a entregar |
| --- | --- | --- | --- |
| 001.jpg | 1200 × 1600 | `483db4db3bd4d0fbea463e29de4b76c79fe0c2d9f15aaeccea139f0597184f52` | perfiles/001.json, geometria/001.json |
| 002.jpg | 1200 × 1600 | `576cc2f1b4667a56328f33c7ea6aca8c81c2e01164157e5d2a576d021f384dfb` | perfiles/002.json, geometria/002.json |
| 003.jpg | 1200 × 1600 | `66980966a90cc8b394c30f559477df2f4e947f0e9d00af3231584445156f81e0` | perfiles/003.json, geometria/003.json |
| 004.jpg | 1200 × 1600 | `f17cc197ad1fe2abbb598a32ecae8bf8f369f9a2557b30749add4db5fe4baf61` | perfiles/004.json, geometria/004.json |
| 005.jpg | 1200 × 1600 | `d82df169267037b1d13b4e14dd743ac81b87bafde3d987e3ba0d3f292dc849c2` | perfiles/005.json, geometria/005.json |
| 006.jpg | 1200 × 1600 | `296787cafeb3315031c84d6d81f7af4b3e62737e4dbc89a610df717a97eeeec8` | perfiles/006.json, geometria/006.json |
| 007.jpg | 1200 × 1600 | `f89642d80396f527936fcb3de3167b563a0043e8a8fa709764a8bced6b80f20f` | perfiles/007.json, geometria/007.json |
| 008.jpg | 1200 × 1600 | `66b0519de296eb9db23f950baa30f0a03de6b14264284966bb7f673967b95ef1` | perfiles/008.json, geometria/008.json |
| 009.jpg | 1200 × 1600 | `6f9e13adbaed6fa7dbcd0158eb923e7643087536b19362b040aabe60e3cb47a2` | perfiles/009.json, geometria/009.json |
| 010.jpg | 1200 × 1600 | `947033cc56d06e515f2a7d5df9a09f1a0ee0227ab6bdab4c747dfe1887db83e7` | perfiles/010.json, geometria/010.json |
| 011.jpg | 1200 × 1600 | `97bafcb8283786c30e0ff9fe08cfc1e67a15f53ebeca8555013e14be774bf5dc` | perfiles/011.json, geometria/011.json |
| 012.jpg | 1200 × 1600 | `f6553daf4f11dbd3a8f8dc2fa13c19a798614dcc161dfdad317a31694b72d8d2` | perfiles/012.json, geometria/012.json |
| 013.jpg | 1200 × 1600 | `9ce445c363afeb2ffbba74c70f8b6da220d28760de025c91e66c629506075ba7` | perfiles/013.json, geometria/013.json |
| 014.jpg | 1200 × 1600 | `c8fb1a442b37b230f070dabc6a71e7036a0932163f0a647f435bd20ddc3682c3` | perfiles/014.json, geometria/014.json |
| 015.jpg | 1200 × 1600 | `a9295487887e769d7f16d8c003d1db6c79a26fd49d6eb5056ac409741df64c07` | perfiles/015.json, geometria/015.json |
| 016.jpg | 1200 × 1600 | `7d39c5ef848e6ea3670828c55fd603fb1d38a6f12f7baa186cca9558bc36d44b` | perfiles/016.json, geometria/016.json |
| 017.jpg | 1200 × 1600 | `13c894cee7c031638973db324f91e6b21a599defac3ddbe231b79403426ffee0` | perfiles/017.json, geometria/017.json |
| 018.jpg | 1200 × 1600 | `9c06747d8df7db92bca2c6b1a6459d792fb36100a394e7ac239f16930706dc15` | perfiles/018.json, geometria/018.json |
