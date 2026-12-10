# Comprobación de enlaces

El programa `enlaces.py` inventaría enlaces del repertorio en documentos Markdown, CSV, TSV, JSON y Lean y examina las rutas de los enlaces Markdown internos. Los resultados se conservan en tres archivos.

- `urls_externas.csv` registra cada URL textual distinta, fecha y respuesta HTTP, redirección, documento y encabezado del fragmento observado, coincidencia con el XML archivado y hashes disponibles.
- `apariciones_enlaces.csv` registra el archivo, la línea, el rótulo y la función documental cuando se puede inferir directamente. «Requiere cotejo de función» significa que la URL exige una lectura jurídica de su uso.
- `enlaces_locales.csv` comprueba la existencia de las rutas a las que apuntan los índices y demás documentos.

Se consultó una vez por intento cada URL sin fragmento y después se contrastaron todos sus fragmentos con los identificadores o nombres de ancla que devolvió el HTML. Se conserva el encabezado adyacente cuando el boletín lo facilita. Para los PDF con `#page=` se comprueba que la página pedida existe dentro del archivo. Es una comprobación de destino técnico. La relación jurídica entre la afirmación y el texto de la página requiere cotejo en la ficha. Para los enlaces de API del BOE se reintentó con la cabecera `Accept: application/xml`. Se distingue el XML byte a byte idéntico al archivo archivado del XML que acredita la identidad del documento mediante sus identificadores.

`correcciones_anclas.tsv` documenta los cambios por URL y apariciones. Se verificó el encabezado efectivo antes de corregir las anclas de artículos. Para redactados ya ausentes en la vista vigente se empleó un enlace fechado comprobado o el original del boletín con identificación del precepto. Se aplicaron los cambios a los Markdown y a los listados de dictámenes. Los conjuntos generados por el rastreo conservan los enlaces originales como evidencia del estado de partida. `fuentes_duplicadas.tsv` documenta las repeticiones exactas consecutivas depuradas en las listas de fuentes de las fichas.

La respuesta HTTP y el fragmento existente acreditan el acceso técnico. La suficiencia jurídica de la prueba, la redacción históricamente aplicable y el significado de una remisión se documentan aparte. Se registran las respuestas 202 de protección de acceso de EUR-Lex y los errores de red. El reintento por otra URL oficial o en un formato alternativo se documenta cuando se obtiene el texto.

## Reproducción del registro

Desde la carpeta `repertorio`, con Python, lxml, curl y pdfinfo disponibles:

```sh
python control_calidad/descargar_enlaces.py --cache /tmp/qc-fetch
python control_calidad/enlaces.py --cache /tmp/qc-fetch
```

La caché usa un par de archivos `.json` y `.body` por URL sin fragmento, con su SHA-256 como nombre. El registro guarda el hash del cuerpo recibido y la fecha UTC de consulta. La respuesta puede variar en futuras consultas.

Los bloques de código de Markdown se excluyen del recuento de enlaces documentales. En la consulta SPARQL se usan URI RDF para identificar una relación y un acto. Las pruebas del servicio figuran en `RECURSOS_OFICIALES.md`.
