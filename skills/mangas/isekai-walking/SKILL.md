---
name: typeo-isekai-walking
description: >-
  Estándar personalizado de typeo, tipografía, composición y traducción para el manga
  ISEKAI WALKING (Let's Take a Walk in Another World / Isekai Walking, alias isekai-que-caminas).
  Usar siempre al preparar perfiles, geometría, guiones, limpieza o typeo de capítulos de Isekai Walking.
---

# Skill de Typeo y Estilo Editorial: ISEKAI WALKING (*Let's Take a Walk in Another World*)

Estándar de tipografía, colocación en globos, contraste y adaptación al español latinoamericano calibrado para las RAW digitales de K Manga (`960 × 1378 px`, escala de grises) y coherente con los capítulos limpios `71–74` en `C:\Users\USER\Desktop\SCAN\ISEKAI QUE CAMINAS`.

- **Glosario vivo de la serie**: [glosario.md](./glosario.md)
- **Perfil tipográfico JSON verificado**: [perfil_tipografico.json](./perfil_tipografico.json)

---

## 1. Ficha Técnica y Lienzos

- **Título principal**: *ISEKAI WALKING* (*Let's Take a Walk in Another World*)
- **Carpeta de referencia en `SCAN`**: `C:\Users\USER\Desktop\SCAN\ISEKAI QUE CAMINAS` (Caps. `71–74`)
- **Resoluciones estándar de trabajo**:
  - Página simple web K Manga: **`960 × 1378 px`** a **`72 DPI`** (escala de grises `L`).
  - Página doble (*spread*): **`1920 × 1378 px`** a **`72 DPI`**.
- **Respaldo de símbolos (`♡` y `☆`)**:
  - `NeetsHandRegular` (`NeetsHand-Modificado.otf`) declarado como `fuente_simbolos`.

---

## 2. Mapa de Fuentes por Rol Tipográfico (Base `960 × 1378 px`)

Todas las fuentes principales cuentan con soporte completo de glifos en español (`áéíóúñÁÉÍÓÚÑ¿¡üÜ`).

| Rol MANGAIA (`rol_fuente`) | Uso editorial en la serie | Fuente activa (`PostScript`) | Tamaño base (`px`) | Interlineado | Caja | Color, trazo y alineación |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| **`normal`** | Diálogo cotidiano en globos ovalados estándar | `Jaws Comic Pro JY.ttf` (`LaffayetteComicPro`) | `16–26 px` | `1.12` | *Sentence case* | Negro `#000000` *(sin trazo; blanco `3 px` si pisa trama)*, centro |
| **`pensamiento`** | Monólogo interno en globo suave/ovalado o flotante sobre fondo limpio | `CC Astro City Int Italic.ttf` (`CCAstroCityIntItalic`) | `16–26 px` | `1.14` | *Sentence case* | Negro `#000000` *(trazo blanco `3 px` sobre trama)*, centro |
| **`fuera_globo`** | Comentarios o diálogos flotando sobre dibujo o trama | `CC Astro City Int Bold Italic.ttf` (`CCAstroCityInt-BoldItalic`) | `16–28 px` | `1.14` | *Sentence case* | Negro `#000000` + **trazo blanco `4 px`** sobre dibujo, centro |
| **`grito`** | Exclamaciones fuertes, combate y globos dentados/espinosos | `Hot Potato.ttf` (`HotPotatoRegular`) | `22–46 px` | `1.02` | MAYÚSCULAS | Negro `#000000` *(trazo blanco `4 px` sobre trama)*, centro |
| **`emocion`** | Declaraciones enfáticas, habilidades gritadas o momentos de impacto | `CC-KISSANDTELL-BOLD-ITALIC.TTF` (`CCKissAndTell-BoldItalic`) | `20–42 px` | `1.05` | *Sentence case* | Negro `#000000` *(trazo blanco `4 px` sobre trama)*, centro |
| **`miedo`** | Pánico, voz temblorosa, shock o globos ondulados | `KomikaBoo.ttf` (`KomikaBoo`) | `16–32 px` | `1.08` | *Sentence case* | Negro `#000000` *(trazo blanco `3 px` sobre trama)*, centro |
| **`narrador`** | Recuadros de narración, contexto y transiciones | `CC Astro City Int Italic.ttf` (`CCAstroCityIntItalic`) | `16–26 px` | `1.14` | *Sentence case* | Negro `#000000` *(trazo blanco `3 px` sobre trama)*, centro |
| **`murmullo`** | Susurros suaves, réplicas bajas o apartes tímidos | `Augie.ttf` (`Augie`) | `14–22 px` | `1.15` | Alta y baja real | Negro `#000000` *(trazo blanco `3 px` sobre trama)*, centro |
| **`cartel`** | Letreros destacados o rótulos encuadrados | `Bebas Neue.otf` (`BebasNeue`) | `18–34 px` | `1.06` | MAYÚSCULAS | Negro `#000000` *(trazo blanco `3 px` sobre trama)*, centro |
| **`impreso`** | Fichas de estado, documentos, sellos o etiquetas impresas | `Bebas Neue.otf` (`BebasNeue`) | `18–32 px` | `1.08` | MAYÚSCULAS | Negro `#000000`, sin trazo, centro |
| **`pantalla`** | Ventanas de estado/habilidades o interfaces | `Bebas Neue.otf` (`BebasNeue`) | `16–28 px` | `1.10` | MAYÚSCULAS | Negro `#000000`, sin trazo, **izquierda** |
| **`titulo`** | Título de apertura de capítulo (`Paso NN: <Subtítulo>`) | `Proxima Nova Soft W03 Bold.ttf` (`ProximaNovaSoftW03-Bold`) | `20–32 px` | `1.10` | Alta y baja real | Negro `#000000`, sin trazo en margen blanco; **trazo blanco `4 px`** sobre dibujo |

---

## 3. Reglas de Composición, Limpieza y Traducción

1. **Títulos de capítulo (`NNth Step: ...`)**:
   - Traducir siempre con el formato **`Paso NN: <Título en español>`** (ej. `91st Step: A Filling Meal` → `Paso 91: Una comida abundante`).
   - Cuando el título va en el **margen blanco superior derecho** (formato habitual de K Manga), usar `estilo: "blanco"`, `rol: "titulo"`, `alineacion: "derecha"`, sin trazo (`trazo_px: 0`) y sin incluir esa banda en `margenes_blancos`.
   - Cuando el título va **sobre la ilustración** (ej. esquina inferior izquierda en Cap. 91 pág. 1), usar `estilo: "halo_oscuro"`, `rol: "titulo"`, `alineacion: "izquierda"`, `trazo_px: 4` y `trazo_rgb: [255, 255, 255]`.
2. **Política estricta de SFX (formato K Manga)**:
   - Conservar intactos todos los **SFX dibujados en japonés** y sus **glosas SFX en inglés pequeñas** adyacentes (`TACKLE`, `DASH`, `PAT`, `GROGGY`, `WAAAHH`, `WHISPER`, etc.), protegiéndolos en `protegidos` con `role: "sfx"` y registrándolos en `inventario_raw` con `estado: "conservar"`.
   - Los sonidos o reacciones vocales **dentro de globos de diálogo** sí se limpian y traducen normalmente.
3. **Globos dobles y cadenas de 2–3 lóbulos**:
   - Esta serie usa frecuentemente globos conectados en cadena de 2 o 3 lóbulos. Separar SIEMPRE cada lóbulo que contenga una intervención propia mediante `partes` en orden de lectura original (derecha → izquierda / arriba → abajo), dejando margen en los estrechamientos y respetando lóbulos vacíos.
4. **Contraste en fondos negros o tramas**:
   - Texto sobre **fondo negro sólido** (ej. `"SYMPATHY!"` sobre negro): usar `estilo: "negro"` con `relleno_rgb: [255, 255, 255]` y `trazo_px: 0`.
   - Texto oscuro `#000000` **sobre ilustración o trama**: aplicar contorno blanco `#FFFFFF` de `3–4 px`.
5. **Español latinoamericano natural y continuidad**:
   - Signos `¿?` y `¡!` siempre balanceados.
   - Continuación entre globos enlazados con `...`: iniciar el segundo globo con `...` seguido de minúscula (salvo nombre propio).

---

## 4. Activación Automática en MANGAIA

Cualquier capítulo cuyo identificador o `--serie` corresponda a `isekai-walking`, `isekai-que-caminas`, `isekaiwalking` o `lets-take-a-walk-in-another-world` carga automáticamente este `perfil_tipografico.json`, esta `SKILL.md` y [glosario.md](./glosario.md).
