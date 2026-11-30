---
name: aprender-limpieza
description: Incorpora correcciones confirmadas de limpieza de manga en MANGAIA. Usar cuando el usuario corrija el tratamiento del fondo, la detección de tinta o un falso positivo en un PSD limpio, o pida que el motor recuerde un error de un capítulo.
---

# Aprender de correcciones de limpieza

1. Identificar la serie, el lote, el nombre exacto de la RAW, el perfil correspondiente y el ID de cada región corregida. Comparar la RAW con la máscara o el PSD. Usar la explicación del usuario y su corrección visual como evidencia.
2. Registrar etiquetas comprobadas en un JSON UTF-8 bajo `paginas → archivo.png → ID`. Usar `fondo: blanco` para blanco uniforme y `fondo: conservar` para trama, color, sombras o dibujo dentro de un globo. Usar `tinta: oscura` o `tinta: blanca_borde_negro` según los trazos observados. Tanto los aciertos confirmados como los errores corregidos pueden aportar ejemplos.
3. Ejecutar `python .\traduccion_typeo\scripts\aprender_limpieza.py SERIE IMAGENES PERFILES CORRECCIONES.json`. Reusar el mismo lote para corregir una etiqueta anterior del mismo capítulo. El motor aprende con sus rasgos existentes. Revisar que el comando termine y devuelva el modelo de la serie.
4. Generar las máscaras de la página revisada en una carpeta de prueba con `motor_lienzos/crea_los_lienzos.py --solo-mascaras --modelo-estilos RUTA_MODELO`. Verificar la zona corregida y comparar con una página similar cuando esté disponible. Usar el modelo de la misma serie al generar los siguientes lienzos.
5. Para IDs faltantes, SFX mal clasificados y polígonos incorrectos, corregir el perfil de ese capítulo. Para errores de Photoshop, revisar el informe de su cola. Para traducciones o capas de texto incorrectas, corregir el guion o la geometría de typeo. Esos casos se resuelven en su flujo, fuera de las etiquetas del clasificador.
