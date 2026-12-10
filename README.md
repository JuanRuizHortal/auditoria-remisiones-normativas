# Auditoría de remisiones normativas del Estado y de Asturias

Piloto independiente con fecha de corte del **9 de diciembre de 2026**. Examina qué sucede cuando una disposición remite a otra y la referencia contiene una errata, apunta a un precepto modificado o conserva una función histórica o transitoria.

## Edición ampliada de 500 normas

### Consultar las fichas por importancia

[Importancia alta (100)](repertorio/ampliacion_500/cotejo/INDICE_IMPORTANCIA_ALTA.md) · [Importancia media (223)](repertorio/ampliacion_500/cotejo/INDICE_IMPORTANCIA_MEDIA.md) · [Importancia baja (717)](repertorio/ampliacion_500/cotejo/INDICE_IMPORTANCIA_BAJA.md)

Cada bloque agrupa las fichas por norma y conserva el orden de publicación. Los [cuatro casos de importancia indeterminada y el caso en que no procede graduarla](repertorio/ampliacion_500/cotejo/INDICE_IMPORTANCIA_OTRAS.md) se consultan aparte.

El [índice por norma](repertorio/ampliacion_500/cotejo/INDICE_POR_NORMA.md) permite localizar cada ficha y sus antecedentes. La ampliación reúne 4.238 pasajes con dictamen. Entre el piloto y la ampliación hay 1.045 fichas principales y 51 antecedentes. Cuatro fichas mantienen abierta la conclusión jurídica.

El [informe de control de calidad](repertorio/control_calidad/INFORME_CONTROL_CALIDAD.md) detalla las comprobaciones, las excepciones documentales y los criterios de importancia. Para comprobar los archivos de esta edición desde la raíz, ejecuta `python3 repertorio/control_calidad/verificar_control.py`. La prueba usa los registros archivados y funciona sin conexión.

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
