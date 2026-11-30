---
name: traducir-manga
description: Prepara lienzos, geometría y traducción al español latinoamericano en una sola pasada sin abrir Photoshop, dejando listo el comando para limpiar y typear en MANGAIA.
---

# Preparar lienzos y traducción en MANGAIA (1 sola skill, sin abrir Photoshop)

Objetivo: generar `perfiles/`, `geometria/`, `guion/` y los `lienzos/` listos para que Photoshop ejecute limpieza + typeo con un solo comando. **Un solo agente** (prohibido lanzar subagentes, `run_workflow`, `/teamwork` o swarm).

## Reglas anti-desperdicio (obligatorias)
- **Archivos permitidos únicamente:** `capitulos/<cap>/encargos_chat/propuestas/resumen_rapido.txt`, las imágenes en `capitulos/<cap>/raw/`, opcionalmente `capitulos/<cap>/encargos_chat/glosario.json`, **1 vez** `skills/mangas/<serie>/SKILL.md` (solo si la serie existe), y el `informe.json` final de `lienzos`.
- **Prohibido abrir:** scripts (`.py`, `.ps1`, `.jsx`), `README.md`, `propuestas/*/perfil.json` completos o archivos fuera del capítulo.
- **Sin repeticiones:** cada RAW se abre **1 sola vez** (en lotes de hasta 6 en paralelo); `preparar`, `aplicar` y `lienzos` se ejecutan **1 sola vez** (solo re-ejecutar si `informe.json` reporta errores reales).
- **No abrir Photoshop** durante esta skill (no ejecutar `procesar --en-vivo`, `limpieza`, `typeo`, `preparado` ni `completo`).

## Flujo fijo de 4 pasos

1. **Precalcular propuestas (1 vez):**
   ```powershell
   python traduccion_typeo/scripts/paralelo.py preparar <cap>
   ```
2. **Leer RAW y resumen (1 sola pasada):**
   - Leer `capitulos/<cap>/encargos_chat/propuestas/resumen_rapido.txt` y abrir las RAW en lotes de 6 en paralelo.
   - Si la serie tiene skill en `skills/mangas/<serie>/SKILL.md`, leerla 1 vez. Mantener `encargos_chat/glosario.json` corto para nombres, género y tú/usted.
   - Solo generar recorte 1:1 si una zona puntual es ilegible o ambigua:
     `python traduccion_typeo/scripts/paralelo.py recortes <cap> --paginas <p> --caja x0,y0,x1,y1`
3. **Escribir 1 único `manifiesto.json` y aplicar (1 vez):**
   Guardar el manifiesto en `capitulos/<cap>/encargos_chat/manifiesto.json` y ejecutar:
   ```powershell
   python traduccion_typeo/scripts/paralelo.py aplicar <cap> capitulos/<cap>/encargos_chat/manifiesto.json
   ```
   Publica atómicamente `perfiles/`, `geometria/` y `guion/` y valida la composición tipográfica en el mismo paso (no correr `paralelo.py validar` por separado).
4. **Generar lienzos y verificar `informe.json` (1 vez):**
   ```powershell
   .\iniciar_mangaia.ps1 <cap> lienzos
   ```
   Revisar únicamente el `informe.json` del motor: confirmar que `regiones_sin_trazos` y `globos_omitidos` estén vacíos y revisar contra la RAW solo si hay alertas en `revision_bloques.revisar`. Si todo está OK, terminar entregando el comando listo para Photoshop:
   ```powershell
   .\iniciar_mangaia.ps1 <cap> preparado
   ```
   *(Para varios capítulos en lote: `.\iniciar_lote_mangaia.ps1 <cap1>,<cap2> ejecutar`.)*

## Esquema compacto de `manifiesto.json` (para `paralelo.py aplicar`)

Coordenadas en píxeles `[x0, y0, x1, y1]` (o `polygon: [[x,y],...]`), excepto `pos: [x, y]` que va en escala `0..1000` (centro del texto original en la RAW).

```json
{
  "paginas": {
    "001": {
      "globos": {
        "globo_01": { "orig": "日本語", "es": "Traducción natural.", "pos": [680, 240], "rol": "normal" },
        "globo_02": {
          "shape": "doble",
          "partes": [
            { "id": "globo_02_1", "orig": "右", "es": "Lóbulo 1.", "pos": [720, 410], "rol": "normal" },
            { "id": "globo_02_2", "orig": "左", "es": "Lóbulo 2.", "pos": [610, 480], "rol": "grito", "box": [560, 420, 660, 540], "texto_box": [580, 440, 640, 520] }
          ]
        }
      },
      "globos_nuevos": [
        { "id": "globo_99", "clip": [x0,y0,x1,y1], "seed": [sx,sy], "texto_box": [x0,y0,x1,y1], "orig": "...", "es": "...", "pos": [x,y], "rol": "normal", "fondo": "blanco", "shape": "circular" }
      ],
      "rotulos": [
        { "id": "rotulo_01", "box": [x0,y0,x1,y1], "estilo": "halo_oscuro", "orig": "...", "es": "...", "pos": [x,y], "rol": "fuera_globo" }
      ],
      "solo_limpieza": [
        { "id": "folio_01", "role": "folio", "box": [x0,y0,x1,y1], "estilo": "blanco" }
      ],
      "protegidos": [
        { "id": "sfx_01", "role": "sfx", "box": [x0,y0,x1,y1] }
      ],
      "margenes_blancos": [[0, 0, 1200, 45]],
      "inventario_raw": [
        { "id": "globo_01_texto", "texto_original": "日本語", "pos": [680, 240] },
        { "texto_original": "ドォン", "pos": [300, 500], "estado": "conservar", "motivo": "sfx" },
        { "texto_original": "12", "pos": [950, 980], "estado": "solo_limpieza", "motivo": "folio" }
      ]
    }
  }
}
```

### Reglas editoriales esenciales
- **IDs heredados:** En `globos`, si no hay `partes`, el ID generado por defecto es `<bid>_texto` (usar ese mismo ID en `inventario_raw`). En `partes`, cada lóbulo lleva su propio ID en orden de lectura original (derecha → izquierda, arriba → abajo); si `resumen_rapido.txt` marca `LOBULOS(N)` con el mismo número de partes, puede omitirse `box`/`texto_box` y se auto-recorta cada lóbulo.
- **Lienzos limpios y contornos de globos intactos:** Las máscaras de limpieza deben ajustarse suavemente al interior del globo, dejando el trazo negro perimetral 100% completo e intacto. NUNCA usar cajas cuadradas, rectangulares ni polígonos que toquen, muerdan o corten la línea negra del globo.
- **Ubicación según la RAW y CERO omisiones de texto:** La traducción debe ubicarse en el typeo exactamente encima de la posición original en la RAW (`pos: [x, y]` en escala 0–1000). Si un texto de la RAW no se limpia o no tiene cuadro/globo definido en la geometría, **NUNCA OMITIRLO**: el sistema coloca automáticamente la traducción encima de su posición en la RAW con un contorno blanco editable legible sobre el dibujo.
- **Globos transparentes / translúcidos / con dibujo:** Si detrás del texto se aprecia cabello, dibujo, trama, degradado o cualquier elemento de la ilustración (globo translúcido o transparente), marcar OBLIGATORIAMENTE `"fondo": "transparente"` y `"estilo": "generativa"`. NUNCA usar `blanco` cuando el fondo no sea 100% plano, para que el motor aplique relleno generativo (`conservar_fondo`) en Photoshop y preserve intacta la ilustración.
- **Globos con picos / rayos radiales / flash:** En globos de grito, flash o con picos/rayos radiales hacia el interior, marcar `"shape": "flash"` (o `"flash_uni"` / `"grito"`). El polígono de texto (`texto_box` o `texto_poly`) debe encerrar **únicamente los caracteres en el centro**, dejando margen de seguridad sin tocar jamás los picos interiores para que el motor proteja los rayos y no los borre.
- **Polígonos de texto (`texto_box` / `texto_poly`):** deben encerrar **solo las letras** con margen interior respecto al contorno negro del globo (nunca tocar el borde del globo ni los picos).
- **Estilos válidos (`estilo`):** `blanco` (globo blanco plano), `negro` (globo/caja negra plana con letra clara), `generativa` (tinta oscura sobre arte/trama/degradado/transparencia), `halo_oscuro` (tinta oscura con halo blanco sobre arte — añade contorno blanco editable), `luz_trama` (tinta clara sobre trama/arte — añade letra blanca con contorno), `editorial_halo` (títulos/avisos con halo), `polygon_generativa` (selección por polígono).
- **Roles `solo_limpieza`:** `titulo_editorial`, `autor`, `credito`, `aviso_revista`, `folio` (nunca etiquetar como `decoracion` ni incluir en traducciones).
- **Márgenes (`margenes_blancos`):** rectángulos `[x0,y0,x1,y1]` o polígonos escalonados por tramo hasta 2–3 px antes del marco real de las viñetas; respetar arte a sangre.
- **Traducción:** español latinoamericano natural; conservar SFX/cifras aisladas (`estado: "conservar"`); páginas sin texto traducible llevan `inventario_raw: []`.
