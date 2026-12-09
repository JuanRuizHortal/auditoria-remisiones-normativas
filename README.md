# Auditoría de remisiones normativas del Estado y de Asturias

Piloto independiente con fecha de corte del **9 de diciembre de 2026**. Examina qué sucede cuando una disposición remite a otra y la referencia contiene una errata, apunta a un precepto modificado o conserva una función histórica o transitoria.

## Qué se revisó

- **200 normas principales**, 130 estatales y 70 asturianas, seleccionadas por materias.
- **2.765 menciones externas numeradas** detectadas por el extractor. El seguimiento reúne **630 pasajes distintos** de las dos colas de revisión.
- El informe resume **18 pasajes afectados en 16 filas**. Las fichas documentan también remisiones correctas, sustituciones expresas y excepciones temporales.

## Consultar y reproducir

- [Índice de hallazgos](repertorio/INDICE_HALLAZGOS.md)
- [Registro de pasajes revisados](repertorio/estado_segunda_revision.csv)
- [Revisión de los dos casos prioritarios](repertorio/REVISION_PARA_PUBLICAR.md)
- [Paquete reproducible con informe Word, fuentes y código](Repertorio_remisiones_Estado_Asturias.tar.gz)

Descomprime el paquete y ejecuta `bash reproducir_edicion.sh`. El paquete contiene los XML archivados y sus huellas SHA-256. Para ejecutar además las pruebas formales del primer piloto, usa `bash reproducir_edicion.sh --lean` con Lean 4.19.0.

## Alcance y límites

La selección es temática. Los recuentos describen el corpus y el método de extracción. El extractor detecta referencias numeradas en bloques seleccionados y excluye como origen determinados bloques y texto entrecomillado. Las disposiciones finales, transitorias y derogatorias se consultaron como evidencia cuando procedía.

Lean se aplicó al primer piloto. Comprueba que las clasificaciones codificadas se deducen de los hechos y reglas introducidos. El rastreo ampliado se hizo con Python y el cotejo con las publicaciones oficiales. La aplicación a un expediente puede depender de sus fechas, hechos y legislación especial. Los textos consolidados del BOE facilitan la consulta y las fichas enlazan con las fuentes oficiales de contraste.

Para comunicar una incidencia, indica el artículo, la versión y el enlace oficial. El historial del repositorio conserva los cambios.

## Licencias

El código propio se ofrece bajo [MIT](LICENSE). Las fichas y la documentación propias se ofrecen bajo [CC BY 4.0](LICENCIAS.md), con atribución a Juan Ruiz Hortal y al proyecto. Los textos y datos procedentes del BOE y del BOPA conservan las condiciones de sus fuentes. [Aviso legal del BOE](https://www.boe.es/informacion/aviso_legal/index.php?lang=es)
