# Conexiones de lectura para el repertorio

Pruebas del 10 de diciembre de 2026.

| Recurso | Prueba efectuada | Uso |
|---|---|---|
| API REST del BOE | Petición GET con cabecera Accept application/xml. El bloque a10 de BOE-A-2015-10565 devolvió el artículo 10 y tres redacciones, publicadas en 2015, 2019 y 2022, con identificador de la norma modificadora. | Recuperación de artículos, historial y metadatos. El texto consolidado tiene carácter informativo. Para atribuir una errata al boletín hay que contrastar su publicación. [Documentación oficial](https://www.boe.es/datosabiertos/faq/consolidada.php) · [Bloque probado](https://www.boe.es/datosabiertos/api/legislacion-consolidada/id/BOE-A-2015-10565/texto/bloque/a10) |
| Datos abiertos BOPA | La descarga JSON oficial de 2024 devolvió 11.237 registros con fecha, número, código de disposición y URL. | Localización de la publicación asturiana. La prueba cubre la distribución anual de 2024. Las ediciones históricas del repertorio se cotejaron directamente en los PDF de sus fechas. [Catálogo](https://datos.gob.es/es/catalogo/a03002951-bopa2) · [Distribución probada](https://descargas.asturias.es/asturias/opendata/LegislacionyJusticia/BOPA2019-28/dataset-sum-bopa-2024.json) |
| CELLAR, Oficina de Publicaciones de la UE | El endpoint SPARQL devolvió para el CELEX 32016R0679 el identificador de obra 3e485e15-11bd-11e6-ba9a-01aa75ed71a1, mediante la relación owl:sameAs. | Identificación del acto aunque EUR-Lex devuelva una página intermedia. El identificador de obra acredita identidad y necesita una edición y una lengua para citar el contenido de un artículo. [Documentación de CELLAR](https://op.europa.eu/en/web/cellar/cellar-data/metadata/knowledge-graph) · [Servicio de consulta](https://publications.europa.eu/webapi/rdf/sparql) |

La consulta SPARQL que devolvió la obra fue:

```sparql
SELECT DISTINCT ?work WHERE {
  ?work <http://www.w3.org/2002/07/owl#sameAs>
        <http://publications.europa.eu/resource/celex/32016R0679> .
} LIMIT 1
```

## Servidores MCP identificados

Se localizaron dos adaptadores comunitarios para el BOE y uno para EUR-Lex. Se consultó la documentación de los repositorios. En esta sesión las conexiones efectivamente probadas son las tres vías oficiales de la tabla. Los adaptadores siguen pendientes de evaluación si en el futuro se necesita exponer los mismos recursos como herramientas MCP.

- [ComputingVictor/MCP-BOE](https://github.com/ComputingVictor/MCP-BOE)
- [QuantumBBoy/boe-mcp](https://github.com/QuantumBBoy/boe-mcp)
- [Honeyfield-Org/eurlex-mcp-server](https://github.com/Honeyfield-Org/eurlex-mcp-server)

Una segunda consulta por lotes devolvió la correspondencia oficial de los once códigos CELEX examinados. Se conservan en identidades_CELLAR.csv.
