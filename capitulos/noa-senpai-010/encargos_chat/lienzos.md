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
| 001.jpg | 1200 × 1600 | `8d0eb8ede99eb02fbdf4d6e019050f7c3b1b8a284c6311aa71f98323077b2796` | perfiles/001.json, geometria/001.json |
| 002.jpg | 1200 × 1600 | `cfd305a57f28e70e18ec63efde540773fefb71c2811547d0c8fdb95327dcbfe6` | perfiles/002.json, geometria/002.json |
| 003.jpg | 1200 × 1600 | `8fb00d341ae2954f01294190ac0b7ed4352d7bf882a43513b9900796fa1a357a` | perfiles/003.json, geometria/003.json |
| 004.jpg | 1200 × 1600 | `2a336ee6c5e065f4f2da0f69de01fc264e12e3a98b4875f992b26c3424873b80` | perfiles/004.json, geometria/004.json |
| 005.jpg | 1200 × 1600 | `94094adf4f9ca6a4bd4c06ed6de9545f4b24b65c2b2d75c92aebf590a4e402f8` | perfiles/005.json, geometria/005.json |
| 006.jpg | 1200 × 1600 | `39c1a8c945f710fa248d868c6cfbfba76815870433e7aea91ef38de3a70eed12` | perfiles/006.json, geometria/006.json |
| 007.jpg | 1200 × 1600 | `822254c725b8607bce6a1f1e472a0443a008796ebb9b1086a88fcf95914d3039` | perfiles/007.json, geometria/007.json |
| 008.jpg | 1200 × 1600 | `bd897689431d1a85392c0bf59bef0d3e340a7b67ee51e0cb435cdcd37d9a1529` | perfiles/008.json, geometria/008.json |
| 009.jpg | 1200 × 1600 | `eeffa13261061699ddcea949e8dd239b0760830f539e299c6add412def182e19` | perfiles/009.json, geometria/009.json |
| 010.jpg | 1200 × 1600 | `0a78f1984d24b34d1a2bea9016699ce3b17e014b22fd3bb1306046f018e1180d` | perfiles/010.json, geometria/010.json |
| 011.jpg | 1200 × 1600 | `56252fcdc63c6099ba674fcf11d7db415c620dc83835a17ec107b8b690a37e2b` | perfiles/011.json, geometria/011.json |
| 012.jpg | 1200 × 1600 | `cd779cc34b8fa55e0f291525ce375eabb07e72b4d592d8d2786d6e997cc38ac0` | perfiles/012.json, geometria/012.json |
| 013.jpg | 1200 × 1600 | `232fb937df3618eeeda7c3a3553146d1866aae0e49e6ba0316189ad78820de04` | perfiles/013.json, geometria/013.json |
| 014.jpg | 1200 × 1600 | `e26d6f9f671a5b6c319a4e7dc0e06b99f5b8410bb575c9668863d63999190752` | perfiles/014.json, geometria/014.json |
| 015.jpg | 1200 × 1600 | `95589c6eb1878a1694ec01d7c8b6c267140bb05c16f0e0a5e58be34ad8d101db` | perfiles/015.json, geometria/015.json |
| 016.jpg | 1200 × 1600 | `4a24397c4076b0bce247b33cdc879fcae0524fa4c5ae1d8b7b623f9052714e2d` | perfiles/016.json, geometria/016.json |
| 017.jpg | 1200 × 1600 | `91ca2bb69f7925fe36e8911c49bcba5624cf7e42d7f8b9f6176d07a168c9930a` | perfiles/017.json, geometria/017.json |
| 018.jpg | 1200 × 1600 | `3ec623d2cd0a5332a013e57a8ced8aa5e04641a69c1bc1f21c33fe6e8ec87fc4` | perfiles/018.json, geometria/018.json |
