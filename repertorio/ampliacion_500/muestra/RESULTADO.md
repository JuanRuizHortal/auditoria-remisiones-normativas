# Cotejo de los 50 pasajes seleccionados sin aviso

**Dos de los 50 pasajes plantean una incidencia material que el primer rastreo dejó pasar.** En el suelo de costas asturiano, el origen y el destino designan órganos distintos para la autorización en la zona de solapamiento. En el suministro eléctrico, el real decreto citado como referencia para el peaje conserva reglas sobre su pago, pero perdió las principales disposiciones para determinarlo. Se detectaron además una sustitución prevista expresamente por ley y una divergencia menor en el título de otra ley. [M003, urbanismo](fichas/M003.md) · [M011, peajes](fichas/M011.md) · [M028, LGSS](fichas/M028.md) · [M050, título](fichas/M050.md)

| Resultado por pasaje | Número | Alcance |
|---|---:|---|
| Correspondencia | 30 | Destino identificado y coherente con la función de la cita. |
| Correspondencia histórica | 7 | La pertinencia se valora para el ejercicio, transición o reforma correspondiente. |
| Correspondencia con matiz | 4 | Diferencias de ámbito, terminología u organización explicadas en cada fila. |
| Discordancia material | 1 | Designación del órgano autorizante, M003. |
| Referencia material parcialmente desactualizada | 1 | Método para determinar el importe del peaje, M011. |
| Sustitución expresa | 1 | La refundición reconduce la referencia a la LGSS, M028. |
| Discordancia con el título oficial | 1 | Una variante gráfica conserva identificable la norma, M050. |
| Incierto | 3 | M009, M027 y M039. |
| Nota editorial concordante | 2 | M023 y M030, notas del consolidado sobre cuantías y vigencia. |
| **Total** | **50** | **48 pasajes normativos y dos notas editoriales**. |

M009 conserva una duda sobre el uso en 2022 de una disposición de 2007 cuyas mejoras se programaron para cuatro años. M027 permite identificar el régimen de auditoría de entidades de pago y de dinero electrónico, pero queda por identificar la eventual dispensa aplicable a cada clase de entidad. M039 remite al Ministerio como fuente de potestades de seguridad ferroviaria, mientras que la ley atribuye directamente funciones de supervisión y sanción a la Agencia. Haría falta concretar qué potestad ministerial residual se asume. [Tabla de juicios y fuentes por pasaje](revision_50.csv)

La muestra conserva los 50 identificadores y su orden originales. Proceden de 37 normas de origen y de un marco de 2.250 pasajes con menciones reconocidas por el primer detector, todos sin aviso en el corte congelado de 200 normas. Las dos incidencias materiales equivalen a 2/50 de los seleccionados y 2/48 si se cuentan exclusivamente los de carácter normativo. Quedan fuera del marco los párrafos sin ninguna mención reconocida. Estos cocientes describen la revisión y no estiman la sensibilidad global del detector. Se cotejó el párrafo completo, incluidas las referencias que el primer reconocimiento omitió. [Sorteo congelado](../base200/muestra_50.csv) · [Juicios manuales](dictamenes.tsv) · [Método](METODO.md)

Las columnas de la tabla conservan el pasaje, el literal, la versión y los destinos del primer detector, y añaden los destinos contrastados, la función del origen, el contenido del destino, el dictamen razonado y su ficha cuando hay incidencia. La fecha de corte es el 9 de diciembre de 2026. La comprobación de integridad reúne la tabla, verifica el hash del sorteo, coteja los literales con los XML y comprueba la existencia de las anclas de los destinos del repositorio. La tabla también enlaza el original publicado del RD 130/2019 y la edición española del RGPD. [Comprobación reproducible](verificar_muestra.py) · [Fuentes auxiliares y hashes descomprimidos](fuentes/SHA256_XML.tsv)

## Caso descubierto al seguir una cita

M046 remitía correctamente al artículo 44 sobre inmovilización. Al leer el destino se encontró otro pasaje, el artículo 44.7, que dirige al lector al 58 sobre multas coercitivas. Las medidas para los productos figuran en el 57. El texto original del BOPA y su publicación en el BOE coinciden. El caso A01 se registra aparte y queda excluido de los recuentos anteriores. [Ficha y publicaciones oficiales](seguimiento/A01_productos_inmovilizados.md)
