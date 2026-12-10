# Continuación del cotejo jurídico

Reanudado por orden de Juan el 10 de diciembre de 2026. La cola de partida contiene 4.238 pasajes, de los que 141 tienen prioridad 1. Los dictámenes y fichas del cotejo se conservan en `cotejo/`. La edición anterior se documenta en `INFORME_500.md`.

- Ejecutar `python cotejo/avance.py` desde `ampliacion_500/` para contar los pasajes cerrados y pendientes por prioridad. La herramienta verifica las fichas enlazadas y las duplicidades. `cotejo/mesa_de_cotejo.csv` conserva la relación de los pasajes con sus referencias.
- Las cuatro prioridades están cerradas. Los 668 pasajes del último lote completan los 4.238 de la cola. El balance se conserva en `cotejo/BALANCE_668.md` y el índice conjunto en `cotejo/INDICE_POR_NORMA.md`.
- Cotejar el origen, el destino, su redacción temporal y, cuando proceda, la regla de sustitución. Una alerta técnica de Lean se usa como señal. Los dictámenes jurídicos se fundan en los textos oficiales. Una derogación histórica puede ser el resultado buscado por la cláusula, mientras que una derogación posterior puede dejar obsoleta una cita operativa.
- Abrir una ficha por hallazgo, explicar la consecuencia y señalar la medida de corrección o la sustitución expresa ya prevista. Registrar aparte los hallazgos descubiertos fuera de la cola.
- Informar cada cinco minutos durante el trabajo activo y comunicar los errores confirmados con enlace al boletín. Conservar todo en el repositorio local durante este encargo.

La ficha `cotejo/fichas/EX-001-registro-habilitacion-datos.md` documenta un caso omitido por el filtro inicial. El índice marcó como estable un artículo de una ley derogada. Al revisar la cobertura, comprobar también la vigencia de la norma completa cuando la señal se haya calculado solo con las versiones del artículo. Mantener el denominador original y registrar aparte los hallazgos adicionales.
