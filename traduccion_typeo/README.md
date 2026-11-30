# Traducción y typeo en MANGAIA

Ejecuta los comandos desde `C:\Users\USER\Desktop\MANGAIA`. La IA prepara los lienzos o perfiles, clasifica cada globo por rol tipográfico y traduce las RAW. El modo en vivo abre todas las páginas en Photoshop mientras se preparan esas entradas.

## Inicializador por capítulo

Coloca las RAW del capítulo en `capitulos\vante-002\raw\`. En cada comando cambia `vante-002` por el identificador del capítulo. El modo por defecto es `completo`.

```powershell
.\iniciar_mangaia.ps1 vante-002 lienzos
.\iniciar_mangaia.ps1 vante-002 traduccion
.\iniciar_mangaia.ps1 vante-002 limpieza
.\iniciar_mangaia.ps1 vante-002 typeo
.\iniciar_mangaia.ps1 vante-002 completo
```

| Modo | Qué ejecuta |
| --- | --- |
| `lienzos` | Prepara el encargo para crear perfiles y clasificar globos. Cuando estén los JSON, ejecuta el mismo modo para generar las máscaras en `outputs`. |
| `traduccion` | Prepara el encargo de traducción a partir de las RAW. Guarda los JSON de respuesta en `capitulos/<capitulo>/guion`. |
| `limpieza` | Limpia las RAW en Photoshop usando los lienzos guardados. Registra los PSD limpios para el typeo. |
| `typeo` | Usa la geometría, el guion y los PSD limpios para publicar en `psd_capitulo`. También admite PSD limpios que coloques en `capitulos/<capitulo>/psd_limpios` con los mismos nombres base que las RAW. |
| `preparado` | Comprueba la geometría y el guion, limpia con los lienzos publicados, aplica el typeo y cierra los PSD guardados del capítulo. Para el tomo 2 de Noa, el modo predeterminado `ejecutar` de `iniciar_noa_senpai_tomo_2.ps1` aplica este flujo a cada capítulo en orden. |
| `completo` | Prepara un solo encargo si faltan entradas y abre Photoshop. Consume los perfiles y guiones conforme los publiques. Ejecuta el typeo al terminar toda la limpieza. |

Los encargos quedan en `capitulos/<capitulo>/encargos_chat/`. Para preparar lienzos y traducción juntos usa `completo.md`. Adjunta el encargo y las imágenes que indica a cualquier chatbot capaz de leer imágenes. Guarda sus respuestas en las rutas indicadas. Si el chatbot tiene acceso al proyecto, puede escribir los JSON allí directamente. Si los archivos ya están listos, el inicializador los reutiliza. Todo el procesamiento del proyecto es local y funciona sin claves de API. Photoshop es necesario para `limpieza`, `typeo` y `completo`.

## Orquestador paralelo (1 capítulo o varios a la vez)

`iniciar_lote_mangaia.ps1` y `traduccion_typeo/scripts/paralelo.py` permiten solapar la preparación de la IA (un solo agente) con la limpieza y el typeo automáticos de Photoshop tanto en un capítulo suelto como en lotes/tomos completos (admite listas o comodines como `out-*`):

```powershell
# Preparar propuestas pendientes y un resumen de cajas, lóbulos y alertas
.\iniciar_lote_mangaia.ps1 nue-exorcist-169,nue-exorcist-170 preparar

# Validar perfiles, geometría, guion y máscaras (informe.json) antes de abrir Photoshop
.\iniciar_lote_mangaia.ps1 nue-exorcist-169,nue-exorcist-170 validar

# Cola continua: en 1 capítulo abre --en-vivo; en varios capítulos arranca Photoshop
# con el capítulo 1 apenas valide mientras el agente prepara el resto en secuencia
.\iniciar_lote_mangaia.ps1 out-* cola-continua

# Ejecutar limpieza + typeo secuencial cuando todas las entradas ya están listas
.\iniciar_lote_mangaia.ps1 out-* ejecutar
```

Comandos auxiliares para el agente único (ver `skills/traducir-manga/SKILL.md`):

```powershell
python .\traduccion_typeo\scripts\paralelo.py preparar vante-002 --tamano-lote 6
# Abrir un recorte solo para resolver una duda puntual
python .\traduccion_typeo\scripts\paralelo.py recortes vante-002 --paginas 001,002 --caja 120,200,420,580
python .\traduccion_typeo\scripts\paralelo.py publicar .\capitulos\vante-002\guion\001.json .\001.tmp.json
python .\traduccion_typeo\scripts\paralelo.py validar vante-002 --paginas 001,002 --verificar-mascaras
```

## Procesar en paralelo

```powershell
$cli = '.\traduccion_typeo\scripts\mangaia.py'
$raw = 'C:\ruta\RAW'
$entradas = '.\work\mi_serie\capitulo_002'
python $cli procesar $raw "$entradas\geometria" "$entradas\guion" --en-vivo --perfiles "$entradas\perfiles" --serie mi_serie
```

Inicia el comando con todas las RAW del capítulo en la carpeta. Usa nombres con ceros, como `001.png`, `002.png` y `010.png`, para mantener el orden de lectura. Los productores publican cada JSON terminado mediante un renombrado desde un archivo temporal de la misma carpeta.

| Entrada por página | Ejemplo | Cuándo se usa |
| --- | --- | --- |
| Perfil de la IA | `perfiles/002.json` | Genera y publica el lienzo de la página. |
| Geometría revisada | `geometria/002.json` | Contiene `estado: revisada` y solo la página `002.png` dentro de `paginas`. |
| Guion de traducción | `guion/002.json` | Contiene solo la página `002.png` dentro de `paginas`. En una página sin texto, usa `bloques: []`. |

Usa `--lienzos` si otro proceso ya genera las máscaras. Pasa la carpeta donde se publicará `002/lienzos_listos`. El motor publica esa marca después de terminar las máscaras de cada página.

Photoshop abre todas las RAW y limpia en orden. Si el lienzo de la página actual sigue pendiente, la cola espera en esa página. La composición tipográfica avanza en paralelo cuando recibe la geometría y la traducción de cada página. Al terminar toda la limpieza, Photoshop aplica las capas también en orden y espera si falta el guion de la página actual. Ctrl+C detiene la espera.

## Resultados de cada prueba

Cada ejecución de `procesar` crea una carpeta única bajo `outputs` e imprime su ruta. Puedes indicar otra carpeta que contenga las pruebas con el cuarto argumento.

| Carpeta dentro de la prueba | Contenido |
| --- | --- |
| `lienzos/` | Lienzos del capítulo, organizados por página. |
| `psd_capitulo/` | PSD editables, ordenados por nombre de página. Cada página se guarda al pasar la revisión en Photoshop. El aviso del lote completo aparece tras verificar todas las páginas. |

Photoshop abre todas las páginas antes de colocar texto y conserva las pestañas de los PSD guardados. Cada carpeta RAW usa una salida estable. Las siguientes ejecuciones reutilizan los PSD completos y guardan el typeo en esos mismos archivos. Los informes quedan en la carpeta de trabajo. Si falla el relleno, el PSD parcial se conserva allí hasta que se guarde la página completa. Para retomar una salida anterior explícitamente, usa `--reanudar-limpieza` con la ruta de esa salida.

## Preparar un capítulo

```powershell
python -m pip install -r .\traduccion_typeo\requirements-typeo.txt
$cli = '.\traduccion_typeo\scripts\mangaia.py'
$raw = 'C:\ruta\RAW'
$perfiles = 'C:\ruta\perfiles'
python $cli geometria $raw $perfiles .\outputs\geometria_capitulo.json
```

El borrador hereda los IDs y contornos de limpieza. Completa `poligono_panel` en píxeles, coteja el texto original con la RAW y ajusta los contenedores de los rótulos o de los globos compartidos. Usa `no_procesar: true` en zonas excluidas. Añade un polígono por región en `zonas_protegidas` cuando haya SFX, signos o arte cercano que la capa de texto deba respetar. Marca `"estado": "revisada"` cuando termines.

Los encargos nuevos y `paralelo.py aplicar` requieren `inventario_raw` dentro de cada página. Anota cada texto encontrado al leer la RAW, aunque el detector lo haya omitido. Por ejemplo, un diálogo puede llevar `{"id":"globo_01_texto","texto_original":"ありがとう","pos":[680,240]}`. Para un hallazgo excluido, indica `estado` (`conservar` o `solo_limpieza`) y `motivo` junto a su original y posición. Un `estado: "ilegible"` bloquea el typeo hasta resolverlo. Usa `inventario_raw: []` solo si la página carece de texto. El programa coteja el inventario con los IDs, las traducciones y las posiciones de la geometría. En un guion con inventario también exige el SHA-256 de la RAW.

En el perfil, `rol_fuente` puede ir en el globo o en cada región de texto. El comando `geometria` lleva ese valor a `rol_revisado`. Si el guion incluye `rol_fuente`, el programa usa ese rol para el bloque. Cuando la serie tiene un perfil configurado en `skills/mangas/<serie>/perfil_tipografico.json` (detectado por el identificador del capítulo como `salamander-012` o mediante `--serie`), `iniciar_mangaia.ps1`, `paralelo.py` y `mangaia.py` cargan automáticamente sus fuentes, caja, interlineado, colores y trazos predeterminados; si no existe perfil de serie, usan `config/typeo_fuentes.json`. Usa el mismo nombre de archivo e IDs en el guion y la geometría. El SHA-256 es obligatorio en la geometría y en los guiones con inventario.

Para revisar el lugar de cada diálogo, registra `pos: [x,y]` en el centro del texto original visto en la RAW, a escala 0–1000. El vínculo rechaza IDs duplicados, discrepancias de transcripción en el flujo estricto y posiciones fuera del globo o recuadro. Una pareja de archivos que repite la misma transcripción equivocada puede superar el cotejo de texto, por lo que la posición debe tomarse de la RAW al transcribir cada intervención.

En limpieza, coteja en la RAW las regiones de `revision_bloques.revisar` y verifica los redibujos antes de publicar. Los perfiles que declaran texto editable sin trazos no pasan la generación de lienzos. Los rótulos sobre ilustración y los globos tramados o transparentes se redibujan cuando una orden de blanco cubriría el fondo.

```json
{
  "version": 1,
  "paginas": [
    {
      "archivo": "002.png",
      "bloques": [
        {
          "id": "dialogo_01",
          "texto_original": "おかえり",
          "traduccion_es": "Qué bueno que volviste.",
          "rol_fuente": "normal"
        }
      ]
    }
  ]
}
```

El guion se puede preparar en cualquier chatbot a partir del encargo de traducción. Para un lote completo fuera del inicializador, reúne las páginas en la lista `paginas` de un único JSON.

## Procesar un capítulo con todas las entradas listas

```powershell
python $cli procesar $raw .\work\geometria_capitulo.json .\work\guion_capitulo.json --perfiles $perfiles --serie mi_serie
```

Si los lienzos ya están preparados, usa `--lienzos 'C:\ruta\lienzos'` en lugar de `--perfiles $perfiles --serie mi_serie`. El comando valida la traducción y los roles antes de abrir Photoshop, guarda un PSD por página en `psd_capitulo` y aplica el typeo sobre ese mismo PSD.

## Aplicar solo el typeo a PSD ya limpios

```powershell
$limpios = 'C:\ruta\PSD_limpios'
python $cli typeo $raw $limpios .\outputs\geometria_capitulo.json .\outputs\guion_capitulo.json --preparar
python $cli despachar 'C:\ruta\del\trabajo.json'
```

Quita `--preparar` para ejecutar Photoshop desde el primer comando. Usa `--paginas 002,005` para un subconjunto. Los PSD limpios deben corresponder al mismo capítulo, tener el mismo nombre base y conservar las dimensiones de la RAW. Usa la carpeta de PSD terminados de la limpieza. El typeo valida fuentes locales, geometría, traducciones y dimensiones antes de abrir el lote. Los resultados terminados se listan en `RESULTADOS.md`.

También puedes abrir `typeo_lote.jsx` de un trabajo recién preparado desde **Archivo → Secuencias de comandos → Examinar** en Photoshop. Al terminar, ejecuta `python $cli verificar 'C:\ruta\del\trabajo.json'`.

## Aprender de una corrección

El typeo registra resultados y fallos de Photoshop en `aprendizaje_series/typeo.sqlite3`. Compara por contenedor, forma, estilo, fuente, proporción y número de líneas. Cuando al menos tres páginas RAW distintas confirman un ajuste similar, puede usarlo para acortar el primer reintento. El motor siempre mide el texto antes de reducirlo y mantiene las comprobaciones de centrado, contenedor, panel y zonas protegidas. Los fallos se guardan para diagnóstico. Solo los PSD verificados aportan ejemplos de ajuste. Se guardan medidas y categorías de error.

### Correcciones de limpieza

Guarda un JSON con un lote estable y las etiquetas revisadas. Los nombres de imagen e IDs deben coincidir con la RAW y el perfil de limpieza.

```json
{
  "lote": "capitulo-002",
  "paginas": {
    "002.png": {
      "dialogo_01": { "fondo": "conservar", "tinta": "blanca_borde_negro" }
    }
  }
}
```

```powershell
python .\traduccion_typeo\scripts\aprender_limpieza.py vante $raw $perfiles .\outputs\correcciones_capitulo.json
$modelo = '.\aprendizaje_series\serie-vante\estilos_aprendidos.json'
python .\motor_lienzos\crea_los_lienzos.py $raw $perfiles --modelo-estilos $modelo --solo-mascaras -o .\outputs\revision_vante
```

El primer entrenamiento de una serie parte de los ejemplos actuales del motor. Cada entrenamiento posterior conserva los ejemplos y actualiza las etiquetas del mismo lote, página y zona. Pasa el modelo de la serie con `--modelo-estilos` al crear nuevos lienzos. Los lienzos ya guardados se deben regenerar para incorporar esas decisiones.
