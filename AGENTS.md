# IAPSMANGA

- El motor de limpieza vive en `motor_lienzos/`. Conserva sus archivos y usa su interfaz de comandos.
- La IA prepara los lienzos, la geometría y la traducción siguiendo únicamente `skills/traducir-manga/SKILL.md` (sin abrir Photoshop ni archivos innecesarios) y deja listo el comando `.\iniciar_mangaia.ps1 <capitulo> preparado` para ejecutar limpieza y typeo en Photoshop.
- Solo iniciar Photoshop (`mangaia.py procesar --en-vivo` o `iniciar_mangaia.ps1 <capitulo> preparado`) cuando el usuario lo pida explícitamente.
- Usa la carpeta de prueba que imprime `procesar`. Los lienzos van en `lienzos/`. El typeo abre todas las páginas al inicio, guarda cada PSD revisado en `psd_capitulo/` y deja abiertas esas pestañas.
- Usa `iniciar_mangaia.ps1` cuando el capítulo esté en `capitulos/<capitulo>/raw/` y se solicite una etapa concreta. Las etapas editoriales reutilizan los JSON existentes y typeo usa los PSD ya limpios.
- Las entradas editoriales pueden venir de cualquier chatbot. Si faltan archivos, el inicializador genera encargos locales en `encargos_chat/`.
- Si el usuario corrige un resultado de limpieza, sigue `skills/aprender-limpieza/SKILL.md`. Los ajustes de typeo se registran al verificar las páginas y se reutilizan entre capítulos con características similares.
- Al generar lienzos de una serie con modelo en `aprendizaje_series/`, carga ese modelo mediante `--modelo-estilos`.
- Los comandos de integración se documentan en `traduccion_typeo/README.md`.
- Trabaja con un solo agente: no lances subagentes, `run_workflow`, `/teamwork` ni swarm. Para ahorrar tokens, sigue la sección "Un solo agente" de `skills/traducir-manga/SKILL.md`.

## Revisión tipográfica entre capítulos

- Lienzos correctos y bordes intactos. Las máscaras de limpieza deben amoldarse suavemente al interior del globo. NUNCA usar parches rectangulares ni máscaras que toquen o muerdan el contorno negro del globo; el trazo negro del dibujo debe quedar 100% continuo e intacto en el PSD.
- Ubicación en RAW y CERO omisiones. La traducción debe ubicarse en el typeo exactamente sobre la posición del texto original en la RAW (usando pos). Si un texto no se limpió o carece de cuadro/globo definido en la geometría, no omitirlo: el sistema coloca la traducción sobre su ubicación en la RAW con trazo blanco exterior editable para asegurar legibilidad.
- Globos translúcidos y globos con picos. En globos con dibujo, cabello o tramas interiores (translúcidos), usar fondo transparente y limpieza generativa para no cubrir el arte con blanco. En globos de grito, flash o con picos/rayos radiales hacia el interior, ceñir el cuadro de texto al centro de las letras dejando margen amplio para que la limpieza no borre los picos.
- Contraste sobre el dibujo. Revisa los textos exteriores sobre la página limpia al 100 %. Para letra oscura sobre ilustración, tramas o fondos cambiantes, usa un contorno blanco exterior editable. Para letra clara que cruza zonas claras, usa un contorno oscuro. Ajusta el grosor a la escala de la página y comprueba la legibilidad con el efecto aplicado. Conserva el texto sin trazo en fondos planos con contraste suficiente.
- Globos dobles y cadenas. Coteja la RAW y asigna un cuadro de texto editable con ID propio a cada lóbulo que contenga una intervención, aunque todos compartan contorno. Vincula cada ID con su bloque del guion y su región interior en el orden de lectura original. Centra cada bloque en su propio lóbulo y deja margen en los estrechamientos, las uniones y las colas. Respeta los lóbulos vacíos y los que solo contienen signos presentes en la RAW.
- Encaje en Photoshop. Usa el espacio interior real de cada globo o escalón del recuadro. Incluye el grosor del contorno en la verificación del PSD. Si alguna letra o su contorno toca un borde, el dibujo o un cuadro vecino, recompón las líneas, ajusta el tamaño o desplaza el cuadro y vuelve a verificar el render.
