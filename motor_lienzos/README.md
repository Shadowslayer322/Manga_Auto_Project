# Motor de máscaras para manga

## Limpieza en Photoshop para Windows

### Aprender de las correcciones de un capítulo

El estado incluido contiene 188 ejemplos. A los 65 del capítulo 91 se añadieron 123 zonas revisadas de [OpenMantra](https://github.com/mantra-inc/open-mantra-dataset) (Hinami, Ishiwatari, Yasuda y Matsui, AAAI 2021, material de uso no comercial). De las zonas añadidas, 110 tienen fondo blanco y 13 tienen fondo que se debe conservar. Cada ejemplo añadido tiene peso 0,1 para que la abundancia de fondos blancos de ese corpus no domine el ajuste. El modelo de tinta conserva sus ejemplos anteriores. La prueba externa usó la edición inglesa de [Give My Regards to Black Jack](https://densho810.com/free/), de SHUHO SATO.

Al generar lienzos nuevos, el motor carga `estilos_aprendidos.json`. Evalúa el entorno de cada texto ya localizado. Sobre ilustración, tramas, degradados o fondos oscuros, dirige la máscara a relleno generativo aunque el texto esté dentro de un globo. Para tinta blanca con borde negro selecciona primero la tinta clara y recupera el borde oscuro solo alrededor de los trazos.

Cada nueva corrección etiqueta una región existente del perfil. El archivo JSON de correcciones tiene el siguiente formato:

```json
{
  "lote": "capitulo_92",
  "paginas": {
    "1.png": {
      "globo_01_texto": {"fondo": "conservar", "tinta": "blanca_borde_negro"},
      "globo_02_texto": {"fondo": "blanco", "tinta": "oscura"}
    }
  }
}
```

Usa uno o ambos campos por región. `fondo: "blanco"` significa que el entorno del texto es blanco uniforme. `fondo: "conservar"` significa que hay dibujo, sombra o textura que debe reconstruirse. Para ampliar el aprendizaje:

```powershell
python .\aprendizaje.py "C:\ruta\imagenes" "C:\ruta\perfiles" "C:\ruta\correcciones.json"
```

El entrenamiento conserva los ejemplos anteriores y actualiza los que tengan el mismo lote, página e ID. Para guardar un estado por serie, usa `--modelo` al entrenar y `--modelo-estilos` al generar los lienzos. `--sin-aprendizaje` usa solo las reglas del perfil. Los campos del perfil `fondo: "blanco"`, `fondo: "transparente"`, `fondo: "tramado"` en el globo y `limpieza: "generativa"` en la región permiten una decisión explícita. El informe registra la clasificación y el método aplicado. Las máscaras ya exportadas contienen la decisión con la que se generaron.

### Arrancar Photoshop mientras se crean los lienzos

Desde PowerShell, inicia la limpieza con la carpeta compartida de lienzos de ese capítulo. Puedes ejecutar el comando antes de que exista la carpeta:

```powershell
python .\crea_los_lienzos.py "C:\ruta\capitulo\upscaled" "C:\trabajo\capitulo\lienzos" --esperar-lienzos --reanudar -o "C:\trabajo\capitulo\psd"
```

Photoshop abre las páginas pendientes y espera el primer lienzo. Limpia y guarda en orden de nombre de archivo a medida que se publican. La espera de cada página se mantiene hasta que haya una publicación completa o se pulse Ctrl+C. Puedes indicar un plazo para recibir los lienzos, por ejemplo `--esperar-lienzos 3600`.

La IA solo prepara los perfiles y publica los lienzos con este comando, apuntando a la carpeta que contiene la subcarpeta compartida:

```powershell
python .\crea_los_lienzos.py "C:\ruta\capitulo\upscaled" "C:\trabajo\capitulo\perfiles" --solo-mascaras --esperar-perfiles 3600 -o "C:\trabajo\capitulo"
```

El productor anuncia cada página de forma atómica en `lienzos\<página>\lienzos_listos` al terminar todos sus PNG e índice. Se puede publicar una página a la vez pasando una imagen y su JSON al productor. Para exportaciones anteriores que ya están completas, usa `--usar-lienzos`.

### Ejecutar ambas fases desde un solo PowerShell

La IA solo revisa los candidatos y prepara los perfiles de los lienzos con el motor. Usa `crea_los_lienzos.py` desde PowerShell. Photoshop abre una copia de trabajo de todas las páginas, incluidas las que aún esperan sus perfiles. La limpieza comienza con la primera máscara lista. Cada pestaña queda abierta y pasa a apuntar al PSD editable al guardarse.

```powershell
.\.venv\Scripts\python.exe crea_los_lienzos.py "C:\ruta\capitulo" "C:\ruta\perfiles" -o salida_ps
```

Para arrancar mientras la IA sigue creando perfiles, añade `--esperar-perfiles 900`. Cada archivo `nombre.json` debe corresponder a `nombre.png` o al mismo nombre con otra extensión. Cuando escribas perfiles mientras corre la cola, guarda primero con un nombre temporal y renómbralo a `.json` una vez completo.

- Dentro del globo, Photoshop rellena de blanco exclusivamente los píxeles de texto seleccionados, en la capa `LIMPIEZA_BLANCO`. Si el mismo texto sobresale, se divide por el lienzo de su propio globo. Conserva blanca la parte interior y envía solo la parte exterior a `GenFillAuto`. Para esto, el polígono de texto del perfil debe abarcar el trazo completo, incluido su borde.
- Fuera del globo, Photoshop invoca `GenFillAuto` en el grupo `MangaAuto` **por cada región de texto exterior del perfil**. Usa una entrada en `text` por cada bloque que quieras editar de forma independiente. Si una entrada agrupa varias líneas, se procesa ese bloque como una sola región. Cada generación se guarda dentro de un grupo editable (`LIMPIEZA_GENERATIVA_texto_0001`, etc.) con su propia máscara. El original queda en la capa `ORIGINAL`.
- Si una región falla, se registra y se siguen procesando las demás. Guarda `nombre_pendiente_genfill.psd` con el blanco y las regiones que sí se completaron. `informe.json` vincula los números de Photoshop con un `indice.json` y con las máscaras individuales exportadas. Los PSD se escriben en la carpeta de salida, conservando el archivo fuente.
- `--solo-mascaras` ejecuta la preparación sin Photoshop. `--solo-blanco` prueba Photoshop sin ejecutar la acción generativa.

La cola admite Photoshop de escritorio 2025 (26.x) y versiones posteriores. Reutiliza la instalación compatible más reciente que esté abierta. Si todas están cerradas, inicia minimizada la versión estable más reciente de la carpeta habitual de Adobe. Usa `--photoshop "C:\ruta\Photoshop.exe"` o la variable `PHOTOSHOP_EXE` para elegir una instalación concreta. La variable anterior `PHOTOSHOP_2025_EXE` sigue disponible para configuraciones existentes. El JSX verifica la versión antes de abrir imágenes.

El Relleno generativo debe estar disponible en la versión elegida. Carga en esa instalación la acción `GenFillAuto` del grupo `MangaAuto`. Puedes indicar otros nombres con `--accion` y `--grupo`. Si Windows impide ejecutar el JSX desde un entorno aislado, usa PowerShell en la sesión de escritorio de Photoshop.

### Limpiar con los lienzos ya listos

Ejecuta una vez el motor desde el PowerShell de tu sesión de escritorio. El segundo argumento apunta a la carpeta que contiene `lienzos` o directamente a esa subcarpeta. Sirven las máscaras de una exportación del motor y las de un ZIP de lienzos ya extraído.

```powershell
python .\crea_los_lienzos.py "C:\ruta\upscaled" "C:\ruta\lienzos" --usar-lienzos --reanudar -o "C:\ruta\psd"
```

El motor prepara las selecciones en paralelo, lanza la cola en Photoshop y guarda cada PSD por su nombre de página. `--reanudar` reutiliza los PSD completos ya guardados en esa carpeta. Los PSD parciales quedan disponibles para revisión.

El relleno generativo recibe una selección ligeramente mayor que el texto exterior y el motor guarda el resultado con una máscara de opacidad gradual. El centro de la selección queda al 100 % y el borde se integra con el dibujo en 4 px por defecto. La transición no invade un globo ni otro bloque de texto. Usa `--difuminado-exterior 0` para el borde duro o un valor entre 1 y 32 para ajustar la transición. El margen de texto de 3 px se aplica antes de este paso.

Mientras guarda un PSD, un monitor reconoce el aviso nativo de pérdida de datos de Photoshop en español o inglés. Si aparece y ofrece «No volver a mostrar», marca la casilla, comprueba que esté activada y pulsa «Aceptar». El monitor filtra los avisos de sobrescritura y descarte de cambios. Si Photoshop presenta un aviso personalizado sin controles accesibles o un diálogo distinto, queda para revisión.

El modo completo usa el Relleno generativo de Adobe. El modo de prueba `--solo-blanco` deja las zonas externas pendientes y guarda un PSD con sufijo `_blanco` cuando hay una selección exterior.

Este motor genera tres PNG alineados con la página de entrada: una máscara blanca de globos con fondo transparente, una máscara blanca de texto con fondo transparente y una vista combinada. El texto se ve turquesa y cada globo toma el color de su tipo. La vista conserva los valores RGB del original fuera de las máscaras.

## Instalar y ejecutar

Abre PowerShell en la carpeta descomprimida. Usa Python 3.11 o posterior.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe lienzos.py "C:\ruta\004.jpg" perfil_004.json -o salida_004
```

Los perfiles de ejemplo requieren las páginas correspondientes a su tamaño exacto. `perfil_004.json` usa la página 004 de 1284 × 1826 px con cinco globos translúcidos. Marca el diálogo, los furigana y la cartela inferior. `perfil_globos_blancos.json` usa la primera página de *Meltdown* a 1448 × 2100 px. La segunda incluye margen de 3 px para el texto. Las páginas se proporcionan al programa como archivos de entrada.

## Procesar un lote y conservar solo los efectos dentro de globos

El modo lote empareja cada JSON con una imagen que tenga el mismo nombre base, como `05.json` y `05.jpg`. Los perfiles para las cinco páginas de *Meltdown* están en la carpeta `perfiles_meltdown`. Puedes apuntar a la carpeta de todo el capítulo: solo se procesan las imágenes con perfil.

```powershell
.\.venv\Scripts\python.exe lienzos.py "C:\ruta\Meltdown" perfiles_meltdown --lote -o salida_meltdown
```

Marca con `"role": "sfx"` cualquier texto que sea una onomatopeya o efecto. Si forma parte de un globo, añade además `"balloon": "id_del_globo"` a la región de texto. Así se conservan tanto el globo como el efecto, aunque la letra sobresalga de su borde. Puedes ajustar `edge_allowance` en píxeles si algún trazo queda separado del interior. Los SFX exteriores se omiten, incluso si tienen signos de exclamación. Usa `--incluir-sfx` para recuperar las zonas exteriores omitidas.

Los perfiles del lote ya traen las etiquetas. Para imágenes nuevas, hay que indicar las regiones y su función en el perfil. El motor conserva por defecto las regiones sin etiqueta, como los diálogos y cartelas de los perfiles anteriores.

## Flujo con una IA y procesamiento paralelo

### Revisión rápida de propuestas locales

El detector local genera la geometría inicial. La IA revisa las páginas con candidatos numerados y devuelve únicamente sus decisiones. Un candidato aceptado conserva su polígono y sus zonas de texto. Solo los casos corregidos o faltantes requieren coordenadas nuevas. Se puede revisar cada grupo de páginas en paralelo y empezar a renderizar conforme llegan sus decisiones.

Este modo necesita Ultralytics y un archivo local de pesos de segmentación de globos. En el equipo de prueba ya estaba disponible `C:\Manga_Auto_Project\models\manga109_seg_bubble.pt`. Los pesos se proporcionan aparte. Para usar otro archivo, pásalo mediante `--modelo`.

```powershell
.\.venv\Scripts\python.exe -m pip install ultralytics
.\.venv\Scripts\python.exe automatico.py "C:\ruta\capitulo" --solo-propuestas -o propuestas
.\.venv\Scripts\python.exe revision_ia.py preparar "C:\ruta\capitulo" propuestas revision
```

Envía a la IA `encargo.md`, las vistas numeradas y las entradas correspondientes de `indice.json`. Usa `formato_excepciones.md` y la página a resolución original cuando haga falta corregir un contorno. Guarda cada respuesta en `decisiones` con el nombre que indica el índice.

```powershell
.\.venv\Scripts\python.exe revision_ia.py aplicar propuestas decisiones perfiles
.\.venv\Scripts\python.exe lienzos.py "C:\ruta\capitulo" perfiles --lote --trabajadores 4 -o salida
```

El ensamblador exige que todos los candidatos de cada página reciban una decisión. La carpeta `decisiones_ejemplo` contiene las revisiones de cinco páginas del capítulo *Meltdown* para las propuestas producidas en la prueba. Los IDs corresponden a esas propuestas concretas.

### Creación del JSON completo cuando no hay propuestas

1. Genera encargos independientes de 4 imágenes (puedes cambiar el tamaño de cada grupo):

   ```powershell
   .\.venv\Scripts\python.exe preparar_ia.py "C:\ruta\capitulo" --por-grupo 4 -o cola_ia
   ```

   Cada encargo contiene las dimensiones reales y los nombres de los JSON que debe devolver la IA. Puedes trabajar los grupos simultáneamente en sesiones separadas, o enviarlos a la herramienta de IA que ya uses. Entrega a cada sesión las imágenes correspondientes y el archivo Markdown de ese grupo. El preparador no llama a servicios externos. Para reanudar el trabajo, indica `--perfiles` con tu carpeta de JSON existentes.

2. Reúne todos los JSON en una carpeta. Cuando terminen varios grupos, puedes empezar a procesar los que ya tengan perfil.

3. Genera las máscaras en paralelo:

   ```powershell
   .\.venv\Scripts\python.exe lienzos.py "C:\ruta\capitulo" "C:\ruta\perfiles" --lote --trabajadores 2 -o salida
   ```

   Usa `--trabajadores 1`, `2` o `4` para ajustar el paralelismo según tu PC. El trabajo paralelo conserva las mismas máscaras. `revision.json` indica globos omitidos, perfiles con error, zonas sin trazos y efectos exteriores omitidos.

El motor activa un globo cuando un texto editable vinculado produce una máscara con trazos dentro del globo. Si el perfil trae un globo vacío, un globo sin texto asociado o una nube de aliento con `"role": "respiracion"`, no se dibuja ese globo. Los signos de diálogo como «!!» cuentan como texto. Una onomatopeya vinculada a un globo se conserva aunque parte de su contorno sobresalga.

La carpeta `perfiles_ia_prueba` contiene los cinco perfiles revisados para las páginas 06 a 10 de *Meltdown*. Se pueden reutilizar con las imágenes originales de 1448 × 2100 px.

## Preparar una página nueva

1. Abre la página en un editor que muestre las coordenadas del cursor. Las coordenadas se cuentan desde arriba a la izquierda, como `[x, y]`. Usa la resolución de trabajo de la imagen.
2. Crea el perfil JSON con `size`, `balloons` y `text`. Puedes copiar uno de los perfiles y sustituir las coordenadas. Para un globo blanco con contorno cerrado, selecciona un punto interior claro. Para uno translúcido, punteado o con rayos abiertos, traza el contorno con tantos vértices como requieran las curvas. Usa `parts` para añadir formas separadas, como los círculos de pensamiento.
3. En `text`, rodea cada línea o columna con un polígono ajustado. Puedes transferir polígonos de un OCR externo y corregirlos antes de ejecutar el motor. Añade `balloon` con el ID del globo si quieres recortar la selección de texto a ese interior. Para cartelas, omite esa propiedad.
4. Ejecuta el motor y revisa `superposicion.png`. Ajusta el umbral o el polígono en los tramos donde la trama del dibujo cruza el contorno. El motor segmenta las regiones descritas en el perfil. La detección automática de regiones y el OCR se pueden realizar por separado.

### Métodos del perfil

| Lista | Método | Parámetros |
|---|---|---|
| `balloons` | `seed` | `id`, `seed`, `threshold` (180 por defecto). Opcionales: `limit` como polígono de búsqueda y `max_fraction` para detectar fugas de relleno. |
| `balloons` | `polygon` | `id` y `polygon` con el contorno completo. Ambos métodos admiten `shape`, `type` y `parts` (lista de polígonos adicionales). |
| `text` | `dark` | `polygon`, `threshold` (115 por defecto), `min_area`, `max_area`, `margin`. Detecta píxeles más oscuros que el umbral. `fill_holes` permite rellenar el interior de trazos cerrados. |
| `text` | `outlined` | `polygon`, `threshold` (232 por defecto), `min_area`, `max_area`, `margin`. Detecta el halo claro de la letra y rellena su silueta. `outline_edge` y `edge_threshold` recuperan el borde suavizado. |
| `text` | `ink_and_halo` | `polygon`, `ink_tones`, `halo_tones`, `halo_radius`, `transition`, `min_area`, `max_area`, `margin`. Selecciona la tinta, su borde conectado y la transición suavizada. |
| `text` | `polygon` | `polygon` y `margin`. Rellena el área trazada de forma directa. |

El margen para texto es un radio en píxeles, con 0 por defecto. La superposición da prioridad al color de texto en las zonas donde las dos máscaras coinciden.

## Letras con borde

Cada entrada de `ink_tones` y `halo_tones` admite un rango inclusivo `{"gray":[mínimo,máximo]}` o una muestra `{"rgb":[R,G,B],"tolerance":35}`. Puedes usar varias entradas por zona. Por ejemplo:

| Letra y borde | `ink_tones` | `halo_tones` |
|---|---|---|
| Letra negra, borde blanco | `[{"gray":[0,108]}]` | `[{"gray":[234,255]}]` |
| Letra blanca, borde negro | `[{"gray":[220,255]}]` | `[{"gray":[0,75]}]` |
| Letra gris, borde negro | `[{"gray":[120,165]}]` | `[{"gray":[0,75]}]` |
| Letra gris, borde de color | `[{"gray":[120,165]}]` | `[{"rgb":[180,60,90],"tolerance":25}]` |

Los rangos son ejemplos que se ajustan al archivo. Rodea de cerca la línea con el polígono y deja espacio para el borde de las letras. Ajusta `halo_radius` al grosor máximo previsto, en píxeles, y `transition` al ancho de los píxeles de antialias que conectan tinta y borde. En zonas con mucho contraste, un polígono ajustado o una muestra RGB reducen la selección de la trama.

## Formas y colores

`shape` describe el dibujo del globo. `type` indica cómo quieres colorearlo. Cuando hay tipo explícito, ese color tiene prioridad. Con solo la forma se usa el color predeterminado de la tabla. Un perfil anterior sin ninguno de los dos campos conserva el tipo normal.

| Forma de la guía | Valor de `shape` | Tipo predeterminado | Rasgo para marcarla |
|---|---|---|---|
| Circular o convencional | `circular` | `normal` · azul | Óvalo con una cola |
| Explosivo o grito | `explosivo` | `grito` · rojo | Picos marcados o esquinas hacia fuera |
| Nube | `nube` | `nube` · rosa | Lóbulos redondos unidos |
| Ondulado | `ondulado` | `ondulado` · lavanda | Oleaje suave e irregular |
| Cuadrado o cartela | `cuadrado` | `cuadro` · verde | Cuatro lados rectos |
| Pensamiento | `pensamiento` | `pensamiento` · aguamarina | Cuerpo con círculos de conexión separados |
| Sonido electrónico, radio o TV | `electronico` | `electronico` · naranja | Cuerpo anguloso o cola en forma de rayo |
| Flash | `flash` | `flash` · amarillo pálido | Rayos radiales con centro claro |
| Flash uni o erizo | `flash_uni` | `flash_uni` · morado | Rayos radiales con centro oscuro |
| Voz baja | `voz_baja` | `voz_baja` · gris azulado | Borde discontinuo |
| Varias voces | `varias_voces` | `varias_voces` · celeste | Varias colas unidas al mismo cuerpo |

Puedes asignar `type: "alegria"` (amarillo) o `type: "miedo"` (violeta) a cualquier forma. Por ejemplo, una nube de alegría usa `"shape":"nube","type":"alegria"` y una nube de miedo usa `"shape":"nube","type":"miedo"`. Las etiquetas se especifican en el perfil. Para un flash puedes trazar el cuerpo interior o la silueta que incluye las puntas, según lo que necesites en la máscara. Para varias voces, traza las colas unidas al cuerpo como un solo polígono.

Puedes personalizar los colores y la opacidad. Ejemplo de configuración:

```json
{
  "colors": {
    "balloon_types": {
      "grito": {"color": [245, 51, 78], "opacity": 0.42},
      "miedo": {"color": [154, 82, 235], "opacity": 0.50}
    },
    "text": {"color": [0, 241, 220], "opacity": 0.70}
  }
}
```
