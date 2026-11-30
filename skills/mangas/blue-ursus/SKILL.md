---
name: typeo-blue-ursus
description: >-
  Estándar personalizado de typeo, tipografía, composición y traducción para el manga
  BLUE URSUS (carpeta BKUE URSUS en SCAN). Usar siempre al preparar perfiles, geometría,
  guiones, limpieza o typeo de capítulos de Blue Ursus.
---

# Skill de Typeo y Estilo Editorial: BLUE URSUS (`BKUE URSUS`)

Instrucciones exactas de tipografía, efectos de capa, composición y adaptación al español latinoamericano extraídas de los capítulos 1 al 45 (incluido `9.5`) en `C:\Users\USER\Desktop\SCAN\BKUE URSUS`.

- **Glosario vivo de la serie**: [glosario.md](./glosario.md)
- **Perfil tipográfico JSON verificado**: [perfil_tipografico.json](./perfil_tipografico.json)

---

## 1. Ficha Técnica y Lienzos

- **Título oficial**: *BLUE URSUS*
- **Carpeta de referencia en SCAN**: `C:\Users\USER\Desktop\SCAN\BKUE URSUS` *(nota: la carpeta tiene el typo `BKUE URSUS`, pero en créditos y textos el nombre es siempre **`BLUE URSUS`**)*.
- **Resoluciones estándar**:
  - Página simple: **`2000 × 2835 px`** (caps 1–27) / **`2000 × 2833 px`** (caps 28–45).
  - Página doble (*spread*): **`2400 × 1707 px`** / **`4000 × 2835 px`**.
- **Plantillas del scan (excluir al procesar RAWs)**: `0.jpg` (créditos *Worms Organization*), `01.2.jpg`, `1.1.jpg`, `1.3.jpg`, `1000.jpg`, `1002.jpg`.

---

## 2. Mapa Exacto de Fuentes por Rol Tipográfico (Base `2000 × 2835 px`)

| Rol MANGAIA (`rol_fuente`) | Contexto visual en *Blue Ursus* | Fuente exacta (Archivo) | Nombre PostScript | Tamaño base (`px`) | Caso / Caja | Relleno y Trazo |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **`normal`** | Diálogo general en globos redondos/ovalados o dobles | `Jaws Comic Pro JY.ttf` *(Laffayette Comic Pro)* | `LaffayetteComicPro` | `46–56 px` | **Sentence case** *(1.ª letra alta + small-caps)* | Negro `#000000`, sin trazo |
| **`pensamiento`** *(flotante)* | Monólogo interno o narración explicativa flotante sobre degradado/arte (`CAP 1/4`, `CAP 1/8`) | `CC Astro City Int Italic.ttf` | `CCAstroCityIntItalic` | `44–52 px` | MAYÚSCULAS | Negro `#000000` + **trazo exterior blanco `#FFFFFF` de `6–8 px`** |
| **`pensamiento`** *(globo burbuja)* | Pensamiento analítico de combate en globo con burbujas (`cap 35/5`) | `NeetsHand-Modificado.otf` *(o `CC Astro City Int Italic.ttf`)* | `NeetsHandRegular` | `42–50 px` | **Alta y baja real** (*Sentence case*) | Negro `#000000`, sin trazo |
| **`grito`** *(callejero / locura / aura)* | Globos quebrados de pandilleras, público gritando o **globos grises/negros de aura intimidante** (`cap 35/5`, `cap 45/1`) | `CC Slaphappy.otf` | `CCSlaphappy` | `58–96 px` | MAYÚSCULAS | Negro `#000000` (**añadir trazo blanco `#FFFFFF` de `4–6 px`** cuando el globo es gris oscuro/negro) |
| **`emocion`** *(pesado / impacto)* | Amenazas frontales, remates graves o frases gigantes sobre impacto (`SI BAJAS LA GUARDIA TE VAN A DEVORAR, SEINA.`) | `KGLETHERGOSOLID.ttf` *(alt: `Hot Potato.ttf`)* | `KGLETHERGOSOLID` | `72–135 px` | MAYÚSCULAS | Negro `#000000` (**trazo blanco `#FFFFFF` de `7–9 px`** si va sin globo sobre el dibujo) |
| **`narrador`** *(cajas de apertura)* | Recuadros rectangulares o de borde rugoso de ambientación (`EN UNA CIUDAD...`, `LA ESCUELA GOKUMON...`) | `CCTimSaleBrush Italic.ttf` / `DK Canoodle.otf` | `CCTimSaleBrush-Italic` / `DKCanoodle-Regular` | `48–68 px` | MAYÚSCULAS | Negro `#000000` sobre caja blanca |
| **`impreso`** *(cartelas de presentación y fechas)* | Recuadros de doble marco con nombre/año/cargo (`MAYA YUKIMURA`, `SEINA AMAKI`, `ABRIL`, `3ER AÑO, KANAME ASO`) y diagramas de pandillas | `cambriab.ttf` *(Cambria Bold)* | `Cambria-Bold` | `34–54 px` *(nombre principal más grande que el cargo)* | **Versalitas (Small Caps)** | Negro `#000000` (o **trazo blanco `6 px`** cuando presenta edificios sobre el fondo: `EDIFICIO DE LA SEDE...`) |
| **`cartel` / `pantalla`** | Letreros relevantes, celulares o marcadores | `Bebas Neue.otf` | `BebasNeue` | `38–58 px` | MAYÚSCULAS | Según superficie |
| **`titulo`** | Rótulo `BLUE URSUS` y cabeceras de capítulo | `Agency FB Bold.TTF` | `AgencyFB-Bold` | `95–145 px` | MAYÚSCULAS | Negro `#000000` con trazo blanco `#FFFFFF` `6 px` (o viceversa) |
| **`miedo` / `murmullo`** | Voz temblorosa de delincuentes derrotadas o susurros | `KomikaBoo.ttf` / `NeetsHand-Modificado.otf` | `KomikaBoo` / `NeetsHandRegular` | `36–46 px` | Sentence case | Negro `#000000` |

---

## 3. Reglas Clave de Estilo y Composición en *Blue Ursus*

1. **Cartelas de presentación de luchadoras y pandilleras (sello distintivo de la serie)**:
   - Siempre usar **`Cambria Bold` en Versalitas (Small Caps)** centrada dentro del recuadro rectangular de doble borde.
   - **Jerarquía de dos tamaños** cuando hay título/cargo + nombre: líneas descriptivas arriba a `32–38 px` (`ESTUDIANTE DE NUEVO INGRESO DE LA ESCUELA GOKUMON PARA MUJERES:`) y el **NOMBRE DEL PERSONAJE** abajo a `48–56 px` (`MAYA YUKIMURA`, `NO MERCY SHISHIDO`).
2. **Globos oscuros de intimidación / aura de pelea**:
   - Muchas luchadoras hablan en globos rellenos de trama gris oscura o degradado negro (`cap 35`, `cap 45`). En todos ellos usar **`CC Slaphappy`** en negro `#000000` con **trazo exterior blanco nítido (`4–6 px`)** para garantizar contraste total sin tapar la textura del globo.
3. **Grafitis callejeros y SFX**:
   - Los muros de la Escuela Gokumon están llenos de **grafitis pintados en kanji e inglés** (`魂`, `殺`, `CRAZY`, `HELL`, `日本一バカ`): **JAMÁS limpiarlos ni traducirlos**, son parte integral del arte de fondo.
   - **SFX dibujados**: **conservar siempre en japonés original** y protegerlos en `zonas_protegidas`.
4. **Tono de traducción (Jerga delincuente vs. formalidad)**:
   - A diferencia de series formales, en *Blue Ursus* las delincuentes usan **español latinoamericano callejero y crudo sin censura** cuando el japonés es vulgar/agresivo (*"cabrona"*, *"relaja las nalgas"*, *"métete tu trato por el orto"*, *"desgraciadas"*), mientras que ejecutivas de lucha libre o senpais formales mantienen registro firme. Consultar [glosario.md](./glosario.md).
5. **Guionado y caja**:
   - Mantener *Sentence case* estricto en `LaffayetteComicPro` (`normal`) y división silábica limpia con `-` en globos estrechos (`informa-ción`, `especia-les`, `entre-tenimiento`).
