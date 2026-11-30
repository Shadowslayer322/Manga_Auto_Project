---
name: typeo-manga-general
description: >-
  Skill general evolutiva de typeo, tipografía, composición y adaptación al español
  latinoamericano para cualquier manga nuevo o serie que no tenga una carpeta personalizada
  propia en skills/mangas/. Se actualiza continuamente con los patrones aprendidos de cada manga del scan.
---

# Skill Maestra General de Typeo y Edición de Manga (`manga-general`)

Esta skill define el **estándar general de la casa (Worms Organization / MANGAIA)** para cualquier manga, one-shot o serie nueva que **no tenga todavía una skill específica** en `skills/mangas/<serie>/`.

> **Regla de evolución continua**: Cada vez que se analiza o actualiza un manga individual en `skills/mangas/<serie>/`, esta skill maestra se sincroniza con las fuentes, métricas, criterios de limpieza y soluciones gráficas descubiertas.
>
> - **Glosario y convenciones generales**: [glosario_general.md](./glosario_general.md)
> - **Índice global de mangas analizados**: [../INDICE_MANGAS.md](../INDICE_MANGAS.md)

---

## 1. Cuándo Usar Esta Skill vs. una Skill Individual

1. Antes de procesar un capítulo, revisa [../INDICE_MANGAS.md](../INDICE_MANGAS.md).
2. **Si el manga tiene carpeta propia** en `skills/mangas/<slug>/`, **usa obligatoriamente esa skill individual** y su `glosario.md` (tiene prioridad absoluta sobre esta guía general). Cuando la serie cuenta con `perfil_tipografico.json`, el motor (`typeo_core.py`, `iniciar_mangaia.ps1`, `paralelo.py`, `mangaia.py --serie`) carga automáticamente sus fuentes, caja, interlineado, rellenos y trazos predeterminados.
3. **Si el manga NO está en la lista** (serie nueva, one-shot o encargo externo), **aplica esta skill `typeo-manga-general`** eligiendo el preset de género más cercano de la Sección 3.

---

## 2. Sistema Base de Roles Tipográficos (Estándar Consolidado)

Basado en el motor de MANGAIA (`traduccion_typeo/config/typeo_fuentes.json`) y en las fuentes verificadas del estudio *(series integradas hasta ahora: **5 — Ayakashikari, Blue Ursus, Morino, Salamander, Noa-senpai**)*:

| Rol (`rol_fuente`) | Uso editorial estándar | Fuente base MANGAIA (automatizada) | Fuente de estudio verificada en `SCAN` | Caso / Caja | Regla de color y trazo |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`normal`** | Diálogo cotidiano en globos ovalados/redondos | `CC-KISSANDTELL-REGULAR.TTF` (`CCKissAndTell`) | `Jaws Comic Pro JY.ttf` (`LaffayetteComicPro`) | **Sentence case** *(1.ª letra alta + small-caps)* | Negro `#000000`, sin trazo |
| **`pensamiento`** | Monólogo interno en globo nube, radial suave o fondo blanco abierto | `CC-KISSANDTELL-ITALIC.TTF` (`CCKissAndTell-Italic`) | `CC Astro City Int Italic.ttf` (`CCAstroCityIntItalic`) | MAYÚSCULAS / Sentence case | Negro `#000000` |
| **`fuera_globo`** | Texto flotante sobre trama, fondo gris o líneas cinéticas | `CC-KISSANDTELL-BOLD-ITALIC.TTF` (`CCKissAndTell-BoldItalic`) | `CC Astro City Int Bold Italic.ttf` (`CCAstroCityInt-BoldItalic`) | MAYÚSCULAS | Negro `#000000` + **trazo exterior blanco `#FFFFFF` (`5–7 px`)** |
| **`grito`** | Globos espinosos de grito, energía, comedia o pánico | `CC-KISSANDTELL-ITALIC.TTF` | `Hot Potato.ttf` *(energía/comedia)* / `CC Slaphappy.otf` *(pánico)* | MAYÚSCULAS | Negro `#000000`, interlineado compacto (`1.0–1.05`) |
| **`emocion`** | Sentencias graves, solemnes o de gran peso dramático en globo | `CC-KISSANDTELL-ITALIC.TTF` | `KGLETHERGOSOLID.ttf` / `Hot Potato.ttf` | MAYÚSCULAS | Negro `#000000` |
| **`miedo`** | Globos ondulados de terror, llanto, voz quebrada o monstruos | `CC-KISSANDTELL-ITALIC.TTF` | `KomikaBoo.ttf` *(temblor)* / `BeelzebrushBlackBB_italic.otf` o `CCPrimalScreamIntRegular.ttf` *(monstruo/terror)* | Sentence case / MAYÚSCULAS | Negro `#000000` |
| **`narrador`** | Recuadros rectangulares de narración, contexto o memoria | `CC-KISSANDTELL-ITALIC.TTF` | `CC Slaphappy.otf` o `CCTimSaleBrush Italic.ttf` *(acción/seco)*; `cambriab.ttf` Small Caps *(memoria solemne)* | MAYÚSCULAS o Versalitas | Negro sobre caja blanca (o blanco sobre negro) |
| **`impreso` / `cartel` / `pantalla`** | Informes, carteles encuadrados, listas gag, celulares | `CC-KISSANDTELL-BOLD-ITALIC.TTF` | `Bebas Neue.otf` (`BebasNeue`) | MAYÚSCULAS | Según fondo; alinear a `izquierda` en pantallas/listas y `centro` en carteles |
| **`titulo`** | Numeración de capítulo, subtítulos y textos épicos de apertura | `Bebas Neue.otf` (`BebasNeue`) | `Agency FB Bold.TTF` *(capítulo)* / `go3v2.ttf` `GangofThree` *(lore oriental/oscuro)* | MAYÚSCULAS | Blanco `#FFFFFF` + trazo negro `6–8 px` (o blanco limpio sobre franja negra) |
| **`murmullo`** | Susurros diminutos, tartamudeo tímido o notas al margen | `NeetsHand-Modificado.otf` (`NeetsHandRegular`) | `NeetsHand-Modificado.otf` | Alta y baja real | Negro `#000000`, cuerpo reducido (`34–44 px` en base 2000 px) |

---

## 3. Presets por Género (Catálogo Evolutivo)

Conforme se analizan las carpetas de `SCAN`, aquí se consolidan las combinaciones ganadoras por género para aplicar en series nuevas similares:

### A. Acción Sobrenatural / Fantasía Oscura / Cazadores *(Ref: Ayakashikari)*
- **Diálogo base**: `Laffayette Comic Pro` (`52–60 px` sobre ancho `2000 px`) en *Sentence case*.
- **Contraste emocional fuerte**: alternar `Hot Potato` (exclamación energética) con `CC Slaphappy` (shock/pánico) y `Komika Boo` (voz quebrada).
- **Entidades monstruosas / demonios**: reservar una fuente orgánica/rasgada (`BeelzebrushBlackBB-Italic` / `CCPrimalScreamIntRegular`) para diferenciar la voz inhumana del diálogo humano.
- **Narración dual**: pincel inclinado (`CC Slaphappy` / `CCTimSaleBrush-Italic`) para tensión de combate, y serif clásica en versalitas (`Cambria Bold`) para flashbacks trágicos o recuerdos familiares.
- **Títulos de capítulo**: `Agency FB Bold` blanco con borde negro sólido (`6–8 px`), acompañado del logo PNG de la serie.

### B. Artes Marciales / Delincuentes / Lucha Libre *(Ref: Blue Ursus)*
- **Diálogo base**: `Laffayette Comic Pro` (`46–56 px` sobre ancho `2000 px`) en *Sentence case*.
- **Cartelas de presentación de peleadores/personajes**: `Cambria Bold` (`cambriab.ttf`) en **Versalitas (Small Caps)** a dos escalas (cargo arriba `32–38 px` + nombre del luchador abajo `48–56 px`), y con trazo blanco `6 px` cuando presenta edificios sobre el fondo.
- **Globos oscuros de aura / intimidación**: `CC Slaphappy` negro `#000000` con **trazo exterior blanco fino (`4–6 px`)** para conservar la trama oscura del globo.
- **Impactos flotantes sobre pelea**: `KGLETHERGOSOLID` (`72–135 px`) con trazo exterior blanco grueso (`7–9 px`).
- **Arte callejero**: conservar intactos todos los grafitis pintados en paredes (kanji e inglés).

### C. Comedia Escolar / Slice-of-Life Tranquilo en Alta y Baja *(Ref: Morino)*
- **Diálogo base en minúsculas reales**: `CCComicrazy-Roman.ttf` (`24–32 px` sobre lienzos de `~1409 px` de ancho, equivalente a `34–45 px` sobre `2000 px`) en ortografía normal (*alta y baja real*), dejando abundante margen blanco dentro del globo (`45–60 %` de ancho útil).
- **Pensamientos y réplicas internas**: `CCComicrazy-Italic.ttf` / `CCComicrazy-BoldItalic.ttf` en alta y baja real.
- **Portadas de capítulo**: título principal en `Hot Potato` bicolor resaltando el nombre protagonista en el color temático de la serie (ej. lila `#73649D`).

### D. Comedia Romántica de Oficina / Slice-of-Life Expresivo *(Ref: Noa-senpai)*
- **Contraste de tono por personaje**: diálogo sobrio/seco en `MeanwhileRegular` (*Sentence case*, `22–36 px` en base `1440 × 2048 px`, interlineado `1.20`) frente a diálogo afectuoso/entusiasta en fuente redondeada de alta y baja real (`AstounderRoundLCBB-Regular`, `24–48 px`), pánico/llanto tembloroso en `KomikaBoo`, voz apagada en `Augie`, gritos dentados en `CCGantz---Black` (`1.05`) y monólogos sobre dibujo en `KomikaHand` con trazo exterior blanco de `4 px` (o relleno blanco `#FFFFFF` sin trazo sobre negro).
- **Chats, redes y títulos de archivo**: mensajería y redes sociales en `ArialMT` alineada a la izquierda (`#999999` para avisos de sistema), nombres de usuario en `Arial-BoldMT` y portadas `Archivo NNN` / `Extra NNN` en display redondeada gruesa (`AstounderRoundBB-Bold`) adaptando color pastel y contorno en páginas a color.
- **Símbolos expresivos (`♡` / `☆`)**: declarar `fuente_simbolos` (`NeetsHandRegular`) en `perfil_tipografico.json` para no perder corazones ni estrellas en fuentes de cómic que carecen de ellos.

### E. Isekai / Fantasía de Aventura Web (`960 × 1378 px`) *(Ref: Isekai Walking)*
- **Diálogo base y pensamientos**: `Laffayette Comic Pro` (`16–26 px` sobre `960 px` de ancho, interlineado `1.12`) en *Sentence case*; pensamientos y narración en `CC Astro City Int Italic` (`16–26 px`, `1.14`).
- **Énfasis, gritos y texto flotante**: `CCKissAndTell-BoldItalic` (`20–42 px`) para declaraciones enfáticas, `Hot Potato` (`22–46 px`, `1.02`, MAYÚSCULAS) para gritos y `CC Astro City Int Bold Italic` (`16–28 px`) con trazo blanco `4 px` fuera de globo.
- **Títulos de capítulo y SFX**: `ProximaNovaSoftW03-Bold` (`20–32 px`) con formato `Paso NN: <Subtítulo>` sin trazo en margen blanco superior y con trazo blanco `4 px` cuando pisa ilustración; conservar intactos los SFX japoneses y sus glosas inglesas pequeñas en K Manga.

*(Se irán añadiendo presets de Spokon/Deportes y Seinen conforme avancemos con las siguientes carpetas de `SCAN`).*

---

## 4. Reglas Universales de Composición y Limpieza

1. **Escala proporcional a la RAW**:
   - Todas las medidas de referencia están normalizadas a páginas de **`2000 px` de ancho**. Si una RAW mide `1400 px` o `3000 px` de ancho, escalar tamaños de fuente, márgenes y trazos por `ancho_raw / 2000` (el motor `typeo_core.py` ajusta dinámicamente al contenedor respetando `poligono_globo`).
2. **Forma de diamante y centrado óptico**:
   - En globos ovalados/redondos, evitar bloques cuadrados o líneas viudas de una palabra corta salvo cierres expresivos; buscar silueta ovalada/diamante centrada en el cuerpo útil del globo (ignorando el rabillo).
3. **Uso inteligente del guion (`-`)**:
   - En globos japoneses estrechos y altos, permitir división silábica correcta en español (`in-tere-sante`, `entre-namiento`) cuando mantener la palabra entera obligaría a reducir el tamaño más de un 20 %.
4. **Continuidad con puntos suspensivos (`...`)**:
   - Cuando una oración se divide en dos globos (`¿No has visto las noticias...` → `...de hace medio año?`), iniciar el segundo globo con `...` seguido de **minúscula** (en fuentes *Sentence case*), salvo que empiece por nombre propio.
5. **Política estricta de SFX y carteles de fondo**:
   - **SFX dibujados fuera de globo**: **conservar en japonés original** y proteger en `zonas_protegidas` / `role: sfx`.
   - **Sonidos vocales dentro de globo**: limpiar y typear siempre (`¡GUAF!`, `HAA`, `¿MM?`, `FIUUU...`).
   - **Carteles de fondo**: NO limpiar ni traducir letreros callejeros decorativos o bilingües irrelevantes para la trama; limpiar y typear únicamente carteles con carga narrativa, cómica o encuadrados en primer plano.
6. **Globos dobles y encadenados**:
   - Cotejar siempre la RAW y las marcas `LOBULOS(N)` de `resumen_rapido.txt`: cuando un contorno compartido contenga 2 o más lóbulos con intervenciones separadas, asignarle un ID por lóbulo mediante `partes` en orden de lectura original (derecha → izquierda / arriba → abajo), dejando margen en los estrechamientos/uniones y respetando los lóbulos vacíos. En lóbulos estrechos con honoríficos compuestos, permitir el salto limpio tras el guion (`Noa-` / `senpai`, `Rihito-` / `kun`).
7. **Control de calidad pre-entrega**:
   - Cero capas residuales de Photoshop (`LOREM IPSUM`), cero desbordes sobre el marco del globo, signos `¿?` y `¡!` siempre balanceados, y validación obligatoria con `paralelo.py validar <cap> --verificar-mascaras`.

---

## 5. Historial de Sincronización con Mangas Analizados

- **Act. #1 (`AYAKASHIKARI` — Caps. 1–25)**: Incorporada paleta completa de acción sobrenatural (`LaffayetteComicPro`, `CCAstroCityIntItalic`, `HotPotatoRegular`, `CCSlaphappy`, `KomikaBoo`, `GangofThree`, `AgencyFB-Bold`, `Cambria-Bold`, `BebasNeue`), regla de *Sentence case* tras `...`, política de SFX/letreros urbanos y estructura de páginas de créditos del scan.
- **Act. #2 (`BLUE URSUS` / `BKUE URSUS` — Caps. 1–45)**: Incorporado preset de artes marciales/delincuentes, cartelas jerárquicas en `Cambria-Bold` Small Caps, globos grises/negros de aura con `CCSlaphappy` + trazo blanco `4–6 px`, `DKCanoodle-Regular` en cajas rugosas y preservación de grafitis urbanos.
- **Act. #3 (`MORINO` — Caps. 2–11)**: Incorporado preset *Slice-of-Life* / comedia escolar en **alta y baja real** con la familia `CCComicrazy-Roman` / `CCComicrazy-Italic` / `CCComicrazy-BoldItalic`, escala para lienzos web (`~1409 × 2100 px`), globos con aire amplio y manejo de RAWs provenientes de inglés.
- **Act. #4 (`SALAMANDER` — Caps. 1–11)**: Incorporado estándar completo de comedia romántica escolar (`CCKissAndTell` en *Sentence case* + `CCAbsolutelyFabulous` en énfasis/gritos con interlineado `0.91`, `TTLOADV2` para audio/chat digital, `CCGantz---Black` para carteles, `DeadheadRough` en minúsculas para títulos unificados y `DKDisplayPatrol-Regular` con interlineado `0.80` para frases ominosas), además de la carga automática por serie desde `skills/mangas/<serie>/perfil_tipografico.json`.
- **Act. #5 (`NOA-SENPAI` — Caps. 1–8 + Extra 001)**: Incorporado preset de comedia romántica de oficina / slice-of-life expresivo sobre lienzos `1440 × 2048 px` (`MeanwhileRegular`, `KomikaBoo`, `CCGantz---Black`, `KomikaHand`, `CCJimLeeBoldItalic`, `Augie`, `ArialMT`, `Arial-BoldMT`, más equivalentes instalados `AstounderRoundLCBB-Regular`, `ProximaNovaSoftW03-Bold`, `AvenirNextRoundedW01-Bold` y `AstounderRoundBB-Bold`), soporte de `fuente_simbolos` (`NeetsHandRegular`) para `♡`/`☆` y herencia de `alineacion` desde `perfil_tipografico.json` en `typeo_core.py`.
- **Act. #6 (`ISEKAI WALKING` — Ref. `SCAN` 71–74 + Caps. 91–98)**: Incorporado preset de isekai/fantasía de aventura en formato web K Manga (`960 × 1378 px`, `LaffayetteComicPro`, `CCAstroCityIntItalic`, `CCAstroCityInt-BoldItalic`, `HotPotatoRegular`, `CCKissAndTell-BoldItalic`, `KomikaBoo`, `Augie`, `BebasNeue` y `ProximaNovaSoftW03-Bold` para `Paso NN: ...`), con preservación de glosas SFX inglesas y detección automática de alias `isekai-que-caminas` / `isekai-walking`.
