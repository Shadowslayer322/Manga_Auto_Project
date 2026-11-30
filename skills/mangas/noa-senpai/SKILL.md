---
name: typeo-noa-senpai
description: >-
  Estándar personalizado de typeo, tipografía, color, colocación por globo y traducción para el manga
  NOA-SENPAI (Noa-senpai es mi amiga / Noa-senpai wa Tomodachi., alias no-senpai). Usar siempre al
  preparar perfiles, geometría, guiones, limpieza o typeo de capítulos de Noa-senpai.
---

# Skill de Typeo y Estilo Editorial: NOA-SENPAI (*Noa-senpai es mi amiga*)

Instrucciones exactas de tipografía, colocación en globos, color, trazos y adaptación al español latinoamericano extraídas del análisis completo de **181 PSDs y 1,349 capas de texto** correspondientes a los capítulos 1 al 8 y Extra 001 (`C:\Users\USER\Downloads\PSD-20261126T170523Z-1-001\PSD`).

- **Glosario vivo de la serie**: [glosario.md](./glosario.md)
- **Perfil tipográfico JSON verificado**: [perfil_tipografico.json](./perfil_tipografico.json)

---

## 1. Ficha Técnica y Lienzos

- **Título en español**: *NOA-SENPAI ES MI AMIGA* (*Noa-senpai wa Tomodachi.*)
- **Carpeta de referencia analizada**: `C:\Users\USER\Downloads\PSD-20261126T170523Z-1-001\PSD` (Caps. `1`–`8` + `8.5` / Extra 001; 181 PSDs).
- **Resoluciones estándar de trabajo**:
  - Página simple: **`1440 × 2048 px`** a **`72 DPI`** (180/181 páginas).
  - Página doble (*spread*): **`2880 × 2048 px`** a **`72 DPI`** (ej. `1/0003.psd`).
- **Interlineado y espaciado**:
  - Estándar general: **`1.20`** (`AutoLeading 120 %` en Photoshop, `tracking: 0`).
  - Gritos compactos (`CCGantz---Black`): **`1.05`** (mediana real `1.046` en PSDs).
  - Miedo/llanto (`KomikaBoo`): **`1.15`** (`1.10–1.20` en PSDs).
  - Rótulos y títulos (`cartel`, `impreso`, `titulo`): **`1.10–1.15`**.
- **Respaldo de símbolos (`♡` y `☆`)**:
  - El perfil activa `NeetsHandRegular` (`NeetsHand-Modificado.otf`) como `fuente_simbolos` para conservar corazones (`♡`) y estrellas (`☆`) sin perderlos ni caer en `Myriad`.

---

## 2. Mapa Exacto de Fuentes por Rol Tipográfico (Base `1440 × 2048 px`)

> **Reglas críticas de caja y fuentes**:
> 1. **`Sentence case` obligatorio en fuentes de cómic all-caps/versalitas** (`MeanwhileRegular`, `KomikaBoo`, `CCGantz---Black`, `KomikaHand`, `CCJimLeeBoldItalic`): escribir **en alta y baja normal** (nunca todo mayúsculas) para activar la `I` con barras horizontales únicamente en inicio de oración o nombres propios y mantener trazos proporcionados.
> 2. **Alta y baja real (minúsculas reales)** en `emocion` (`AstounderRoundLCBB-Regular`), `murmullo` (`Augie`), `narrador` (`ProximaNovaSoftW03-Bold`), `pantalla` (`ArialMT`), `impreso` (`Arial-BoldMT`), `cartel` (`AvenirNextRoundedW01-Bold`) y `titulo` (`AstounderRoundBB-Bold`).
> 3. **Nota sobre equivalentes instalados**: Cuatro familias vistas en los PSDs originales (`MulledWineSeason`/`Goodlist`, `Hey Comic`, `MatchaMint` y `LTSaeada`/`Coolvetica`) no están instaladas en este equipo Windows; por ello `perfil_tipografico.json` asigna sus equivalentes visuales ya instalados y verificados (mismo grosor, densidad de tinta y caja). Si instalas los `.ttf`/`.otf` originales, puedes actualizar los campos `archivo` y `postscript` en [perfil_tipografico.json](./perfil_tipografico.json) sin tocar el código.

| Rol MANGAIA (`rol_fuente`) | En qué globo o contenedor va | Fuente activa instalada (`PostScript`) | Fuente original en PSDs | Tamaño base (`px`) | Interlineado | Caja | Color, trazo y alineación |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| **`normal`** | Diálogo cotidiano, tono seco/calmado de Rihito, oficina, globos ovalados estándar | `Meanwhile.ttf` (`MeanwhileRegular`) | `MeanwhileRegular` *(376 capas)* | `22–36 px` *(med. `30`)* | `1.20` | *Sentence case* | Negro `#000000` *(sin trazo; blanco `4 px` si pisa trama)*, centro |
| **`emocion`** | Globos de Noa alegre, efusiva, afectuosa o con brillos/flores/`♡`; réplicas cálidas | `Astounder Round LC BB.otf` (`AstounderRoundLCBB-Regular`) | `MulledWineSeason-Regular/Medium` + `Goodlist` *(292 capas)* | `24–48 px` *(med. `30–38`)* | `1.20` | Alta y baja real | Negro `#000000` *(trazo blanco `4 px` sobre trama)*, centro |
| **`miedo`** | Pánico, vergüenza, disculpas nerviosas, tartamudeo y llanto tembloroso en globos ovalados u ondulados | `KomikaBoo.ttf` (`KomikaBoo`) | `KomikaBoo` *(168 capas)* | `24–42 px` *(med. `30`)* | `1.15` | *Sentence case* | Negro `#000000` *(trazo blanco `5 px` si pisa arte)*, centro |
| **`grito`** | Exclamaciones intensas, globos dentados/espinosos, berrinches de Noa y réplicas explosivas | `CC-Gantz-Black.ttf` (`CCGantz---Black`) | `CCGantz - Black` *(99 capas)* | `32–72 px` *(picos `90–100`)* | `1.05` | *Sentence case* | Negro `#000000` *(trazo blanco `4 px` sobre trama; `8 px` en gigantes)*, centro |
| **`fuera_globo`** | Monólogos internos largos o comentarios flotando sobre ilustración/trama | `KOMIKAH.ttf` (`KomikaHand`) *(énfasis: `KOMIKHBI.ttf`)* | `KomikaHand` *(91 capas)* | `24–48 px` *(med. `30`)* | `1.20` | *Sentence case* | Negro `#000000` + **trazo blanco `4 px`** *(o blanco `#FFFFFF` sin trazo sobre fondo negro)* |
| **`pensamiento`** | Apartes cortos e irónicos (*tsukkomi* de Rihito) en globos de pensamiento o viñetas limpias | `CCJim Lee Bold Italic.ttf` (`CCJimLeeBoldItalic`) *(alt: `CCJIMLEE_W00_REGULAR.TTF`)* | `CCJimLeeBoldItalic` / `CCJimLee-Regular` *(53 capas)* | `24–44 px` *(med. `28–32`)* | `1.20` | *Sentence case* | Negro `#000000` *(trazo blanco `4 px` sobre trama)*, centro |
| **`murmullo`** | Voz apagada, sollozos contenidos (`snif`), desánimo silencioso o susurros débiles | `Augie.ttf` (`Augie`) *(alt: `NeetsHand-Modificado.otf`, `Inkfree.ttf`)* | `Augie` *(45 capas)* | `22–38 px` *(med. `30`)* | `1.20` | Alta y baja real | Negro `#000000`, sin trazo, centro |
| **`narrador`** | Cajas rectangulares de narración, contexto y transiciones temporales (`Sábado`, `Al día siguiente`) | `Proxima Nova Soft W03 Bold.ttf` (`ProximaNovaSoftW03-Bold`) | `Hey Comic` / `HeyComic-Medium` *(36 capas)* | `24–48 px` *(med. `36`)* | `1.20` | Alta y baja real | Negro `#000000` *(prólogo color Cap. 1: azul `#314489`; blanco `4 px` si pisa arte)*, centro |
| **`pantalla`** | Chats de RINE, chat laboral `@equipo 3d`, publicaciones y bio de Twitter | `arial.ttf` (`ArialMT`) *(alt UI: `segoeui.ttf`, llamada: `Helvetica Neue 65 Medium.ttf`)* | `ArialMT` / `ComicHelvetic` *(53 capas)* | `16–34 px` *(med. `24–30`)* | `1.20` | Alta y baja real | Negro `#000000` *(avisos de sistema en gris `#999999`)*, **izquierda** |
| **`impreso`** | Nombres de usuario en UI/Twitter (`Noako`, `Negiemon`), fichas de cargo (`Líder del equipo 3D: Toyotake`) | `arialbd.ttf` (`Arial-BoldMT`) *(cine: `CCJoeMad.otf`)* | `LTSaeada-Black/Bold` / `Coolvetica-Regular` *(12 capas)* | `24–48 px` | `1.15` | Alta y baja real | Negro `#000000`, sin trazo, centro |
| **`cartel`** | Remates cómicos encuadrados o destacados (`¡Es amor! ♡`, `27 Años`, `Noa-san.`) | `Avenir Next Rounded W01 Bold.ttf` (`AvenirNextRoundedW01-Bold`) | `LTSaeada-Black` / `HoneyandRaspberries` / `BananaSummerRegular` | `28–56 px` | `1.10` | Alta y baja real | Negro `#000000` *(trazo blanco `4 px` sobre arte)*, centro |
| **`titulo`** | Título de portada en cada capítulo (`Archivo NNN: ...` / `Extra NNN: ...`) | `Astounder Round BB Bold.otf` (`AstounderRoundBB-Bold`) | `MatchaMint` / `MatchaMint-Medium` *(9 portadas)* | `28–48 px` *(med. `30–36`)* | `1.15` | Alta y baja real | Negro `#000000` + trazo blanco `4–5 px` *(en portadas a color usar paleta pastel; sin trazo en blanco plano)*, **izquierda** |

### Variantes expresivas verificadas en los PSDs (fuentes instaladas listas para uso puntual)
- **Fangirl / réplica cómica melodramática (`CCSezWho`)**: `CCSezWho.ttf` (`30–63 px`) para explosiones de emoción tipo *fandom* (`¡¡Le dio "me gustaaaa"~!!`, `¡Eres un dios!`).
- **Desesperación caótica / pelea otaku (`DKSensoryOverload`)**: `DK Sensory Overload.ttf` (`63–77 px`) para colapsos cómicos (`¿Debería irme a morir o qué?`, `De verdad me quiero morir...`) o discusiones apasionadas sobre ships.
- **Película romántica en pantalla de cine (`CCJoeMad`)**: `CCJoeMad.otf` (`22–45 px`) usada en Cap. 4 para los diálogos de Ren-kun dentro de la película.
- **Discurso de apoyo firme y emotivo (`BeatDownAltsBB`)**: `BeatDownAltsBB.otf` (`41–66 px`, interlineado `~0.87`) usada cuando Negiemon consuela a Noa con firmeza en Cap. 7.
- **Hablar dormido / balbuceo ebrio (`InkFree`)**: `Inkfree.ttf` (`26–34 px`) usada cuando Rihito murmura dormido tras beber en Cap. 7.

---

## 3. Reglas de Colocación, Composición y Color

1. **Distinción tonal entre los dos protagonistas**:
   - **Rihito Otsuka** habla de forma seca, breve y pragmática → **`normal` (`MeanwhileRegular`)** en globos estándar, **`pensamiento` (`CCJimLeeBoldItalic`)** en apartes cortos irónicos y **`fuera_globo` (`KomikaHand`)** en sus reflexiones internas sobre la escena.
   - **Noa Saotome** cambia bruscamente de registro emocional → **`emocion` (`AstounderRoundLCBB-Regular`)** cuando está animada, cariñosa o en modo *senpai* brillante; **`miedo` (`KomikaBoo`)** cuando entra en pánico o llora temblando; **`murmullo` (`Augie`)** cuando se queda apagada y vulnerable; y **`grito` (`CCGantz---Black`)** cuando estalla en globos dentados.
2. **Contraste sobre dibujo y tramas (regla obligatoria de `AGENTS.md`)**:
   - Texto oscuro `#000000` dentro de **globo blanco plano** o caja narrativa blanca: **sin trazo** (`trazo_px: 0`).
   - Texto oscuro `#000000` **fuera de globo** sobre trama, dibujo o cabello/ropa: aplicar **contorno exterior blanco `#FFFFFF` editable** de **`4 px`** (o `5 px` en cuerpos > 42 px y `8 px` en gritos gigantes de ~90–100 px).
   - Texto sobre **fondo negro sólido o sombra densa** (como monólogos sobre fondo oscuro en Cap. 1 `0013.psd` o Cap. 3 `0088.psd`): usar **relleno blanco `#FFFFFF` sin trazo** (`trazo_px: 0`).
   - En avisos de sistema de mensajería (`Se ha eliminado este mensaje`), usar gris **`#999999`** en `pantalla` (`ArialMT`).
3. **Portadas y paleta de color**:
   - Formato obligatorio del rótulo de capítulo: **`Archivo NNN: <Subtítulo>`** (tres dígitos con ceros a la izquierda: `Archivo 001:`, `Archivo 008:`, y **`Extra NNN: <Subtítulo>`** para especiales).
   - En portadas en blanco y negro: negro `#000000` con trazo blanco `4–5 px` sobre arte (sin trazo si va sobre área blanca limpia).
   - En portadas o páginas de apertura **a color**: adaptar el color de relleno y contorno al esquema de la ilustración (referencias verificadas: Cap. 1 prólogo en azul `#314489`; Cap. 1 título en rosa `#F4BAC8` con trazo violeta `#4C489C`; Cap. 4 título en lavanda `#696DB4` con trazo rosado `#F7D5E6`).
4. **Limpieza tipográfica y signos en español**:
   - **Signos balanceados siempre (`¿?` y `¡!`)**: en los PSDs originales hubo omisiones de `¿` o `¡` de apertura y typos en títulos (`Arhivo`, `cibercafe`). Corregir siempre y verificar ortografía completa con tildes.
   - **División silábica con guion (`-`)**: permitida en globos verticales estrechos para conservar el tamaño de letra (`~26–32 px`) en lugar de encoger demasiado el texto.
   - **Cero capas residuales**: no dejar capas `Lorem Ipsum` ni capas vacías; conservar intactos los SFX dibujados en japonés y protegerlos en `zonas_protegidas`.

---

## 4. Activación Automática en MANGAIA

Cualquier capítulo cuyo nombre o parámetro `--serie` identifique a esta serie (`noa-senpai`, `no-senpai`, `noa-senpai-009`, `no-senpai-009`, `noa-senpai-wa-tomodachi`, `noa-senpai-es-mi-amiga`) carga automáticamente:
1. Las fuentes, tamaños, interlineados (`1.20` / `1.15` / `1.05`), caja, alineación (`izquierda` en `pantalla` y `titulo`), trazos y respaldo de símbolos (`NeetsHandRegular`) desde [perfil_tipografico.json](./perfil_tipografico.json).
2. Los enlaces obligatorios a esta skill y a [glosario.md](./glosario.md) dentro de los encargos generados en `encargos_chat/`.
