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
| 001.jpg | 1200 × 1600 | `fd55f9341022017d7964c265704fdd9c776ddaa5fc7b7fb686bf3acb8f93a0b4` | perfiles/001.json, geometria/001.json |
| 002.jpg | 1200 × 1600 | `1dadd08cc7aab1e6310ec0111a9ff5558eb6272d197f58fd340d0811ad973b9e` | perfiles/002.json, geometria/002.json |
| 003.jpg | 1200 × 1600 | `b9a8f8f283be90cd4c46e4ace293873b02d436f68a7d7faf5622e06b4702651d` | perfiles/003.json, geometria/003.json |
| 004.jpg | 1200 × 1600 | `63f05756866e6281b0ebbc02ea3b4111ea91b31d6166cf5f6e7d0651432baa4e` | perfiles/004.json, geometria/004.json |
| 005.jpg | 1200 × 1600 | `8997eef867c43707d11258b60918eb30e8520fc129c31066953916782a9646b4` | perfiles/005.json, geometria/005.json |
| 006.jpg | 1200 × 1600 | `84bdf05144040fa6f9d82cee371dc389ffda75491f4ed2d7f27225a4f21a28af` | perfiles/006.json, geometria/006.json |
| 007.jpg | 1200 × 1600 | `7a6f6ebd8e5ab413d39202eb82f410d84712ef7f3050195bae96a0312e2deb89` | perfiles/007.json, geometria/007.json |
| 008.jpg | 1200 × 1600 | `ca7ca87fc38d5d89afe195ae5bbf068351d723cca622038ce4bc4d77d59f7eb0` | perfiles/008.json, geometria/008.json |
| 009.jpg | 1200 × 1600 | `b7af0f8469c011cdb806268c4ac4ae9fd22faf9efee55a60b63cd2db9c9ee77a` | perfiles/009.json, geometria/009.json |
| 010.jpg | 1200 × 1600 | `0dafb1e90cb30716fe53008ee36ab63d89a362bbef1009dac2aeb060c2badaec` | perfiles/010.json, geometria/010.json |
| 011.jpg | 1200 × 1600 | `966fa868f54f7aa3cae38e23dccd224cc0bd8f4d6bc0cca0f3c0ca0eb81a4ab9` | perfiles/011.json, geometria/011.json |
| 012.jpg | 1200 × 1600 | `93b225f2360ce9d79495f77e040f2a7e6d22f352ea141bc17266246655ab660e` | perfiles/012.json, geometria/012.json |
| 013.jpg | 1200 × 1600 | `71a9734af1f92724baa9df8478fd5da6c16d76733583f7cc064ce8440876251a` | perfiles/013.json, geometria/013.json |
| 014.jpg | 1200 × 1600 | `7e3321663aee7575eb25aa44e9a09d8c4fd317ccae2a51f050e48532d13a7ae3` | perfiles/014.json, geometria/014.json |
| 015.jpg | 1200 × 1600 | `b8c98fcda88faad3074bea828c00a29e4e6633cfb07df3872722c49a9a07013b` | perfiles/015.json, geometria/015.json |
| 016.jpg | 1200 × 1600 | `5f3679ea985823f5a35424300999ee976a20081ba03ee56339d80d4fb241e819` | perfiles/016.json, geometria/016.json |
| 017.jpg | 1200 × 1600 | `b4a82888b2493148dbcf9f2c51276762ba6592379741a9d819e660e30bf81ded` | perfiles/017.json, geometria/017.json |
| 018.jpg | 1200 × 1600 | `b25496c4ceed9bdba76f54aea0ae0090c4d3cc3f7a567af9066800813e1a1e63` | perfiles/018.json, geometria/018.json |
