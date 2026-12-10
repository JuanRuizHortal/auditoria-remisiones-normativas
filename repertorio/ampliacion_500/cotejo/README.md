# Cotejo de los 4.238 pasajes

La mesa de cotejo conserva el orden original y reúne texto, referencias, destinos candidatos y reformas. Cada pasaje puede tener varias filas en la mesa. Los archivos TSV contienen los dictámenes por pasaje. Una fila con contraste pendiente conserva abierta la cuestión identificada en su fundamento. Las fichas enlazan con los boletines y documentan las consecuencias.

El cotejo usa el corte del 9 de diciembre de 2026. Para una remisión dinámica se revisa el contenido que sigue cumpliendo la función del origen. Una cita histórica se valora en su período, y una cita a un texto derogado se coteja con las disposiciones de sustitución y el régimen transitorio antes de atribuirle un defecto.

## Comprobación y continuación

`python cotejo/avance.py --pendientes 20` valida la relación entre cola, dictámenes y fichas. Muestra los primeros veinte pendientes en el orden de la cola. Las filas con un dictamen abierto no cuentan como cerradas.

Los CSV auxiliares registran coincidencias documentales. Una coincidencia de texto en un apartado es una comprobación estructural. Para resolver un pasaje hace falta verificar también que la cita cumple la función que le asigna el texto de origen. Cuando una disposición modifica o deroga otra, el cotejo puede usar la atribución de esa versión en el XML oficial de destino.

La errata de identificación del reglamento europeo para agentes de dinero electrónico se documenta en `fichas/EST-dinero-electronico-reglamento-2017-2055.md`. El caso apareció al revisar el contexto de la disposición y queda fuera del total inicial de 4.238 pasajes.

## Índice conjunto por norma

`cotejo/INDICE_POR_NORMA.md` permite consultar las fichas del piloto y la ampliación por la norma donde figura el pasaje. Se regenera con `python cotejo/indice_fichas.py`. Cuando coinciden el texto cotejado y el hallazgo del piloto, el dictamen enlaza a su ficha original y no se abre otra. Las fichas con el mismo título y fundamento dentro de una norma se muestran en una entrada con sus pasajes.
