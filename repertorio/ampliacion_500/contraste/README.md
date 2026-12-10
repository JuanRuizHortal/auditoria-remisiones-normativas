# Contraste jurídico y verificación formal

Corte común del 9 de diciembre de 2026. El cotejo cubre tres controles del repertorio anterior y un hallazgo en una disposición final que aquel repertorio excluía.

| Ficha | Resultado | Hecho decisivo |
|---|---|---|
| [HUNOSA](HUNOSA.md) | Error material con divergencia entre consolidados | En el apartado 4 el BOE publicó «9/2007» en 2020 y 2022. El consolidado de la norma portadora de 2020 muestra «9/2017». La corrección oficial de 2020 rectificó el apartado 1. |
| [Subvenciones](SUBVENCIONES.md) | Reubicación tras reforma | La cita al artículo 24 permanece. El procedimiento reglamentario pasó al artículo 26 el 2 de octubre de 2016. |
| [Subasta](SUBASTA.md) | Cambio de facultad | El artículo 671 de la LEC se conserva, con redacción distinta desde el 3 de abril de 2025 y régimen transitorio por incoación del procedimiento. |
| [Sindicatura de Cuentas](SINDICATURA.md) | Sustitución expresa | En el régimen supletorio no fiscalizador se mantiene el nombre de la Ley 30/1992. Su sucesora depende de la materia y del régimen transitorio. |

## Evidencia y método

El cotejo jurídico de las fichas usa las publicaciones originales del BOE y, para la Sindicatura, el BOPA. En HUNOSA se cotejaron las dos publicaciones modificativas y sus correcciones oficiales. La verificación formal parte de los XML consolidados archivados. [hechos.json](ejecucion/hechos.json) identifica la huella SHA-256, el bloque, el acto y la fecha para cada hecho. Cuando un patrón no se encuentra, la extracción señala de forma explícita esa ausencia o falla si exigía una coincidencia. El programador seleccionó los bloques y los patrones de estos cuatro casos. El significado jurídico y la procedencia de las conclusiones de las fichas descansan en el cotejo de las fuentes.

[Contraste.lean](Contraste.lean) aplica las reglas correspondientes a los hechos generados. Los casos de la Ley del Gobierno y la LEC comparan redacciones. El de la Sindicatura verifica la coincidencia entre la norma citada y la derogada, la sustitución expresa y las reservas de normativa específica. La partición por año de la DA 55 resalta la discordancia documental. En la subasta, el caso formal con fecha de incoación igual al día de entrada en vigor exige comprobar el momento efectivo. Esa reserva del comprobador utiliza fechas a resolución de día.

## Reproducción

Ejecutar desde este directorio. Se necesita Python 3 y Lean 4.19.0. Si Lean no está en la ruta de ejecutables, indicar su ruta absoluta con `LEAN_BIN`.

```sh
bash verificar.sh /tmp/auditoria-500-contraste-nuevo
PYTHONDONTWRITEBYTECODE=1 python3 prueba_mutaciones.py
```

La primera orden exige un destino nuevo, deriva [Hechos.lean](ejecucion/Hechos.lean) y comprueba los teoremas. La segunda altera en destinos temporales las copias de los cuatro XML de origen y exige el rechazo correspondiente tras regenerar los hechos. Los XML originales permanecen en sus rutas de procedencia. Los cuatro XML complementarios se archivan en `fuentes/` y figuran con URL y SHA-256 en el registro.

Quedan registrados [la ejecución de Lean](ejecucion/verificacion.log), [las cuatro mutaciones](ejecucion/mutaciones.log) y [el cotejo de huellas y reproducción](ejecucion/reproduccion.log).
