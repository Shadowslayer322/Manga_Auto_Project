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
| 001.jpg | 1200 × 1600 | `a2449f83dcbc13c6f838936c792e73591cade083da31f96dcd6862c2c79ae663` | perfiles/001.json, geometria/001.json |
| 002.jpg | 1200 × 1600 | `add2d96c2b86fffe4525569bde7cb1fcabe22ac1272da2404635d5306e0a0331` | perfiles/002.json, geometria/002.json |
| 003.jpg | 1200 × 1600 | `e68b70ddce0740d191a24418118d3b30f9a92b31ebf6669231063ecce165cdf7` | perfiles/003.json, geometria/003.json |
| 004.jpg | 1200 × 1600 | `f1388dd50d48c9b14f03d766524420bfd4f2d6caad1a4808143a8adfaa86f638` | perfiles/004.json, geometria/004.json |
| 005.jpg | 1200 × 1600 | `be1d27eeb5331b377da338e6a83e1a77a44fd5efdd96dbe6a3e3e48ad9f0c5a7` | perfiles/005.json, geometria/005.json |
| 006.jpg | 1200 × 1600 | `7d755b8c0603e93912dad7b258b1153728a27d735987fd52b42cf46678a45794` | perfiles/006.json, geometria/006.json |
| 007.jpg | 1200 × 1600 | `673d0dc78d89863be08eaf5ab7f5be422bdbf71bbbae6b0c57f1b1186fb751b2` | perfiles/007.json, geometria/007.json |
| 008.jpg | 1200 × 1600 | `b8be7a8503a732d0962d0551f81a25fa714cb9c1cff4bfa8b55128e4b01ad8d8` | perfiles/008.json, geometria/008.json |
| 009.jpg | 1200 × 1600 | `76b506805e0342b032c1816788d632d5337c8908ab283e604e6c41a8f414ec78` | perfiles/009.json, geometria/009.json |
| 010.jpg | 1200 × 1600 | `b37bb35fa2180e5c277621caff48ccf6dd0d2bee97bc7c486e174ccdf092510f` | perfiles/010.json, geometria/010.json |
| 011.jpg | 1200 × 1600 | `e4643398a4104a3512d9898a0e4089951b31278c2c21ffb858f662c85bd00c1f` | perfiles/011.json, geometria/011.json |
| 012.jpg | 1200 × 1600 | `2ebad1ff54922087471d2fe04d87707386f82a8f7ba1ed2562e08ac853cf05ed` | perfiles/012.json, geometria/012.json |
| 013.jpg | 1200 × 1600 | `2c6997a3b628c74df8a9ad21b68efb490bf5ba721b31e36c58bcac44f3b52190` | perfiles/013.json, geometria/013.json |
| 014.jpg | 1200 × 1600 | `3d70c6ec198e5bcb46c5e05d0b62f2d4bcbdf18038ef639c5f8b4243543440d6` | perfiles/014.json, geometria/014.json |
| 015.jpg | 1200 × 1600 | `95f8768d6cb5ff01dd96be6001d42a6a37f5a6b1d11fe384fe86be9ac7710b0a` | perfiles/015.json, geometria/015.json |
| 016.jpg | 1200 × 1600 | `ae82489d095853e9824bcb48ea7e77d2342045d2fba89d48033015f688845057` | perfiles/016.json, geometria/016.json |
| 017.jpg | 1200 × 1600 | `124adb5bcdf73d06f95ab18de2c454731106b99d8cc7e114e761ddbef46bd2fa` | perfiles/017.json, geometria/017.json |
| 018.jpg | 1200 × 1600 | `70439226eef3f11f5521de38a96d0f27dd0b035dff3a15566ca507084955e996` | perfiles/018.json, geometria/018.json |
