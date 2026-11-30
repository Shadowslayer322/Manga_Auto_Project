---
name: typeo-morino
description: >-
  Estándar personalizado de typeo, tipografía en alta y baja, composición y traducción para el manga
  MORINO (Morino-san no me deja en paz). Usar siempre al preparar perfiles, geometría, guiones,
  limpieza o typeo de capítulos de Morino.
---

# Skill de Typeo y Estilo Editorial: MORINO (*Morino-san no me deja en paz*)

Instrucciones exactas de tipografía, color de portada, composición y adaptación al español latinoamericano extraídas de los capítulos 2 al 11 en `C:\Users\USER\Desktop\SCAN\MORINO`.

- **Glosario vivo de la serie**: [glosario.md](./glosario.md)
- **Perfil tipográfico JSON verificado**: [perfil_tipografico.json](./perfil_tipografico.json)

---

## 1. Ficha Técnica y Lienzos

- **Título en español**: *MORINO-SAN NO ME DEJA EN PAZ*
- **Carpeta de referencia en SCAN**: `C:\Users\USER\Desktop\SCAN\MORINO`
- **Resoluciones estándar (escala menor que *tankoubon* de 2000 px)**:
  - Página simple: **`1372–1485 × 2100 px`** (estándar frecuente: **`1409 × 2100 px`**).
  - *Importante*: Debido al ancho menor (`~1409 px`), los tamaños en píxeles de diálogo son proporcionalmente más pequeños (`24–32 px`) que en series de `2000 px`.
- **Páginas de plantilla del scan (excluir al procesar RAWs)**: `0.jpg` (créditos *Worms Organization*), `01.2.jpg`, `1.1.jpg`, `1.3.jpg`, `1000.jpg`, `1002.jpg`.

---

## 2. Mapa Exacto de Fuentes por Rol Tipográfico (Base `1409 × 2100 px`)

> **Nota histórica de la serie**: En los primeros capítulos (`Cap. 2`) se usó temporalmente `LaffayetteComicPro` + `CCAstroCityIntItalic`, pero desde el **`Cap. 4` al `Cap. 11`** el estilo definitivo y oficial de *Morino* migró por completo a la familia **`CC Comicrazy` en alta y baja real (minúsculas reales)**. **Usar siempre el estándar definitivo (`CC Comicrazy`) en todos los capítulos nuevos.**

| Rol MANGAIA (`rol_fuente`) | Contexto visual en *Morino* | Fuente exacta (Archivo) | Nombre PostScript | Tamaño base (`px`) | Caso / Caja | Relleno y Trazo |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **`normal`** | Todo el diálogo cotidiano en globos ovalados/redondos | `CCComicrazy-Roman.ttf` | `CCComicrazy-Roman` | `24–32 px` | **Alta y baja real** (*Sentence case*: minúsculas reales) | Negro `#000000`, sin trazo |
| **`pensamiento`** | Globos de pensamiento (con circulitos `ooo`) y monólogos radiales internos de Mejiro | `CCComicrazy-Italic.ttf` | `CCComicrazy-Italic` | `26–34 px` | **Alta y baja real** | Negro `#000000`, sin trazo |
| **`grito` / `emocion`** | Réplicas exasperadas o cómicas de Mejiro (`¡Decídete antes de ponerte en la fila!`) | `CCComicrazy-Italic.ttf` *(o `CCComicrazy-BoldItalic.ttf`)* | `CCComicrazy-Italic` / `CCComicrazy-BoldItalic` | `36–46 px` | **Alta y baja real** | Negro `#000000`, sin trazo |
| **`fuera_globo` / `murmullo`** | Comentarios sueltos de Morino fuera de globo (`Yo te lo puedo quitar.`) o suspiros (`AH...`) | `CCComicrazy-Roman.ttf` / `NeetsHand-Modificado.otf` | `CCComicrazy-Roman` / `NeetsHandRegular` | `24–32 px` | Alta y baja real | Negro `#000000` (trazo blanco `4–5 px` si pisa trama) |
| **`cartel` / `impreso`** | Apuntes cómicos con flechas (`LAS OTRAS`), cartelas pequeñas (`PERRO GAMER`), nombres escritos en hojas (`NORUE MORINO`) | `Hot Potato.ttf` / `Agency FB Bold.TTF` / `NeetsHand-Modificado.otf` | `HotPotatoRegular` / `AgencyFB-Bold` / `NeetsHandRegular` | `26–38 px` | MAYÚSCULAS *(en etiquetas)* | Negro `#000000` |
| **`titulo`** *(logo en portada)* | Rótulo de 2 líneas `MORINO-SAN NO` / `ME DEJA EN PAZ` presente en cada portada de capítulo | `Hot Potato.ttf` | `HotPotatoRegular` | `95–120 px` | MAYÚSCULAS | Bicolor: **`MORINO` en lila `#73649D`** (`RGB 115, 100, 157`) + resto en **negro `#000000`**, con resplandor/trazo blanco suave si el fondo es oscuro |
| **`titulo`** *(subtítulo cap.)* | `Capítulo N: <Tema> lánguido/a` en portada | `Hot Potato.ttf` *(o display redondeada juguetona)* | `HotPotatoRegular` | `52–68 px` | Mixto / Sentence case | Negro `#000000` + **trazo exterior blanco `#FFFFFF` de `5–6 px`** |

---

## 3. Reglas Específicas de Composición y Limpieza

1. **Estética limpia y aireada (*Slice-of-Life* escolar)**:
   - A diferencia de los mangas de acción, los globos tienen **mucho aire blanco alrededor del texto** (el bloque de texto ocupa solo el `45–60 %` del ancho del globo). No inflar las fuentes para llenar todo el globo; mantener esa calma visual que refleja la personalidad lánguida de Morino.
2. **Alta y baja real (NO usar versalitas ni todo mayúsculas en diálogos)**:
   - Escribir todos los diálogos y pensamientos con ortografía estándar española en minúsculas y mayúsculas iniciales (`¿Por qué me sigues?`, `Estoy descansando.`).
   - En `CCComicrazy-Roman`, verificar tildes (`á, é, í, ó, ú`) y signos `¿?` `¡!`.
3. **Tratamiento de RAW en inglés vs. japonés (SFX)**:
   - Muchos capítulos provienen de edición en inglés donde coexisten SFX japoneses y pequeños SFX ingleses (`CLAMOR`, `TICK`, `SQUEAK`, `FLEX`, `FWSH`, `GLOW`) o en globitos (`HIC`, `SKSH`, `ZIP`):
     - **SFX ambientales fuera de globo**: se **dejan intactos** tal como vienen en la RAW (no redibujar sobre trama).
     - **Textos diegéticos cortos relevantes para el chiste** (ej. el nombre `NORUE MORINO` en el examen mientras se deja `SCORE` y `/10`, o etiquetas como `PERRO GAMER`, `LAS OTRAS`, `HERMANA`): **SÍ se limpian y typean**.
4. **Logo de portada con resplandor crema**: el logo `MORINO-SAN JUST WON'T LEAVE ME BE` lleva un aura clara difusa alrededor. Limpiarlo con `method: polygon` + `limpieza: generativa` cubriendo todo el resplandor (no `ink_and_halo`, que deja el halo y siluetas fantasma). Ej. cap. 12: `[748,1712]–[1356,2062]`.
5. **Fórmula obligatoria para títulos de capítulo**:
   - Todos los capítulos llevan la estructura **`Capítulo N: <Sustantivo> lánguido`** (o **`lánguida`** en femenino: *Cigarra lánguida*, *Baile lánguido*, *Soba lánguido*). Respetar siempre el adjetivo **`lánguido/a`**.
