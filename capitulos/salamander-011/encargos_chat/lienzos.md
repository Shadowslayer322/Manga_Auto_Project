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

## Páginas pendientes

| RAW | Tamaño | SHA-256 | Archivos a entregar |
| --- | --- | --- | --- |
| 01.jpg | 1389 × 2100 | `93ef2a24f3d72e3fc640e042c7b5fec47cd5309307549a9df258e4d8e55ee233` | perfiles/01.json, geometria/01.json |
| 02.jpg | 1389 × 2100 | `2796988220887326939b3656cb2ca9e714b5be1ba8ba8c5b4637259fbddd3967` | perfiles/02.json, geometria/02.json |
| 03.jpg | 1389 × 2100 | `b91547e6f576704979b1abf5d901277f62bda065bed95ef88a35e1676f6ad57e` | perfiles/03.json, geometria/03.json |
| 04.jpg | 1389 × 2100 | `f2794be76128ca63d2321354c6e78a64eba094aece54bb971476c821c4b2fbdb` | perfiles/04.json, geometria/04.json |
| 05.jpg | 1389 × 2100 | `fe7ea7ebd031f883fad2384364d2d775270d64fbd9dd5a45f3944486b33a04f0` | perfiles/05.json, geometria/05.json |
| 06.jpg | 1389 × 2100 | `db2e8a7817a5a5e929d5b1298603f86c762047adfa095aa9e3ad6af3fc4adaad` | perfiles/06.json, geometria/06.json |
| 07.jpg | 1389 × 2100 | `344153e27c3e90ef25faceb03ac416ac72dddb6c1560acf31166f742fbd3a59a` | perfiles/07.json, geometria/07.json |
| 08.jpg | 1389 × 2100 | `aeb3f373649a79a50d1de59d1d21141b7fb3bdc3841c1bd498e06ffdaf1c52c7` | perfiles/08.json, geometria/08.json |
| 09.jpg | 1389 × 2100 | `b87d50015239f6db57ddabc5f702fba2927418cdc49b5571bf1d7fe7971b6aa2` | perfiles/09.json, geometria/09.json |
| 10.jpg | 1389 × 2100 | `89c7d43f85039fd20e44b4958ff9f554f0873b34449b62564261afea8c2154d2` | perfiles/10.json, geometria/10.json |
| 11.jpg | 1389 × 2100 | `28a90a14949797e744a50d2f9a24072ff4488fd383987068851d6c6de6f16562` | perfiles/11.json, geometria/11.json |
| 12.jpg | 1389 × 2100 | `c3f2ace47138e702ebf9032cd4cccdbdfe2c943587d1f18da5ad9a9fdf8dcbde` | perfiles/12.json, geometria/12.json |
| 13.jpg | 1389 × 2100 | `c02075f5099ac6a64c5989ebcad7dd0bfda2e0a843fe883a5d1fd1bf51cd7796` | perfiles/13.json, geometria/13.json |
| 14.jpg | 1389 × 2100 | `8b380183613f1605397d1362fc846380090db92865a8e6e3794ee96b55347926` | perfiles/14.json, geometria/14.json |
| 15.jpg | 1389 × 2100 | `984a6d9cb6ac07ffde644b20c406b4654f6299113d84d06984966253de63a980` | perfiles/15.json, geometria/15.json |
| 16.jpg | 1389 × 2100 | `cdc356bd0b09c7fe8fb6b5bdadacd54929cc6464caf7b4e26a766cb705938d80` | perfiles/16.json, geometria/16.json |
| 17.jpg | 1389 × 2100 | `449e9587c59b8f5d8472beeb8663f1b443817d9e2d8745852559a240ec6acde9` | perfiles/17.json, geometria/17.json |
| 18.jpg | 1389 × 2100 | `a9f1dba5f619358f11c68f0c0de735fec76091375ce4e2bf4558c0b26dde4f5b` | perfiles/18.json, geometria/18.json |
