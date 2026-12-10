# Auditoría ampliada de remisiones del Estado y de Asturias

La pregunta de esta edición es si, al seguir una cita, el lector llega a la regla que buscaba. El error puede estar en el número de la ley, en la numeración de un artículo que cambió de lugar o en una regla que dejó de atribuir un derecho. El rastreo automático localiza pasajes que merecen lectura. La conclusión práctica de cada caso examinado está en su ficha.

**Resultados y fichas.** [Leer el informe de las 500 normas](INFORME_500.md).

## Cómo se hizo el rastreo

El corte común es el 9 de diciembre de 2026. El inventario conserva las 200 fuentes iniciales, incluidas normas históricas de contraste, y documenta las nuevas con territorio, criterio de selección, identificador oficial y huella del XML. La selección por materias y territorios es intencional. Su distribución no estima qué porcentaje de toda la legislación contiene errores.

La primera pasada recorre los bloques preceptivos de las 200 normas, incluidas disposiciones finales, transitorias, derogatorias y texto entre comillas angulares. Conserva las menciones externas numeradas y algunos formatos internos explícitos de artículo. Las referencias nominales, listas, apartados y remisiones implícitas pueden escapar al reconocimiento. El identificador de pasaje contiene norma, bloque y posición del párrafo en la extracción, no el número de apartado legal. Un párrafo puede tener varias menciones y una mención a dos artículos genera dos filas.

El índice inverso permite empezar por la ley y el artículo de destino y ver qué pasajes los citan. Se compara la redacción del destino al comienzo de la presencia continua del párrafo de origen con la última al corte. La comparación usa encabezado y cuerpo del artículo completo. Una modificación meramente formal puede dispararla; una reescritura del párrafo de origen puede acortar la historia observable. Las fechas intermedias y el régimen transitorio se examinan por separado. Una referencia general comprobada sólo a nivel de identidad documental puede ocultar una derogación parcial.

Se preserva el primer rastreo y se sortean 50 párrafos entre todos los que sólo tienen señales de identidad documental o de artículo estable. Se ordenan por el hash SHA-256 del identificador precedido de la semilla pública «revision-200-20261209-v1». Las 50 primeras posiciones determinan la muestra. Así se puede verificar la selección y se mantienen las omisiones y notas editoriales que aparecieron en ella. Se revisó el texto completo de los pasajes para buscar también las referencias que el algoritmo había pasado por alto. El control sólo representa párrafos con alguna referencia detectada.

La pasada de 500 aplica mejoras posteriores al sorteo. Reconoce también «de este mismo Texto» y las leyes numeradas que incluyen la mención al Principado de Asturias. Filtra las variantes numeradas de notas editoriales y el bloque de información relacionada. Incluye la parte dispositiva y encabezados con párrafos sustantivos, frecuentes en instrucciones y anexos. Si el XML sólo indica la fecha de publicación de un bloque, la registra como fuente publicada y deja pendiente la vigencia. Se incorporaron 262 destinos auxiliares utilizados en esta pasada. El fichero de inventario de auxiliares contiene sus enlaces y sus huellas. En una reforma entrecomillada se intenta identificar la ley receptora únicamente si la introducción la identifica por una referencia explícita resoluble. Las autorreferencias de atribución dudosa se registran como pendientes. El BOE consolidado facilita las comparaciones de versiones. Para clasificar un hallazgo se coteja la publicación oficial y, cuando hay divergencias, la página impresa y el BOPA.

## Archivos de trabajo

- `corpus/inventario.csv` identifica cada fuente y su procedencia. Las rutas se expresan desde `AuditoriaDerechoLean`.
- `base200/` conserva controles y sorteo iniciales. `muestra/` contiene la revisión de los pasajes seleccionados.
- `total500/remisiones.csv` conserva la frase y el destino detectado. `indice_inverso.csv` permite buscar por destino. `cola_de_cotejo.csv` agrupa los avisos por párrafo, con prioridad para cambios que mencionan derechos, plazos, adjudicaciones o sanciones. La prioridad es orientativa.
- `fichas/`, `contraste/` y las fichas de la muestra documentan las conclusiones comprobadas. La tabla de candidatos incluye cuestiones de identidad y de cobertura sin resolver. El cotejo jurídico sólo alcanza los casos y la muestra documentados.

## Reproducción local

Desde esta carpeta, con Python 3 y la estructura del piloto original disponible. Los 300 XML de emisores nuevos y los 262 de destino se distribuyen en `corpus/xml_ampliacion.tar`, ya comprimidos individualmente. En una copia nueva del proyecto, ejecutar antes `tar -xf corpus/xml_ampliacion.tar -C ../..` para restaurarlos en `AuditoriaDerechoLean/ampliacion_500_fuentes/`. En el proyecto de trabajo ya están en esa carpeta. Conservar también los dos índices BOE y las fuentes de las 200 normas archivadas en el piloto de partida.

```sh
python corpus/preparar_corpus.py --verificar
python rastrear.py piloto
python rastrear.py 500
python verificar_entrega.py
python consultar_reforma.py BOE-A-2000-323 671 20250403
```

La última orden muestra el texto anterior y el posterior de la subasta desierta, enlaza la reforma y enumera los párrafos del corpus con una cita reconocida al artículo 671. El índice contiene las citas presentes al corte. Para expedientes anteriores hay que leer las disposiciones transitorias y la versión aplicable al expediente.

[Documentación de la API de legislación consolidada del BOE](https://www.boe.es/datosabiertos/api/api.php)
