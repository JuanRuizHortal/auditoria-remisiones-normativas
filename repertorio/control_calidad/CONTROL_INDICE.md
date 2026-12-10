# Control del índice de fichas

El índice de partida registraba 1.082 fichas en dos carpetas. El nuevo inventario incorpora cinco fichas de la ampliación, cuatro fichas de la muestra, un seguimiento de la muestra y cuatro antecedentes de contraste. Se han inventariado 1.096 archivos físicos. Tras vincular 51 duplicados o antecedentes con su ficha principal, quedan 1.045 fichas principales y 1.059 apariciones en 249 normas. Las apariciones adicionales corresponden a fichas consultables desde varias normas.

La fecha de publicación de 203 normas estatales procede de los metadatos oficiales del BOE. Para 46 normas asturianas se recuperó la fecha de publicación en BOPA de la versión original registrada en los XML de legislación consolidada. El índice muestra ambas clases de boletín y ordena los empates por identificador oficial. Dentro de cada norma, los artículos y disposiciones siguen el orden de los bloques del texto oficial, con los artículos antes de las disposiciones y los anexos al final.

El inventario concilia las tablas de dictámenes, los registros del piloto, la muestra, el texto de las fichas y la relación de equivalencias. Las fichas numeradas con un dictamen provisional sustituidas por un dictamen final se conservan como antecedentes enlazados. Los 9 hallazgos independientes sin una fila de dictamen constan con su norma y ancla en el propio documento. Los 4.238 pasajes de la cola conservan un dictamen único y todas las fichas enlazadas existen.

## Importancia de las fichas principales

| Importancia | Fichas |
|---|---:|
| Alta | 100 |
| Media | 223 |
| Baja | 717 |
| Indeterminada | 4 |
| No procede | 1 |
| Total | 1.045 |

El inventario conserva por fila el criterio de importancia y el archivo que contiene la justificación. En las citas correctas, referencias históricas y sustituciones expresas la baja importancia puede inferirse por categoría cuando no se acredita un efecto adicional. La disposición que modificó en su día el antiguo artículo 145.2 del TRLGSS figura como «No procede» porque su función se agotó al introducir la reforma. Se revisó individualmente el contenido de las 409 fichas antes pendientes o provisionales. En esa revisión se localizaron 18 equivalencias más entre fichas y se conservaron sus fuentes en la ficha principal o sus antecedentes.

La graduación alta reconoce efecto concreto o plausible sobre requisitos, acceso a prestaciones, decisiones, competencias, sanciones o plazos. La media señala un problema de consulta que requiere coordinar normas y para el que las propias fuentes ofrecen una vía de interpretación suficientemente identificable. La baja corresponde a defectos de forma con identificación inequívoca, incidencias del rastreo sin defecto normativo o antecedentes de interés principalmente documental. Ninguna prioridad alta acredita por sí sola un daño observado.

Permanecen cuatro ambigüedades con importancia indeterminada. Se documenta en cada ficha qué condición o prueba impide concluir.

- P1019. La subsistencia de la habilitación reglamentaria para modificar el mínimo de capital de sociedades de garantía recíproca.
- P186. El alcance del nombramiento de suplentes para las renovaciones ordinarias del consejo de las cajas asturianas.
- P2575. La tabla de equivalencia de grupos y las cuantías de las dietas en unas bases de ayudas pesqueras.
- P2658. La fecha del certificado energético y el régimen de la convocatoria necesarios para valorar una justificación concreta.

## Equivalencias y correcciones

La relación de fusiones explícitas figura en `duplicados_confirmados.csv`. El inventario añade las equivalencias exactas por título, fundamento y origen. Las rutas históricas y sus pruebas se conservan accesibles desde el índice. La similitud textual se usó para encontrar candidatos. La aceptación de una fusión requiere comprobar que las referencias plantean el mismo problema. En un único artículo se preservaron por separado, por ejemplo, las remisiones a las reglas de concentración sectorial y a las condiciones de préstamo.

El contraste HUNOSA se sitúa en la Ley 9/2017. La primera referencia BOE de su explicación identifica una corrección de errores que no cubrió el apartado cuestionado. El origen se fijó por disposición y no por la primera cita que aparece en el texto de la ficha.

En la Ley asturiana 2/1995, la ficha principal conserva la comprobación de que la disposición derogatoria dice «Ley 9/1983» en la publicación inicial del BOPA y «Ley 91/1983» en su reproducción estatal. La corrección propuesta se refiere a esta última y a su consolidación. [BOPA, página 2617](https://www.asturias.es/bopa/disposiciones/repositorio/LEGISLACION14/66/2/8093604C9D4A425184BAB26C4FF5EC2A.pdf#page=8) · [BOE, página 12885](https://www.boe.es/boe/dias/1995/05/04/pdfs/A12878-12885.pdf#page=8)

Verificados el orden de las 249 fechas, los desempates, los enlaces locales del índice y la correspondencia inversa con los archivos del inventario. Se puede regenerar el conjunto desde la carpeta del repertorio con `python ampliacion_500/cotejo/indice_fichas.py`.

## Comprobaciones posteriores del índice

El artículo 114 y el artículo 115 del Reglamento General de Contratos de 2001 quedaron derogados desde el 15 de mayo de 2009. Sus fichas enlazan con la redacción histórica y la derogación expresa. En P1661 se separaron los dos destinos del artículo 3.1 del Real Decreto 1494/2007. El artículo 26 del Real Decreto 899/2009 pasó a regular el servicio de atención accesible y la referencia a la Ley 51/2003 cuenta con la regla expresa del refundido de 2013. [Derogación de los artículos 114 y 115](https://www.boe.es/buscar/doc.php?id=BOE-A-2009-8053) · [Servicio de atención accesible](https://www.boe.es/buscar/act.php?id=BOE-A-2009-8961#a26)

Se recotejaron las 82 fichas altas restantes tras cruzar el índice con el registro jurídico individual previo. La tabla `cotejo_juridico_indice.csv` conserva la remisión literal, el destino material o la aclaración necesaria, el régimen temporal, la constatación del pasaje de origen y el resultado. Entre las correcciones figuran el artículo de las ayudas de rehabilitación energética, 12.4.a, y el enlace de daños a terceros en la Ley de Contratos, artículo 196. [Ayudas de rehabilitación](https://www.boe.es/buscar/act.php?id=BOE-A-2020-9273#a1-4) · [Daños a terceros](https://www.boe.es/buscar/act.php?id=BOE-A-2017-12902#a1-108)

## Conciliación con el recotejo jurídico

La tabla `conciliacion_importancia.csv` conserva la resolución de las 36 discrepancias detectadas entre la prioridad utilizada para seleccionar y organizar el recotejo jurídico y la importancia incorporada al índice. Cambiaron 12 grados tras revisar el contenido y el efecto de cada pasaje. Se mantienen los cuatro dictámenes de importancia indeterminada, con la condición documental que falta en cada uno.

Se completó el cotejo del destino de las 41 fichas V2 que quedaban de este bloque. `cotejo_juridico_v2.csv` vincula en cada fila el precepto de origen, la fuente histórica, el destino funcional y su límite temporal. El artículo 18 del texto urbanístico asturiano exige especial atención para obras estatales urgentes o de excepcional interés público. La disposición adicional décima.1 del texto estatal atribuye la decisión al Consejo de Ministros y prevé un informe autonómico. El texto asturiano atribuye al Consejo de Gobierno la decisión en los conflictos que regula. [Texto asturiano](https://www.boe.es/buscar/act.php?id=BOE-A-2004-10070#a18) · [Texto estatal](https://www.boe.es/buscar/act.php?id=BOE-A-2015-11723#dadecima)

En el cierre, P1821 se mantiene como antecedente de P1819. P1851 se individualiza respecto de P1850 porque la mesa especial de diálogo competitivo cuenta con una regla propia. El registro conserva las dos justificaciones.
