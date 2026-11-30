---
name: typeo-salamander
description: >-
  Estándar personalizado de typeo, tipografía en alta y baja, composición y traducción para el manga
  SALAMANDER. Usar siempre al preparar perfiles, geometría, guiones, limpieza o typeo de capítulos de Salamander.
---

# Skill de Typeo y Estilo Editorial: SALAMANDER

Instrucciones exactas de tipografía, limpieza, composición y adaptación al español latinoamericano extraídas del análisis completo de los capítulos 1 al 10 en `C:\Users\USER\Desktop\SCAN\SALAMANDER` y de los 18 PSD corregidos del capítulo 11 (`salamander-011`).

- **Glosario vivo de la serie**: [glosario.md](./glosario.md)
- **Perfil tipográfico JSON verificado**: [perfil_tipografico.json](./perfil_tipografico.json)

---

## 1. Ficha Técnica, Lienzos y Páginas del Scan

- **Título de la serie**: *SALAMANDER*
- **Carpeta de referencia en SCAN**: `C:\Users\USER\Desktop\SCAN\SALAMANDER` (caps. 1–11)
- **Resoluciones estándar de trabajo**:
  - Página simple: **`1360–1470 × 2100 px`** (estándar típico de los últimos capítulos: **`1389–1430 × 2100 px`**).
  - Página doble (*spread*): **`2844 × 2100 px`**.
- **Páginas de plantilla del scan (excluir al procesar RAWs)**:
  - `0.jpg` (créditos *Worms Organization*), `01.2.jpg`, `1.1.jpg`, `1.3.jpg`, `1000.jpg`, `1002.jpg`.
- **Reglas de limpieza estrictas**:
  - `text[].polygon` debe rodear **únicamente las letras** con margen interior, sin tocar ni invadir los bordes negros de los globos. Nunca marcar bordes de globos dentro de `polygon` para evitar borrar contornos de globos al limpiar.
  - En títulos de portada o rótulos sobre la cinta negra con flamas o textura/arte (`capítulo N: ...`), usar siempre **`limpieza: "generativa"`** (nunca `"negro"` plano si no es negro sólido puro).
  - **SFX dibujados fuera de globo**: conservar intactos los SFX en japonés o inglés estilizado del arte (`FWSH`, `BAM`, `DASH`, `SHUDDER`, `TMP`, `TA-DA`, `BADUMP`) y protegerlos en `zonas_protegidas` / `role: sfx`.

---

## 2. Mapa Exacto de Fuentes Predeterminadas por Rol Tipográfico (Base `1389 × 2100 px`)

> **Regla transversal de caja (CRÍTICO)**:
> Las fuentes cómicas principales de *Salamander* (`CCKissAndTell`, `CCAbsolutelyFabulous`, `TTLOADV2`, `CCGantz---Black`, `DKDisplayPatrol-Regular`) dibujan glifos en mayúsculas/versalitas de cómic, pero **todo el texto del guion DEBE escribirse en *Sentence case* (alta y baja real)** — **NUNCA TODO MAYÚSCULAS** — para activar las versalitas correctas y que la `I` con barra aparezca únicamente en mayúscula inicial o nombres propios.
> - **`murmullo` (`NeetsHandRegular`)**: renderiza **minúsculas manuscritas reales** en alta y baja.
> - **`titulo` (`DeadheadRough`)**: escribir **todo en minúsculas** (`capítulo 11: el cerezo del distanciamiento`) para usar sus glifos más limpios.

Todas las rutas han sido verificadas en `%LOCALAPPDATA%\Microsoft\Windows\Fonts`:

| Rol MANGAIA (`rol_fuente`) | Contexto visual en *Salamander* | Fuente exacta (Archivo) | Nombre PostScript | Tamaño base (`px`) | Interlineado | Caja | Relleno y Trazo |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| **`normal`** | Diálogo tranquilo/cotidiano en globos ovalados o redondos | `CC-KISSANDTELL-REGULAR.TTF` | `CCKissAndTell` | `18–34 px` | `1.11` | *Sentence case* | Negro `#000000`, sin trazo |
| **`grito`** | Exclamaciones intensas, globos dentados/espinosos, pánico o energía | `CCAbsolutelyFabulous.otf` | `CCAbsolutelyFabulous` | `24–90 px` *(med. `~40–60 px`)* | `0.91` | *Sentence case* | Negro `#000000`, sin trazo |
| **`emocion`** | Réplicas entusiastas de fangirl, énfasis cómico o explicación animada *(y alternativa `KomikaJam` para shock cómico)* | `CCAbsolutelyFabulous.otf` *(alt: `KOMIKJ.ttf`)* | `CCAbsolutelyFabulous` / `KomikaJam` | `24–60 px` | `0.91` | *Sentence case* | Negro `#000000`, sin trazo |
| **`pensamiento`** | Monólogos internos, pensamientos sobre fondo oscuro/trama (`No…`) y rótulos internos | `CC-KISSANDTELL-BOLD-ITALIC.TTF` | `CCKissAndTell-BoldItalic` | `24–38 px` | `1.11` | *Sentence case* | Negro `#000000`; **trazo blanco `6 px`** si pisa arte/trama |
| **`fuera_globo`** | Réplicas o exclamaciones flotantes fuera de globo (`¿¡Quéeee?!`, `¡Ni de broma!`) | `CC-KISSANDTELL-BOLD-ITALIC.TTF` | `CCKissAndTell-BoldItalic` | `24–73 px` | `1.11` | *Sentence case* | Negro `#000000` + **trazo exterior blanco `6 px`** sobre arte/trama |
| **`murmullo`** | Susurros, coletillas suaves en letras chicas (`¿Qué exactamente?`, `¡Te paso el link!`) | `NeetsHand-Modificado.otf` *(alt: `CC-KISSANDTELL-ITALIC.TTF`)* | `NeetsHandRegular` / `CCKissAndTell-Italic` | `18–24 px` | `1.11` | Alta y baja real | Negro `#000000`, sin trazo |
| **`narrador`** | Cajas narrativas estándar o recuadros de transición | `CC-KISSANDTELL-ITALIC.TTF` *(alt ficha: `CCAbsolutelyFabulous.otf`)* | `CCKissAndTell-Italic` | `20–42 px` | `1.11` | *Sentence case* | Negro `#000000`, sin trazo |
| **`cartel`** | Títulos de canal/tarjetas destacadas (`Canal oshidori`) | `CC-Gantz-Black.ttf` *(PS en TTF: `CCGantz - Black`)* | `CCGantz---Black` | `34–68 px` | `1.11` | *Sentence case* | Negro `#000000` + **trazo blanco `4 px`** sobre arte |
| **`pantalla`** | Audio/diálogos que salen del celular/video (`TTLOADV2`, `0.91`); encabezados de canal (`CCGantz---Black`); botones UI (`CCMegaCityUptown-Regular`); posts de redes (`CCKissAndTell-BoldItalic`) | `TT LOAD V2.TTF` *(predet.)* / `CC-Gantz-Black.ttf` / `CCMegaCityUptown-Regular.ttf` / `CC-KISSANDTELL-BOLD-ITALIC.TTF` | `TTLOADV2` / `CCGantz---Black` / `CCMegaCityUptown-Regular` / `CCKissAndTell-BoldItalic` | `22–68 px` | `0.91` *(1.11 en encabezados/UI)* | *Sentence case* | Negro `#000000`, sin trazo |
| **`impreso`** | Subtítulos digitales, tarjetas de video o impresos de chat/pantalla | `TT LOAD V2.TTF` | `TTLOADV2` | `22–65 px` | `0.91` | *Sentence case* | Negro `#000000`, sin trazo |
| **`miedo`** | Frases sombrías, ominosas o de mal augurio (`Es un punto de poder inverso.`) | `DK_Display_Patrol_ES_completo_arreglao.otf` | `DKDisplayPatrol-Regular` | `25–94 px` | `0.80` | *Sentence case* | Negro `#000000`, sin trazo |
| **`titulo`** | Título del capítulo en la cinta negra de portada | `Deadhead Rough.ttf` | `DeadheadRough` | `29–46 px` | `0.91` | **Minúsculas** | Blanco `#FFFFFF`, sin trazo exterior (opcional resplandor negro suave `4 px`), en **1 sola capa** |

### Criterio de selección entre `normal` (`CCKissAndTell`) y `emocion` / `grito` (`CCAbsolutelyFabulous`)
Del análisis de los 18 PSD corregidos de `salamander-011`:
- Usar **`normal`** (`CCKissAndTell`) para conversación calmada, comentarios casuales, dudas simples (`¿Eh?`, `Ustedes… eh…`, `Lo vi.`).
- Usar **`emocion`** o **`grito`** (`CCAbsolutelyFabulous`) cuando el personaje grite, entre en pánico cómico, hable con entusiasmo de fan/fangirl, o en réplicas enfáticas con `¡!` / `¿¡?!` intensas aunque el globo sea ovalado normal (ej. explicaciones efusivas sobre *Canal Oshidori*, advertencias urgentes de Ryuga o Sara-senpai).
- Usar **`pantalla`** / **`impreso`** (`TTLOADV2`, interlineado `0.91`) para todo diálogo reproducido desde teléfono o video (*Canal Oshidori*).

---

## 3. Reglas Específicas de Composición, Guion y Exclusiones

1. **Título de capítulo unificado en 1 sola capa**:
   - Combinar número y subtítulo en una única capa de texto en minúsculas (`capítulo 11: el cerezo del distanciamiento`) usando `DeadheadRough` en blanco `#FFFFFF`, **sin** dividir `CAPÍTULO N:` en otra capa separada.
2. **Qué NO traducir ni typear (verificado en `salamander-011`)**:
   - **No** traducir ni typear notas marginales de letreros explicativos (`*LETRERO: AMIGA DE LA INFANCIA`, `*LETRERO: SALA DEL CONSEJO ESTUDIANTIL`).
   - **No** traducir ni typear contadores, hashtags ni etiquetas decorativas repetidas de la UI de directos (`DIRECTO DE EMERGENCIA`, `1.3K ME GUSTA · 52K VIENDO`, `#CANALOSHIDORI`).
   - **No** typear jadeos o respiraciones repetitivas sin aporte semántico (`Jaa…` / `Haa…` / `HUFF`), ni globos de exclamación/signo puro (`!!`, `HAH!`) protegidos por `text_policy.py`.
   - Conservar pequeñas onomatopeyas en globitos como `¡hah!` solo cuando reemplazan o acompañan una réplica real del personaje dentro del globo.
3. **Separación de tonos mixtos en un mismo globo**:
   - Si un globo mezcla una exclamación fuerte con una coletilla susurrada (ej. pág. 08: `¿¡Lo sabían?!` + `¿Qué exactamente?`), separarlas en dos capas/zonas: la principal en `grito`/`emocion` (`CCAbsolutelyFabulous`) y el susurro en `murmullo` (`NeetsHandRegular`).
4. **Símbolos y caracteres faltantes**:
   - Las fuentes de la serie no incluyen el glifo `☆` (se gestiona con fuente de símbolos o se omite si no aplica), y `NeetsHandRegular` / `CCGantz---Black` carecen de `ü`/`Ü` (el motor convierte `ü`→`u` automáticamente solo si falta en el `cmap`).
5. **Cuadros RPG**:
   - Preservar la estética de cuadros RPG (`SARA · HP 135/135`, `MANDA · ATK 9999`) sin traducir `HP` ni `ATK`.

---

## 4. Activación Automática en MANGAIA

Cualquier capítulo cuyo nombre identifique a esta serie (ej. `salamander-012`) o que pase `--serie salamander` en `iniciar_mangaia.ps1`, `iniciar_lote_mangaia.ps1`, `paralelo.py` o `mangaia.py` carga automáticamente:
1. Las fuentes predeterminadas, tamaños, caja (`Sentence case` / `lower`), interlineado (`1.11`, `0.91`, `0.80`), colores y trazos desde [perfil_tipografico.json](./perfil_tipografico.json).
2. Los enlaces obligatorios a esta skill y a [glosario.md](./glosario.md) dentro de los encargos generados en `encargos_chat/`.
