# Repertorio de remisiones normativas del Estado y de Asturias

Corte jurídico del repertorio a 9 de diciembre de 2026.

La revisión local de las [100 fichas inicialmente altas](control_calidad/revision_100_altas.csv) conserva el dictamen individual, las fuentes y los antecedentes identificados. El [registro de consultas](control_calidad/consultas_menciones_100_altas.csv) permite repetir la búsqueda.

La segunda revisión individual cubre las [223 fichas originalmente medias](control_calidad/revision_223_medias.csv). Cada dictamen identifica las fuentes oficiales y el resultado de la búsqueda de antecedentes. Las búsquedas pueden consultarse en el [registro de consultas](control_calidad/consultas_menciones_223_medias.csv).

La revisión de las [722 fichas restantes](control_calidad/revision_722_restantes.csv) cierra el cotejo individual de las 1.045 fichas principales. Véase el [registro de consultas de antecedentes](control_calidad/consultas_menciones_722_restantes.csv).

### Consultar las fichas por importancia

[Importancia alta (46)](ampliacion_500/cotejo/INDICE_IMPORTANCIA_ALTA.md) · [Importancia media (208)](ampliacion_500/cotejo/INDICE_IMPORTANCIA_MEDIA.md) · [Importancia baja (276)](ampliacion_500/cotejo/INDICE_IMPORTANCIA_BAJA.md)

Cada bloque agrupa las fichas por norma y conserva el orden de publicación. Los [casos de importancia indeterminada o sin graduación aplicable](ampliacion_500/cotejo/INDICE_IMPORTANCIA_OTRAS.md) se consultan aparte.

El [índice por norma](ampliacion_500/cotejo/INDICE_POR_NORMA.md) reúne las fichas del Estado y de Asturias y enlaza cada antecedente con la ficha principal. Para consultar la cobertura, los enlaces comprobados, las correcciones y las limitaciones, véase el [informe de control de calidad](control_calidad/INFORME_CONTROL_CALIDAD.md).

## Origen del piloto e iniciativas comparables

La inspiración directa del piloto fue el proyecto italiano *Dove Vanno I Nostri Soldi*. Su equipo examina remisiones a disposiciones derogadas y otros errores formales de la legislación italiana, y utiliza Lean para comprobar afirmaciones concretas sobre los textos. [Proyecto italiano dvns-law](https://github.com/dg996/dvns-law)

En México, el proyecto *mexico-law* desarrolla una iniciativa comparable. Rastrea, entre otras anomalías, referencias a artículos suprimidos y prórrogas aprobadas después del vencimiento de un plazo. Sus análisis distinguen los avisos automáticos de los casos examinados individualmente. [Proyecto mexicano mexico-law](https://github.com/lexifina/mexico-law)

Para el Estado y Asturias, cada ficha permite seguir la cita desde el artículo de origen hasta la disposición de destino y consultar la evidencia del dictamen. Cuando una reforma cambia el destino, examinamos si una regla de sustitución o una disposición transitoria resuelve la remisión y explicamos cuándo convendría actualizar el texto.

## Piloto inicial de 200 normas

- `fichas/` conserva las doce remisiones que carecían de destino tras la primera ampliación y las fichas incorporadas en las revisiones posteriores.
- `seguimiento_536.csv` conserva la relación inicial completa y el grado de revisión de cada cita.
- `inventario.csv` identifica las 200 normas y el hash de cada XML.
- `citas.csv` contiene las 2.765 menciones externas numeradas extraídas automáticamente. El criterio de coincidencia identifica candidatos documentales. La selección de preceptos del piloto excluye transitorias, derogatorias, finales y pasajes entre comillas angulares como fuentes de citas. Esos bloques sí se consultan como prueba en las fichas donde proceden.
- `casos.tsv` recoge el dictamen de las doce fichas. Para volver a generar los resultados, ejecutar `python ampliacion/revisar_corpus.py` desde la carpeta superior con las fuentes archivadas.

Una incidencia puede reunir dos hechos, como un número incorrecto y una sustitución posterior prevista por ley. La prioridad depende de si se puede identificar el destino, de las consecuencias y de la fecha del expediente. Las propuestas de rectificación describen el texto publicado. La atribución del origen de una errata al editor o al órgano autor requeriría comparar el original remitido.

El inventario ampliado acredita la cobertura del rastreo. El cotejo jurídico individual acreditado en este repositorio se limita a las fichas. Los resultados del primer piloto se conservan en el directorio superior.

## Segunda revisión

`revision_estructural.csv` reúne 630 pasajes distintos de las 524 referencias y los 116 avisos. El inventario agrupa por norma, bloque, cita y párrafo. La columna de vigencia procede del índice del BOE y sirve para priorizar el cotejo. `estado_segunda_revision.csv` enlaza los casos cotejados con sus fichas. Para regenerarlos, usar `python ampliacion/segunda_revision.py` desde la carpeta superior.

## Comprobación de artículos

`control_articulos.csv` registra el contraste estructural de los 630 pasajes. Comprueba la fecha de la cita, el estado del destino en el índice y, cuando el artículo precede inmediatamente a la ley, si se localiza en el XML a la fecha de corte. El resultado estructural no acredita por sí solo la aplicación jurídica. Se reproduce con `python ampliacion/cotejo_estructural.py` desde la carpeta superior.

## Cierre de la cola del piloto

El inventario conserva 524 remisiones iniciales y 116 avisos en 630 pasajes. El registro `estado_segunda_revision.csv` indica el resultado de cada pasaje y enlaza las fichas. Para las 191 remisiones cuyo control previo era documental, `cotejo_individual.tsv` conserva la justificación individual del cotejo y el registro general la incorpora en una columna dedicada. La última tanda contiene 182 correspondencias jurídicas, una errata, un desajuste por cambio de contenido, tres propuestas de aclaración o actualización, una sustitución expresa y tres referencias históricas o transitorias.

El cotejo determina la función de la remisión y su correspondencia con el destino a la fecha de corte. La aplicación a expedientes concretos solo se analiza en los términos descritos en sus fichas. Los resultados cubren las referencias de las colas del piloto y las reglas de extracción documentadas.

Se comprueban por separado las fechas erróneas, las discordancias en el título, las remisiones desactualizadas por renumeración, las reglas expresas de sustitución y las normas anteriores que conservan vigencia para una materia o un período. Las fichas registran también referencias históricas que cumplen una función en la redacción.

`cotejo_final.tsv` recoge los dictámenes específicos de la última tanda. `cambios_apartados.csv` recoge candidatos detectados mediante comparación textual. El comparador solo reconoce citas de artículo y apartado en el formato que admite su gramática y no sustituye el cotejo de las disposiciones modificadoras.

## Edición para consulta

- [Índice de hallazgos](INDICE_HALLAZGOS.md).
- [Revisión para publicar, fuentes y correcciones](REVISION_PARA_PUBLICAR.md).
- [Registro de los 630 pasajes](estado_segunda_revision.csv).

La distribución autónoma añade las fuentes archivadas, sus sumas de comprobación, el código y el procedimiento de reproducción desde el directorio superior.

## Ampliación local a 500 normas

El [informe de las 500 normas](ampliacion_500/INFORME_500.md) reúne la cobertura por territorio, el índice inverso, el control de 50 pasajes sin aviso y las fichas con fuentes oficiales. El [procedimiento de reproducción](ampliacion_500/README.md) distingue los datos del piloto inicial y la ampliación.
