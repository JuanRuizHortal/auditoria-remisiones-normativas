# Auditoría de remisiones normativas del Estado y de Asturias

Piloto independiente con fecha de corte del **9 de diciembre de 2026**. Examina qué sucede cuando una disposición remite a otra y la referencia contiene una errata, apunta a un precepto modificado o conserva una función histórica o transitoria.

## Edición ampliada de 500 normas

### Consultar las fichas por importancia

La edición revisada el 11 de diciembre de 2026 clasifica individualmente las **1.045 fichas principales**. Las 500 normas examinadas dieron lugar a 4.238 pasajes con dictamen. Puedes empezar por el [índice por norma](repertorio/ampliacion_500/cotejo/INDICE_POR_NORMA.md), ordenado por fecha, o por uno de estos grupos.

| Importancia | Fichas | Qué significa |
|---|---:|---|
| [Alta](repertorio/ampliacion_500/cotejo/INDICE_IMPORTANCIA_ALTA.md) | 46 | Seguir la cita literalmente puede cambiar una decisión, un plazo o un requisito. |
| [Media](repertorio/ampliacion_500/cotejo/INDICE_IMPORTANCIA_MEDIA.md) | 208 | Hace falta cotejar varias disposiciones para reconstruir la regla aplicable. |
| [Baja](repertorio/ampliacion_500/cotejo/INDICE_IMPORTANCIA_BAJA.md) | 276 | El sentido se puede reconstruir con seguridad razonable, por ejemplo ante una fecha equivocada o una sustitución prevista. |
| [Indeterminada](repertorio/ampliacion_500/cotejo/INDICE_IMPORTANCIA_OTRAS.md) | 8 | Falta evidencia para graduar el alcance de la cuestión. |
| [Sin graduación aplicable](repertorio/ampliacion_500/cotejo/INDICE_IMPORTANCIA_OTRAS.md) | 507 | Incluye referencias correctas, antecedentes históricos y avisos del rastreo que quedaron aclarados. |

De las 100 fichas inicialmente altas, 44 conservaron esa graduación. Otras dos proceden del grupo inicialmente medio. El [balance de la revisión](repertorio/control_calidad/BALANCE_REVISION_1045.md) explica los cambios y permite rastrear cada decisión. Las clasificaciones expresan consecuencias jurídicas posibles. Atribuir un perjuicio a un expediente concreto exige pruebas de ese expediente.

### Descargar la edición revisada en Word

- [Parte I · Referencias de importancia alta](https://raw.githubusercontent.com/JuanRuizHortal/auditoria-remisiones-normativas/main/divulgacion/edicion_final_substack/Substack_Parte_1_alta.docx)
- [Parte II · Referencias de importancia media](https://raw.githubusercontent.com/JuanRuizHortal/auditoria-remisiones-normativas/main/divulgacion/edicion_final_substack/Substack_Parte_2_media.docx)
- [Parte III · Referencias de importancia baja](https://raw.githubusercontent.com/JuanRuizHortal/auditoria-remisiones-normativas/main/divulgacion/edicion_final_substack/Substack_Parte_3_baja.docx)
- [Parte IV · Casos abiertos, referencias históricas y cotejos sin incidencia](https://raw.githubusercontent.com/JuanRuizHortal/auditoria-remisiones-normativas/main/divulgacion/edicion_final_substack/Substack_Parte_4_otras.docx)

El [informe de control](repertorio/control_calidad/INFORME_CONTROL_CALIDAD.md) documenta la cobertura y las limitaciones. Para comprobar los archivos desde la raíz, ejecuta `python3 repertorio/control_calidad/verificar_control.py`.

## Piloto inicial de 200 normas

- **200 normas principales**, 130 estatales y 70 asturianas, seleccionadas por materias.
- **2.765 menciones externas numeradas** detectadas por el extractor. El seguimiento reúne **630 pasajes distintos** de las dos colas de revisión.
- El informe resume **18 pasajes afectados en 16 filas**. Las fichas documentan también remisiones correctas, sustituciones expresas y excepciones temporales.

## Origen del piloto e iniciativas comparables

La inspiración directa del piloto fue el proyecto italiano *Dove Vanno I Nostri Soldi*. Su equipo examina remisiones a disposiciones derogadas y otros errores formales de la legislación italiana, y utiliza Lean para comprobar afirmaciones concretas sobre los textos. [Proyecto italiano dvns-law](https://github.com/dg996/dvns-law)

En México, el proyecto *mexico-law* desarrolla una iniciativa comparable. Rastrea, entre otras anomalías, referencias a artículos suprimidos y prórrogas aprobadas después del vencimiento de un plazo. Sus análisis distinguen los avisos automáticos de los casos examinados individualmente. [Proyecto mexicano mexico-law](https://github.com/lexifina/mexico-law)

Para el Estado y Asturias, cada ficha permite seguir la cita desde el artículo de origen hasta la disposición de destino y consultar la evidencia del dictamen. Cuando una reforma cambia el destino, examinamos si una regla de sustitución o una disposición transitoria resuelve la remisión y explicamos cuándo convendría actualizar el texto.

## Consultar y reproducir

- [Índice de hallazgos](repertorio/INDICE_HALLAZGOS.md)
- [Registro de pasajes revisados](repertorio/estado_segunda_revision.csv)
- [Revisión de los dos casos prioritarios](repertorio/REVISION_PARA_PUBLICAR.md)
- [Paquete histórico del piloto de 200 normas con informe Word, fuentes y código](Repertorio_remisiones_Estado_Asturias.tar.gz)

Descomprime el paquete y ejecuta `bash reproducir_edicion.sh`. El paquete contiene los XML archivados y sus huellas SHA-256. Para ejecutar además las pruebas formales del primer piloto, usa `bash reproducir_edicion.sh --lean` con Lean 4.19.0.

## Alcance y límites

La selección es temática. Los recuentos describen el corpus y el método de extracción. El extractor detecta referencias numeradas en bloques seleccionados y excluye como origen determinados bloques y texto entrecomillado. Las disposiciones finales, transitorias y derogatorias se consultaron como evidencia cuando procedía.

Lean se aplicó al piloto inicial y a cuatro pruebas específicas de la ampliación. Comprueba que las clasificaciones codificadas se deducen de los hechos y reglas introducidos. El rastreo ampliado se hizo con Python y el cotejo con las publicaciones oficiales. La aplicación a un expediente puede depender de sus fechas, hechos y legislación especial. Los textos consolidados del BOE facilitan la consulta y las fichas enlazan con las fuentes oficiales de contraste.

Para comunicar una incidencia, indica el artículo, la versión y el enlace oficial. El historial del repositorio conserva los cambios.

## Licencias

El código propio se ofrece bajo [MIT](LICENSE). Las fichas y la documentación propias se ofrecen bajo [CC BY 4.0](LICENCIAS.md), con atribución a Juan Ruiz Hortal y al proyecto. Los textos y datos procedentes del BOE y del BOPA conservan las condiciones de sus fuentes. [Aviso legal del BOE](https://www.boe.es/informacion/aviso_legal/index.php?lang=es)
