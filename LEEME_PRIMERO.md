# Repertorio de remisiones normativas del Estado y de Asturias

Edición local de consulta. Fecha de corte del corpus: 9 de diciembre de 2026.

- [Índice de hallazgos](repertorio/INDICE_HALLAZGOS.md)
- [Registro de 630 pasajes](repertorio/estado_segunda_revision.csv)
- [Segunda lectura y procedimiento de correcciones](repertorio/REVISION_PARA_PUBLICAR.md)
- Informe final en Word: `Informe_final_auditoria_200_normas_Estado_Asturias.docx`

El corpus contiene 200 normas principales y los textos auxiliares usados para resolver citas. Las fichas se pueden consultar directamente. Los XML y los índices del BOE están archivados junto al código. La consulta en Internet solo se necesita para abrir las publicaciones citadas o actualizar datos.

## Reproducción

Ejecutar `bash reproducir_edicion.sh` desde el directorio de esta edición. Se requiere Python 3 con biblioteca estándar, Bash y GNU sha256sum. Con Lean 4.19.0 instalado, ejecutar `bash reproducir_edicion.sh --lean` para reproducir también la comprobación formal del primer piloto. Si el binario está en otro directorio, indicar su ruta mediante `LEAN_BIN`.

La suma de los archivos se verifica antes de ejecutar. La regeneración actualiza los CSV y Markdown de salida y luego los compara con las huellas de la edición. El procedimiento trabaja sobre las copias archivadas y no descarga datos ni publica nada. Este archivo y el documento de revisión reflejan el estado de preparación posterior al informe final en Word.

## Procedencia

Los XML y los índices provienen del servicio de legislación consolidada de la Agencia Estatal Boletín Oficial del Estado. Las fechas y demás metadatos de origen se conservan en dichos archivos. La publicación oficial de cada disposición está enlazada en las fichas. Para la reutilización de datos se aplican las condiciones de la fuente.

[Datos abiertos del BOE](https://www.boe.es/datosabiertos/) · [Condiciones de reutilización](https://www.boe.es/informacion/aviso_legal/index.php?lang=es)
