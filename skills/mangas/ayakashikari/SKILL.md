---
name: typeo-ayakashikari
description: >-
  Estándar personalizado de typeo, tipografía, composición y traducción para el manga
  AYAKASHIKARI (Kanoka: El Cazador de Demonios). Usar siempre que se preparen perfiles,
  geometría, guiones, limpieza o typeo de capítulos de Ayakashikari / Kanoka.
---

# Skill de Typeo y Estilo Editorial: AYAKASHIKARI (*Kanoka: El Cazador de Demonios*)

Esta skill define las instrucciones exactas de tipografía, jerarquía visual, composición y adaptación al español latinoamericano extraídas del análisis completo de los capítulos 1 al 25 en `C:\Users\USER\Desktop\SCAN\AYAKASHIKARI`.

Consulta siempre el glosario vivo de la serie antes de traducir o revisar un capítulo:
- **Glosario de la serie**: [glosario.md](./glosario.md)
- **Perfil tipográfico JSON (fuentes y métricas verificadas)**: [perfil_tipografico.json](./perfil_tipografico.json)

---

## 1. Ficha Técnica del Manga y Lienzos

- **Título en español**: *KANOKA: EL CAZADOR DE DEMONIOS*
- **Carpeta de referencia en SCAN**: `C:\Users\USER\Desktop\SCAN\AYAKASHIKARI`
- **Logo reusable**: `C:\Users\USER\Desktop\SCAN\AYAKASHIKARI\titulo.png` (PNG transparente: `KANOKA` en textura rojo sangre oscura con trazo fino + subtítulo `EL CAZADOR DE DEMONIOS` en pincel negro con halo sutil).
- **Resoluciones estándar de trabajo**:
  - Página simple: **`2000 × 2839 px`** (en tomos recientes/caps 23–25: **`2000 × 2844 px`**).
  - Página doble (*spread*): **`4000 × 2836 px`** / **`4000 × 2839 px`**.
- **Páginas fijas del scan (no forman parte de las RAW japonesas)**:
  - `0.jpg`: Créditos (*Worms Organization*).
  - `1.1.jpg` / `1.3.jpg`: Banners promocionales de lectura anticipada (`1920 × 1080 px`).
  - `1000.jpg` / `1002.jpg`: Páginas finales de donaciones / reclutamiento.

---

## 2. Mapa Exacto de Fuentes por Rol Tipográfico

Todas las fuentes listadas abajo están **instaladas y verificadas** en `%LOCALAPPDATA%\Microsoft\Windows\Fonts` o `C:\Windows\Fonts`. Las métricas en píxeles corresponden a una página estándar de **`2000 × 2839 px`**:

| Rol MANGAIA (`rol_fuente`) | Contexto visual en *Ayakashikari* | Fuente exacta (Archivo) | Nombre PostScript | Tamaño base (`px`) | Caso / Mayúsculas | Relleno y Trazo |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **`normal`** | Diálogo estándar en globos ovalados, redondos o dobles | `Jaws Comic Pro JY.ttf` *(Laffayette Comic Pro)* | `LaffayetteComicPro` | `52–60 px` *(altura cap ~44–48 px)* | **Sentence case** *(1.ª letra de oración alta; resto small-caps)* | Negro `#000000`, sin trazo |
| **`pensamiento`** | Monólogo interno sin recuadro, suspiros tensos o texto sobre fondo blanco abierto | `CC Astro City Int Italic.ttf` | `CCAstroCityIntItalic` | `46–54 px` | MAYÚSCULAS *(o Sentence case)* | Negro `#000000` (trazo blanco `5–6 px` si pisa trama) |
| **`fuera_globo`** | Texto flotante sobre trama, líneas cinéticas o fondo gris (`KANOKA-SAN...`, `¿UN OSO...?`) | `CC Astro City Int Bold Italic.ttf` | `CCAstroCityInt-BoldItalic` | `46–58 px` | MAYÚSCULAS | Negro `#000000` + **trazo exterior blanco `#FFFFFF` de `5–7 px`** |
| **`grito`** *(estándar / cómico)* | Globos espinosos de energía, reclutamiento, réplicas fuertes o cómicas | `Hot Potato.ttf` | `HotPotatoRegular` | `68–84 px` | MAYÚSCULAS | Negro `#000000` (trazo blanco `6 px` si va sobre gris) |
| **`grito`** *(pánico / shock)* | Globos de explosión por pánico extremo (`¡¿NO SE SUPONE QUE LOS DEMONIOS SON INOFENSIVOS?!`) | `CC Slaphappy.otf` | `CCSlaphappy` | `85–125 px` | MAYÚSCULAS | Negro `#000000`, interlineado cerrado (`0.95–1.02`) |
| **`emocion`** *(solemne / grave)* | Sentencias serias o intimidantes en globos normales (`OLVÍDATE DE NOSOTROS...`, `SÍ QUE QUEDA ALGO.`) | `KGLETHERGOSOLID.ttf` *(con Faux Bold o `Hot Potato.ttf`)* | `KGLETHERGOSOLID` | `90–135 px` | MAYÚSCULAS | Negro `#000000`, compacto |
| **`miedo`** *(temblor / llanto)* | Globos de contorno ondulado, voz quebrada o miedo (`NO PUEDO CREER QUE HAYA FALLECIDO...`) | `KomikaBoo.ttf` | `KomikaBoo` | `38–48 px` | Sentence case / MAYÚSCULAS | Negro `#000000` |
| **`miedo`** *(demonio / horror)* | Habla monstruosa de demonios grotescos o grito desgarrador (`¿QUE SI SAEMI-CHAN FUE COMIDA?`, `¡¡¡NOOOOOOO!!!`) | `CCPrimalScreamIntRegular.ttf` *(alt: `BeelzebrushBlackBB_italic.otf`)* | `BeelzebrushBlackBB-Italic` *(nota: PS de PrimalScream es `Untitled`)* | `95–130 px` | MAYÚSCULAS | Negro `#000000` |
| **`narrador`** *(recuadro seco / acción)* | Cajas rectangulares de narración de combate o réplica seca (`MI INSTINTO GRITÓ: "¡HUYE!".`, `ESTO NO ES UNA VENTA...`) | `CC Slaphappy.otf` o `CCTimSaleBrush Italic.ttf` | `CCSlaphappy` / `CCTimSaleBrush-Italic` | `52–85 px` | MAYÚSCULAS | Negro `#000000` en caja blanca |
| **`narrador`** *(memoria / solemne)* | Cajas cuadradas de flashback emotivo o pasado familiar (`ESA FUE LA ÚLTIMA CONVERSACIÓN...`, `...HABÍA UNA ALDEA...`) | `cambriab.ttf` *(Cambria Bold)* | `Cambria-Bold` | `36–44 px` | **Versalitas (Small Caps)** / Sentence case | Negro `#000000` en caja blanca |
| **`impreso`** *(informes / listas)* | Informes de la Agencia, letreros internos (`ÁREA DE BEBIDAS`) o listas cómicas sobre negro (`SALIDA DE TOKIO ↓ ...`) | `Bebas Neue.otf` *(informes alt: `DK Frozen Memory.otf`)* | `BebasNeue` | `44–62 px` | MAYÚSCULAS | Negro sobre blanco, o Blanco `#FFFFFF` sobre fondo negro |
| **`titulo`** *(capítulo)* | numeración y nombre del capítulo (`CAPÍTULO 6: CARACOL`, `CAPÍTULO 18: SEPARACIÓN`) | `Agency FB Bold.TTF` | `AgencyFB-Bold` | `110–145 px` | MAYÚSCULAS | **Relleno blanco `#FFFFFF` + trazo exterior negro `#000000` de `6–8 px`** |
| **`titulo`** *(lore / prólogo)* | Textos épicos sobre franjas negras o introducción al folclore yokai (`VIVIR SIGNIFICA ARREBATAR.`) | `go3v2.ttf` *(Gang of Three)* | `GangofThree` | `75–120 px` | MAYÚSCULAS | Blanco `#FFFFFF` sobre negro (o negro + trazo blanco `6 px` sobre arte) |
| **`murmullo`** | Tartamudeo muy débil en alta/baja (`¿Qu-qué...? ¿Cómo ha pasado esto?`) o exclamación suave (`¡Lle-gamos!`) | `NeetsHand-Modificado.otf` / `Jaws Comic Pro JY.ttf` | `NeetsHandRegular` | `36–44 px` | Alta y baja real | Negro `#000000` |

> **Nota técnica para MANGAIA (`typeo_core.py`)**: Cuando se ejecute el pipeline automático estándar sin cambiar `traduccion_typeo/config/typeo_fuentes.json`, clasifica rigurosamente cada bloque con los `rol_fuente` de la primera columna (`normal`, `pensamiento`, `fuera_globo`, `grito`, `emocion`, `miedo`, `narrador`, `impreso`, `titulo`, `murmullo`). Si se desea renderizar con la paleta exacta de *Ayakashikari*, usa las rutas definidas en [perfil_tipografico.json](./perfil_tipografico.json) (evitando `CCPrimalScreamIntRegular.ttf` en scripts JSX automáticos porque su PostScript interno es `Untitled`; usar `BeelzebrushBlackBB_italic.otf` con PS `BeelzebrushBlackBB-Italic` como sustituto directo automatizable).

---

## 3. Reglas de Composición, Caja y Puntuación

1. **Regla de oro de `Sentence case` en `LaffayetteComicPro` (`normal`)**:
   - `Laffayette Comic Pro` diferencia mayúsculas (más altas y con remate en `U`, `I`, `J`) de minúsculas (versalitas *small-caps* uniformes).
   - **Siempre escribir los guiones en oración normal (*Sentence case*)**: mayúscula solo al inicio de oración y en nombres propios (`Kanoka`, `Meguri`, `Tsukimura`, `Asahina`, `Shinjuku`, `Gegai`, `Unidad Cero`).
   - **Continuación con puntos suspensivos (`...`)**:
     - Si un globo continúa una frase partida del globo anterior (`...los pies inconscientemente buscan el camino`), **NO** capitalizar la primera palabra tras `...` salvo que sea nombre propio (`...Onihito es mi hermana jurada.`).
2. **Geometría de línea (Diamante / Ovalado)**:
   - Los globos en *Ayakashikari* son mayoritariamente **elipses verticales estrechas** (proporción japonesa).
   - Componer en silueta de **diamante/óvalo**: líneas superior e inferior más cortas, cuerpo central más ancho, centrado horizontal y óptico vertical (descontando el rabillo del globo).
   - Margen interno mínimo respecto al borde del globo: **`14–18 px`** en globos medianos y **`8–10 px`** en globos pequeños.
3. **Partición silábica (Guionado)**:
   - Se **permite y recomienda** partir palabras largas con guion (`-`) en globos verticales estrechos cuando evita encoger la fuente por debajo de `42 px` (ej. `intere-sante`, `inconsci-entemente`, `analó-gica`, `entre-namiento`).
   - Nunca dejar sílabas huérfanas de 1 sola letra ni cortar nombres propios cortos (`Kanoka`, `Gegai`).
4. **Puntuación y símbolos**:
   - Usar siempre signos de apertura y cierre en español (`¿...?`, `¡...!`), incluso en combinaciones de sorpresa/pánico (`¡¿...?!` o `¿¡...!?`, manteniendo consistencia dentro del mismo capítulo: preferir **`¡¿...?!`**).
   - Puntos suspensivos: usar tres puntos simples `...` pegados a la palabra. En globos mudos verticales de silencio, colocar 3 o 4 puntos apilados verticalmente centrados (`⋮`).
   - Notas musicales y corazones en diálogos de demonios (`RIPI-RIPI ♪`, `ESO DUEEELE... ♡`): conservar el símbolo al final o en línea inferior centrada.

---

## 4. Política de Limpieza, Carteles y SFX

1. **Onomatopeyas (SFX) dibujadas en el arte**:
   - **SE CONSERVAN EN JAPONÉS ORIGINAL** (`ビキビキッ`, `ドシャ`, `ずーん`, `ガサ`, `カシュ`, `ひらひら`). No borrarlas ni traducirlas encima; registrarlas como `role: sfx` / `zonas_protegidas` para que las capas de texto nunca las pisen.
2. **Sonidos vocales dentro de globos**:
   - Todo sonido dentro de globo (`¡GUAF!`, `GUAU`, `HAA HAA`, `FIUUU...`, `RIPI-RIPI ♪`, `¿MM?`) **SÍ se limpia y se typea**.
3. **Carteles y letreros de escenario**:
   - **Letreros ambientales decorativos o bilingües** (ej. carteles de estación `新宿駅 Shinjuku Station`, letreros pequeños de callejones en Kabukichou, menús diminutos de fondo): **NO se limpian ni se typean**; dejar el arte intacto.
   - **Letreros narrativos o cómicos encuadrados** (ej. `ÁREA DE BEBIDAS` en viñeta dedicada, `OFICINA DE CONTROL DE CRIATURAS SOBRENATURALES - SALA DE ENTRENAMIENTO`): **SÍ se limpian y se typean**, aplicando sesgado/inclinación (`rotacion` / perspectiva) si el cartel físico está en escorzo.
4. **Colocación del título de capítulo**:
   - En la portada o página de título del capítulo: colocar el PNG `titulo.png` (*KANOKA: EL CAZADOR DE DEMONIOS*) en esquina inferior o superior despejada y debajo/al lado `CAPÍTULO X: TÍTULO` en `Agency FB Bold` blanco con trazo negro grueso (`6–8 px`).

---

## 5. Flujo de Trabajo y Actualización Continua

1. **Antes de traducir**: leer [glosario.md](./glosario.md) para respetar nombres exactos, cargos de la Agencia, términos sobrenaturales (*Demonio*, *Cazador de Demonios*, *Gegai*, *Unidad Cero*) y la relación *tú / usted* entre cada par de personajes.
2. **Durante la preparación MANGAIA**:
   - Generar propuestas y recortes con `traduccion_typeo/scripts/paralelo.py preparar <cap>`.
   - Asignar `rol_fuente` en perfiles y guion siguiendo la tabla de la Sección 2.
   - Validar que ninguna caja quede con texto de relleno accidental (evitar clics sueltos de herramienta Texto como `LOREM IPSUM`) y ejecutar `paralelo.py validar <cap> --verificar-mascaras`.
3. **Al terminar cada capítulo nuevo**:
   - Añadir en [glosario.md](./glosario.md) cualquier personaje nuevo, aldea, clase de demonio, división de la Agencia o arma *Gegai* que haya aparecido, indicando el capítulo de debut.
   - Si aparece un recurso tipográfico inédito, registrarlo aquí y sincronizar el resumen correspondiente en `skills/mangas/manga-general/SKILL.md`.
