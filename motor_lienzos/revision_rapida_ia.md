# Revisión rápida para la IA

Recibe la vista numerada de cada página (o las láminas `vista_revision_*.jpg`) y sus datos de `indice.json` / `resumen_ia.json`. Devuelve un JSON por página en una sola pasada para decidir qué candidatos tienen texto editable, sin transcribir diálogos ni añadir texto explicativo fuera del JSON.

- `aceptar`: candidatos con texto editable (incluidos signos de diálogo como «!», «!!», «!?», «…» y SFX integrados al globo). Conserva su geometría y máscara cuando cubran íntegramente letras, furigana y signos.
- `omitir`: globos vacíos, dibujos/caras de reacción dentro de globos, nubes de aliento, adornos y SFX exteriores al globo. Pon cada ID existente en `aceptar` o en `omitir` sin duplicados.
- `ajustes`: solo candidatos aceptados que requieran corrección de `globo` (`shape`, `type`, `rol_fuente`, `fondo`, `polygon`) o reemplazo de `textos` (por ejemplo `min_area: 2` para recuperar `…`, o `limpieza: "negro"` en globos negros planos).
- `globos_nuevos` y `textos_nuevos`: faltantes detectados en las cajas de alerta o en la RAW (globos abiertos/negros, rótulos sobre arte con `limpieza: "generativa"`, `titulo_editorial`, `autor`, `credito`, `aviso_revista`, `folio`, o `role: "sfx"` exterior para registro). Crea una entrada independiente por cada bloque exterior que deba reconstruirse por separado en Photoshop.
- Revisa a resolución original 1:1 únicamente los recortes dudosos o cajas con alerta, usando siempre coordenadas enteras de la RAW según `size`.

Respuesta breve de ejemplo:

```json
{
  "aceptar":["globo_02","globo_03"],
  "omitir":["globo_01"],
  "ajustes":{"globo_03":{"globo":{"shape":"nube","type":"alegria","rol_fuente":"emocion"}}}
}
```
