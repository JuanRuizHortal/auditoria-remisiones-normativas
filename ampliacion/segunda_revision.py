"""Cruce de las dos colas con la redacción y el catálogo del BOE."""
import csv
import json
from collections import Counter
import sys

from preparar import ROOT, aliases, clean, date_in_citation, index_data, local_path, resolve

sys.path.insert(0, str(ROOT.parent))
from auditar import NORM, outside_quotes, parse

repo = ROOT.parent / "repertorio"
index = index_data()
catalog = aliases(index)
initial = json.loads((ROOT / "resolucion_inicial.json").read_text())
selected = json.loads((ROOT / "seleccion.json").read_text())["fuentes"]
queue = {}
for row in initial:
    if row["destino"]:
        key = (row["origen"], row["bloque"], clean(row["cita"]), row["texto"])
        queue.setdefault(key, {"ids": [], "destino": row["destino"], "avisos": 0})
        queue[key]["ids"].append(row["id_inicial"])
warnings = 0
with (repo / "citas.csv").open() as source:
    warning_keys = Counter((r["origen"],r["bloque"],clean(r["cita"])) for r in csv.DictReader(source)
                           if not r["destino_candidato"])
for ident in selected["Estado"] + selected["Asturias"]:
    _, blocks = parse(local_path(ident))
    for block, _, _, paragraphs in blocks:
        for paragraph, visible in outside_quotes(paragraphs):
            for match in NORM.finditer(visible):
                key = ident, block, clean(match[0])
                if key not in warning_keys or resolve(match[0], visible, match.end(), catalog)[0]:
                    continue
                full_key = (*key, paragraph)
                entry = queue.setdefault(full_key, {"ids": [], "destino": "", "avisos": 0})
                entry["avisos"] += 1
                warnings += 1
assert warnings == sum(warning_keys.values()) == 116
assert sum(len(row["ids"]) for row in queue.values()) == 524

with (repo / "revision_estructural.csv").open("w") as file:
    writer = csv.writer(file)
    writer.writerow(["origen","bloque","cita","texto","ids_piloto","avisos","destino_previo",
                     "fecha_citada","fecha_destino","vigencia_agotada_indice","candidatos","control"])
    for (origin, block, citation, paragraph), row in queue.items():
        match = next((m for m in NORM.finditer(paragraph) if clean(m[0]) == citation), None)
        date = date_in_citation(paragraph, match.end(), citation) if match else None
        target = index.get(row["destino"], {})
        target_date = target.get("fecha_disposicion","")
        candidates = catalog.get(citation, [])
        status = "fecha discordante" if date and target_date and date != target_date else (
            "vigencia agotada en índice" if target.get("vigencia_agotada") == "S" else (
                "identidad preliminar" if target else "identidad pendiente"))
        writer.writerow([origin,block,citation,paragraph," ".join(row["ids"]),row["avisos"],row["destino"],
                         date,target_date,target.get("vigencia_agotada",""),
                         " | ".join(x["identificador"]+" "+x["titulo"] for x in candidates),status])
print(len(queue))

def official(ident, block=""):
    return f"https://www.boe.es/buscar/act.php?id={ident}" + (f"#{block}" if block else "")


rules = {
    "BOE-A-2007-7788": (
        "Sustitución expresa", "BOE-A-2015-11719", "daunica",
        "El texto refundido del Estatuto Básico del Empleado Público redirige las referencias a las normas integradas. "
        "Para las menciones al subgrupo A1, el artículo 76 del texto refundido conserva la clasificación.",
    ),
    "BOE-A-1994-14960": (
        "Sustitución expresa", "BOE-A-2015-11724", "daunica",
        "El texto refundido de la Ley General de la Seguridad Social redirige a los preceptos correspondientes. "
        "Para expedientes históricos debe cotejarse la fecha y el régimen transitorio de la prestación.",
    ),
}

rules.update({
    "BOE-A-2002-12995": ("Sustitución expresa", "BOE-A-2016-12601", "da",
        "La disposición adicional única redirige expresamente las referencias a los preceptos correspondientes del texto refundido sobre prevención y control integrados de la contaminación."),
    "BOE-A-2001-24515": ("Remisión desactualizada con regulación sucesora", "BOE-A-2023-7500", "",
        "La Ley Orgánica del Sistema Universitario derogó la Ley Orgánica 6/2001. La correspondencia exige revisar la materia de cada inciso, su régimen transitorio y, en los pasajes asturianos, la normativa autonómica aplicable."),
    "BOE-A-2009-11930": ("Regulación sucesora con régimen transitorio", "BOE-A-2017-13065", "dd",
        "El Real Decreto 931/2017 regula la memoria de impacto y deroga el de 2009. Su disposición transitoria excluye los proyectos ya iniciados cuando entró en vigor. Para determinar qué memoria se elaboró, importa la fecha de inicio del proyecto."),
    "BOE-A-2003-23399": ("Remisión desactualizada con regulación sucesora", "BOE-A-2020-14046", "",
        "La Ley 6/2020 derogó la Ley 59/2003. Para determinar qué firma puede exigirse, debe consultarse el Reglamento (UE) 910/2014 y la regulación estatal que lo complementa. Actualizar la terminología requiere comprobar el requisito técnico aplicable."),
})

rules.update({
    "BOE-A-1982-9983": ("Sustitución expresa", "BOE-A-2013-12632", "daunica",
        "La disposición adicional única redirige la Ley 13/1982 al texto refundido sobre derechos de las personas con discapacidad. La reserva de empleo de empresas se regula en el artículo 42."),
    "BOE-A-2000-1546": ("Referencia histórica con régimen de conservación", "BOE-A-2022-17105", "",
        "La Ley de Dependencia reconoce valor a evaluaciones y situaciones anteriores. El Real Decreto 888/2022 derogó el baremo anterior y su transitoria primera preserva el reconocimiento previo de grado en sus propios términos. Debe conservarse la referencia allí donde identifica una valoración histórica."),
    "BOE-A-2015-11435": ("Remisión desactualizada con regulación sucesora", "BOE-A-2023-7053", "",
        "La Ley 6/2023 derogó el texto refundido de 2015. Para aplicar esta remisión hay que localizar el precepto sucesor de la materia concreta y, en su caso, atender a sus reglamentos y al derecho europeo."),
})

rules.update({
    "BOE-A-1997-7878": ("Remisión desactualizada con regulación sucesora", "BOE-A-2015-10566", "",
        "La Ley 40/2015 derogó la LOFAGE. Para controles de organismos públicos o la naturaleza del Consejo de Transparencia se ha de atender al régimen actual y a sus normas específicas de organización."),
    "BOE-A-1995-7730": ("Remisión desactualizada con regulación sucesora", "BOE-A-2015-11430", "",
        "El Estatuto de los Trabajadores de 2015 derogó el texto refundido de 1995. Los artículos 1, 2 y 6 mantienen la referencia material correspondiente en los pasajes que citan esos números. Las disposiciones finales y adicionales requieren comparación específica."),
    "BOE-A-1995-8758": ("Referencia histórica correcta", "BOE-A-2011-15936", "",
        "La cita indica qué texto de procedimiento laboral modificó la Ley del Estatuto del Trabajo Autónomo en 2007. La Ley 36/2011 sustituyó ese texto. Se conserva la referencia histórica del acto modificador."),
    "BOE-A-1988-18764": ("Remisión desactualizada con regulación sucesora", "BOE-A-2023-7053", "",
        "La antigua Ley del Mercado de Valores pasó al texto refundido de 2015, a su vez derogado en 2023. Para el concepto de grupo, el texto de 2023 se remite al artículo 42 del Código de Comercio."),
    "BOE-A-2002-12018": ("Remisión desactualizada con regulación sucesora", "BOE-A-2022-5139", "",
        "La Ley Orgánica 3/2022 derogó la LO 5/2002 y regula el sistema de formación profesional. Para titulaciones y contratos formativos procede revisar el régimen de transición y el precepto laboral aplicable."),
    "BOE-A-1993-3344": ("Remisión desactualizada con derogación confirmada", "BOE-A-2020-6472", "",
        "La disposición derogatoria única.1.g del Real Decreto 542/2020 derogó la regulación citada de productos de construcción. Requiere cotejar el régimen europeo y los requisitos técnicos aplicables al producto y a la fecha."),
})

rules.update({
    "BOE-A-2003-13813": ("Sustitución expresa", "BOE-A-2020-4859", "da-2",
        "La disposición adicional segunda reconduce las citas a la Ley Concursal de 2003 a los preceptos correspondientes del texto refundido de 2020. Para procedimientos en transición debe verificarse la norma temporal aplicable."),
    "BOE-A-1999-23750": ("Remisión desactualizada con regulación sucesora", "BOE-A-2018-16673", "",
        "La Ley Orgánica 3/2018 derogó la LO 15/1999 con las excepciones expresamente indicadas. Hoy debe comprobarse la regla de la LO 3/2018 y del RGPD para el tratamiento de que se trate. Las condiciones del encargo de tratamiento se buscan en particular en el artículo 28 del RGPD."),
})

rules.update({
    "BOE-A-2014-4950": ("Remisión desactualizada con regulación sucesora", "BOE-A-2022-10757", "",
        "La Ley General de Telecomunicaciones de 2022 derogó la de 2014 con las salvedades de su derogatoria. Para calcular la actividad de un medio propio se debe determinar qué obligaciones concretas se le impusieron, bajo qué versión y si resultan computables."),
})

errors = {
    ("BOE-A-2009-8053", "a14", "ley 30/2207"): (
        "BOE-A-2007-18874", "a49",
        "El año 2207 es incorrecto. El título del decreto, la fecha y el artículo 49.1.e identifican la Ley 30/2007. "
        "Conviene rectificar el año. La actualización de la remisión en materia de prohibiciones de contratar es una cuestión adicional.",
    ),
    ("BOE-A-2015-10566", "a119", "ley 27/2013"): (
        "BOE-A-2013-13756", "",
        "La fecha oficial es 27 de diciembre de 2013. El número y el título identifican la ley citada. "
        "Conviene corregir el día 21 en la referencia sobre el régimen supletorio de los consorcios locales.",
    ),
}

errors["BOE-A-2003-21615", "a22", "ley 1/2000"] = (
    "BOE-A-2000-323", "a517",
    "El precepto portuario cita la Ley de Enjuiciamiento Civil como de 2 de enero. Su fecha oficial es 7 de enero de 2000. La publicación inicial de la Ley 48/2003 recoge la errata en el artículo 32.3. La ley portuaria fue derogada por el Real Decreto Legislativo 2/2011. Conservar como hallazgo histórico.",
)
for block in ("a4-6", "a4-7", "a4-8"):
    errors["BOE-A-2025-4911", block, "ley 14/2011"] = (
        "BOE-A-2011-9617", "",
        "La Ley asturiana cita la Ley estatal de Ciencia como de 11 de junio. La fecha oficial es 1 de junio de 2011. El número, la materia y otras menciones en la misma ley asturiana permiten identificarla. Conviene rectificar la fecha.",
    )

verified = {
    "R0230": ("BOE-A-1985-12534", "acincuentaysiete", "El artículo 57 regula la consulta y los plazos del patrimonio documental. Su número aparece escrito con palabras en el BOE."),
    "R0690": ("BOE-A-1986-10499", "adiez", "El apartado 13 regula la elección de médico y otros profesionales sanitarios. El BOE rotula el precepto como artículo diez."),
    "R0705": ("BOE-A-1986-10499", "acientocinco", "El artículo 105 regula los conciertos entre universidades e instituciones sanitarias y la vinculación de plazas. El BOE expresa el número con palabras."),
}

verified.update({
    "R0403": ("BOE-A-1985-16660", "", "El artículo 7.1 define la condición de sindicato más representativo en el ámbito de comunidad autónoma."),
    "R0412": ("BOE-A-1985-16663", "art7", "El artículo 7 contiene las peculiaridades de contratación formativa en centros especiales de empleo."),
    "R0680": ("BOE-A-1982-11584", "", "El artículo 7 establece el deber de colaboración con el Tribunal de Cuentas en el suministro de datos y documentos."),
})

historical_targets = {
    "ley 45/1960": ("BOE-A-1960-10902", "Identifica la base legal de pensiones asistenciales ya reconocidas."),
    "real decreto 2620/1981": ("BOE-A-1981-25794", "Identifica el reglamento de las ayudas del Fondo Nacional de Asistencia Social cuyo reconocimiento anterior da origen a la prestación."),
    "real decreto-ley 9/1993": ("BOE-A-1993-13989", "Identifica las ayudas ya reconocidas por actuaciones sanitarias relacionadas con el VIH. El artículo 2 regula sus cuantías."),
    "ley 74/1980": ("BOE-A-1980-27973", "Identifica la ley presupuestaria de 1981 citada en relación con ayudas preexistentes y su cómputo a efectos de mínimos."),
    "real decreto-ley 6/2006": ("BOE-A-2006-11284", "Identifica el régimen original de las pensiones excepcionales derivadas de atentados terroristas que el precepto distingue de otras pensiones."),
    "real decreto 1103/2014": ("BOE-A-2014-13672", "Identifica el reglamento anual precedente cuya regulación se invoca para Clases Pasivas."),
}

previous = {}
with (repo / "casos.tsv").open() as source:
    previous_cases = {r[0] for r in csv.reader(source, delimiter="\t")}
for row in initial:
    if row["id_inicial"] in previous_cases:
        previous[row["origen"], row["bloque"], clean(row["cita"]), row["texto"]] = row["id_inicial"]

with (repo / "destinos_avisos.tsv").open() as source:
    warning_targets = {citation: "BOE-A-" + ident for citation, ident in csv.reader(source, delimiter="\t")}

historical_origins = {
    "BOE-A-1992-26318": "BOE-A-2015-10565",
    "BOE-A-2003-21615": "BOE-A-2011-16467",
    "BOE-A-2007-18874": "BOE-A-2011-17887",
    "BOE-A-2011-17887": "BOE-A-2017-12902",
}
warning_rules = {
    "ley 6/1998": ("BOE-A-2015-11723", "La Ley 8/2007 derogó la Ley 6/1998. La regulación estatal actual se consulta en el texto refundido de Suelo de 2015. Para transmisiones y obra nueva, véanse los artículos 27 y 28. Valoración, ocupación e indemnización requieren cotejar sus reglas propias y el régimen transitorio."),
    "ley 11/2007": ("BOE-A-2022-7191", "La antigua ley de administración electrónica fue derogada. Para la seguridad de la sede electrónica, el Esquema Nacional de Seguridad se regula en el Real Decreto 311/2022."),
    "real decreto 504/2007": ("BOE-A-2011-3174", "El baremo original fue derogado y sustituido por el aprobado en 2011. Debe atenderse a la regulación transitoria y diferenciar una valoración previa del baremo para una nueva valoración."),
    "ley 4/1989": ("BOE-A-2007-21490", "La Ley 42/2007 derogó la Ley 4/1989. Para subvenciones ligadas a parques nacionales importa también la legislación especial y la competencia de la administración que concede la ayuda."),
}

groups = {
    ("BOE-A-2019-7841", "BOE-A-2002-22188"): "La Ley de Salud asturiana remite a la ley básica de autonomía del paciente en información, confidencialidad, consentimiento y acceso a la historia clínica. Véanse sus artículos 4 a 10, 14 y 18.",
    ("BOE-A-2019-7841", "BOE-A-2011-15623"): "La Ley de Salud asturiana recurre a la Ley General de Salud Pública para derechos, coordinación, medidas especiales e infracciones. El artículo 54 regula las medidas especiales y los artículos 56 y siguientes las infracciones y sanciones.",
    ("BOE-A-2017-12902", "BOE-A-2004-21830"): "Las cláusulas sobre pago, demora e indemnización de costes de cobro se complementan con la Ley 3/2004, en particular sus artículos 4 y 6 a 8. Para plazos concretos debe atenderse primero a la regla especial de contratación.",
    ("BOE-A-2015-10566", "BOE-A-2015-3444"): "Las remisiones de la Ley de Régimen Jurídico se dirigen a la ley especial de altos cargos. Sus artículos 1 y 2 delimitan ámbito, nombramiento e idoneidad.",
    ("BOE-A-2015-10566", "BOE-A-2003-21614"): "La Ley General Presupuestaria contiene el marco económico, contable y de control al que se remiten estos preceptos. La ley de creación y el régimen especial de cada entidad pueden determinar el alcance.",
    ("BOE-A-2015-10566", "BOE-A-2003-20254"): "El destino es la Ley del Patrimonio de las Administraciones Públicas, que contiene las reglas patrimoniales y las del sector empresarial estatal a las que se remite la ley organizativa.",
}

groups.update({
    ("BOE-A-2020-1651", "BOE-A-2015-7897"): "La Ley 20/2015 contiene la regulación de entidades aseguradoras y reaseguradoras a la que remite la distribución de seguros. Las definiciones se sitúan en los artículos 6, 9 y 11. El resto de los pasajes se refiere a ramos, registros, competencias, inspección, secreto y sanciones, o identifica la ley modificada.",
    ("BOE-A-2020-1651", "BOE-A-2015-13057"): "El reglamento de ordenación de seguros complementa las reglas sobre inscripción de actos de mediadores, información previa de los seguros e inspección. Véanse la adicional octava y los artículos 122 a 126 y 170.",
    ("BOE-A-2013-12887", "BOE-A-2012-5730"): "La Ley de Transparencia tipifica incumplimientos de obligaciones presupuestarias desarrolladas en la Ley Orgánica 2/2012. Los plazos y supuestos de las obligaciones deben leerse en la redacción del destino aplicable a los hechos.",
    ("BOE-A-2015-10566", "BOE-A-2012-5730"): "La Ley de Régimen Jurídico remite al marco orgánico de sostenibilidad, eficiencia y responsabilidad financiera. La regla orgánica complementa la aplicable a organismos, autoridades, sistemas y consorcios.",
    ("BOE-A-2023-4513", "BOE-A-2018-16673"): "La ley del informante usa la ley orgánica de protección de datos junto al RGPD para las bases del tratamiento, confidencialidad, información y supresión. La regla especial del canal se lee conjuntamente con esas disposiciones.",
    ("BOE-A-2019-7841", "BOE-A-2003-23101"): "El Estatuto Marco contiene la regulación básica del personal estatutario a la que remite la Ley de Salud de Asturias. Las menciones comprenden categorías, selección, movilidad, promoción, retribuciones, jornada y descansos. La antigua referencia al período de prueba consta en una ficha separada.",
})

groups.update({
    ("BOE-A-2015-11430", "BOE-A-2011-15936"): "La Ley de la jurisdicción social aporta los cauces para la ejecución laboral, la conciliación de la vida personal y laboral y la impugnación de convenios y decisiones sobre información laboral. El procedimiento varía con la pretensión.",
    ("BOE-A-2017-12902", "BOE-A-1985-5392"): "El régimen básico local fija las categorías de municipios, las especialidades organizativas de los entes locales y los requisitos de gestión de servicios que complementan la contratación local.",
    ("BOE-A-2003-20977", "BOE-A-2004-21830"): "La Ley General de Subvenciones usa los plazos de pago de la Ley de Morosidad para requisitos de acceso y gastos subvencionables. La acreditación se rige por las especialidades de la ley de subvenciones.",
    ("BOE-A-2013-12887", "BOE-A-2003-21614"): "Los preceptos de buen gobierno remiten a la Ley General Presupuestaria para obligaciones de gasto, justificación, rendición y responsabilidad, y para el régimen presupuestario del Consejo de Transparencia.",
    ("BOE-A-2015-10566", "BOE-A-1985-5392"): "La legislación local complementa la potestad sancionadora local, delegación de competencias, consorcios y prestación de servicios. El artículo 119 contiene además una cita distinta con fecha equivocada, documentada por separado.",
    ("BOE-A-2015-11430", "BOE-A-1995-24292"): "Los pasajes laborales enlazan con la ley de prevención para protección de menores, formación, vigilancia de la salud, embarazo y lactancia e información sobre riesgos.",
    ("BOE-A-2017-12902", "BOE-A-2003-21614"): "La contratación estatal remite a la ley presupuestaria para crédito, fiscalización, compromisos de gasto y financiación. Debe atenderse al tipo de entidad y a la fase del expediente.",
    ("BOE-A-2007-13409", "BOE-A-2002-5852"): "Las reglas especiales de asociaciones profesionales de autónomos complementan el régimen general de asociación, registro y consejos sectoriales.",
    ("BOE-A-2015-10566", "BOE-A-1998-16718"): "La Ley de Régimen Jurídico remite al cauce contencioso-administrativo para la exigibilidad o impugnación de acuerdos de órganos de cooperación.",
    ("BOE-A-2015-11719", "BOE-A-1985-16660"): "Las remisiones corresponden a representatividad sindical, negociación colectiva y promoción de elecciones del personal funcionario.",
    ("BOE-A-2015-11719", "BOE-A-2011-15039"): "La Ley de Víctimas del Terrorismo delimita los colectivos para los que el Estatuto prevé medidas de protección y movilidad. Las condiciones de empleo se toman del Estatuto.",
    ("BOE-A-2017-12902", "BOE-A-2015-3443"): "El régimen de desindexación complementa el cálculo del período de recuperación y los supuestos de revisión de precios de los contratos.",
    ("BOE-A-2017-12902", "BOE-A-1998-16718"): "La ley procesal regula el recurso contra actos y resoluciones de contratación, su emplazamiento y las facultades de la sentencia.",
})

groups.update({
    ("BOE-A-2017-12902", "BOE-A-2013-12632"): "El texto refundido de discapacidad complementa las reglas sobre cuota de empleo, accesibilidad y contratación reservada. Las obligaciones concretas deben leerse con el precepto contractual que las incorpora.",
    ("BOE-A-2019-7841", "BOE-A-1986-10499"): "La Ley General de Sanidad contiene el marco básico para conciertos sanitarios e infracciones sanitarias. La enumeración asturiana se aplica sin perjuicio de esa legislación básica.",
    ("BOE-A-2020-1651", "BOE-A-2015-8147"): "La legislación de auditoría se cita como referencia para las cuentas consolidadas o disponibles empleadas al calcular volumen de negocio a efectos de sanción.",
    ("BOE-A-2023-4513", "BOE-A-2021-8806"): "La ley del informante remite al régimen de protección de datos en materia penal cuando el tratamiento entra en su ámbito material. Los canales se rigen además por la norma especial y el RGPD según corresponda.",
    ("BOE-A-2003-20977", "BOE-A-1985-5392"): "El régimen local identifica cuotas y entidades locales, el marco de las entidades colaboradoras y las especialidades forales en subvenciones.",
    ("BOE-A-2017-12902", "BOE-A-2015-3444"): "La ley de altos cargos es pertinente para incompatibilidades y para las limitaciones y obligaciones asociadas a determinados puestos y contrataciones.",
    ("BOE-A-2018-16673", "BOE-A-1985-12666"): "La Ley Orgánica del Poder Judicial aporta el marco específico del tratamiento de datos judicial y fiscal, incluida la supervisión y la cooperación entre autoridades.",
    ("BOE-A-2020-1651", "BOE-A-2011-13239"): "La legislación especial de defensa y seguridad delimita las prestaciones excluidas del régimen de sectores especiales y las reglas de concurrencia en contratos mixtos.",
    ("BOE-A-2020-1651", "BOE-A-2007-12946"): "Las menciones a la Ley de Defensa de la Competencia complementan las reglas de contratación y supervisión con los límites de la legislación de competencia.",
    ("BOE-A-2020-1651", "BOE-A-2004-21830"): "La Ley de Morosidad aporta los plazos, consecuencias del impago y obligaciones de pago a subcontratistas afectados por la regulación sectorial.",
    ("BOE-A-2020-1651", "BOE-A-2002-24252"): "El texto refundido de planes y fondos de pensiones identifica regímenes profesionales, disposiciones que se modifican y obligaciones de evaluación de riesgos.",
    ("BOE-A-2023-10348", "BOE-A-1985-16660"): "Las referencias del empleo público asturiano se refieren a cargos sindicales y a la representatividad y legitimación en las mesas de negociación.",
    ("BOE-A-2023-4513", "BOE-A-2003-21614"): "La legislación presupuestaria complementa las reglas del presupuesto y control económico-financiero de la Autoridad de Protección del Informante.",
    ("BOE-A-2003-20977", "BOE-A-1985-11672"): "La legislación electoral se cita para las subvenciones de ese régimen especial y para los supuestos de incompatibilidad relacionados con cargos electivos.",
    ("BOE-A-2003-20977", "BOE-A-2002-5852"): "La legislación de asociación delimita prohibiciones de subvencionar asociaciones incursas en los supuestos del artículo 4.",
    ("BOE-A-2003-20977", "BOE-A-1988-8678"): "La Ley de Funcionamiento del Tribunal de Cuentas aporta el marco de rendición de cuentas y responsabilidad contable de beneficiarios de subvenciones.",
    ("BOE-A-2003-20977", "BOE-A-1986-85"): "La Ley de Incentivos Regionales sigue siendo el marco especial de las ayudas. Conviene distinguir las citas a la propia ley de las referencias separadas al reglamento anterior.",
    ("BOE-A-2006-21990", "BOE-A-2018-16673"): "La ley orgánica de protección de datos y el RGPD complementan los deberes de confidencialidad y de uso y transmisión de información en el sistema de dependencia.",
    ("BOE-A-2007-13409", "BOE-A-2013-12632"): "El texto refundido de discapacidad define el ámbito de las garantías de no discriminación y los colectivos comprendidos.",
    ("BOE-A-2007-13409", "BOE-A-1995-24292"): "La Ley de Prevención de Riesgos Laborales aporta las obligaciones de coordinación y protección aplicables cuando concurren trabajadores autónomos y empresas.",
})

with (repo / "cotejo_avisos.tsv").open() as source:
    warning_reviews = {(f"BOE-A-{origin}", citation): (state, note)
                       for origin, citation, state, note in csv.reader(source, delimiter="\t")}


with (repo / "cotejo_final.tsv").open() as source:
    final_reviews = {ident: (state, "BOE-A-" + link, note)
                     for ident, state, link, note in csv.reader(source, delimiter="\t")}


with (repo / "control_articulos.csv").open() as source:
    article_controls = {row["ids_piloto"]: row for row in csv.DictReader(source) if row["ids_piloto"]}


individual_status = {
    "C": "Correspondencia jurídica cotejada individualmente",
    "E": "Error material confirmado",
    "D": "Desajuste por cambio de contenido confirmado",
    "A": "Remisión que conviene aclarar o actualizar",
    "S": "Sustitución expresa",
    "T": "Referencia con función transitoria",
    "H": "Mención histórica de una reforma",
}
with (repo / "cotejo_individual.tsv").open() as source:
    individual_reviews = {ident: (individual_status[code], note)
                          for ident, code, note in csv.reader(source, delimiter="\t")}

individual_evidence = {
    "R0516": ("BOE-A-2000-323", "a671", "https://www.boe.es/diario_boe/txt.php?id=BOE-A-2025-76"),
    "R0569": ("BOE-A-2006-20843", "da", "https://www.boe.es/diario_boe/txt.php?id=BOE-A-2021-11473"),
    "R0504": ("BOE-A-2011-4117", "a88", "https://www.boe.es/buscar/act.php?id=BOE-A-2021-8447#a3"),
    "R0776": ("BOE-A-2011-4117", "a88", "https://www.boe.es/buscar/act.php?id=BOE-A-2021-8447#a3"),
}

with (repo / "estado_segunda_revision.csv").open("w") as file:
    writer = csv.writer(file)
    writer.writerow(["origen","bloque","cita","ids_piloto","avisos","dictamen","ficha","fundamento_individual"])
    for number, (key, entry) in enumerate(queue.items(), 1):
        origin, block, citation, excerpt = key
        note = ""
        individual_note = ""
        name = f"V2-{number:04d}"
        if key in previous:
            name = previous[key]
            status = "Cotejada en ficha anterior"
        elif key[:3] in errors:
            target, anchor, note = errors[key[:3]]
            status = "Error material confirmado"
        elif len(entry["ids"]) == 1 and entry["ids"][0] in individual_reviews:
            ident = entry["ids"][0]
            status, individual_note = individual_reviews[ident]
            target = entry["destino"]
            anchor = article_controls[ident]["ancla"]
            if ident in individual_evidence:
                target, anchor, source_url = individual_evidence[ident]
                individual_note += f" [Disposición de contraste]({source_url})."
            if status == individual_status["C"]:
                name = ""
            else:
                note = individual_note
        elif entry["ids"] and all(ident in final_reviews for ident in entry["ids"]):
            status, link, note = final_reviews[entry["ids"][0]]
            target, _, anchor = link.partition("#")
            if status == "Error material confirmado":
                note += (f" [Norma citada]({official(entry['destino'])}).")
        elif entry["ids"] == ["R0707", "R0708"]:
            target, anchor = "BOE-A-2003-23101", "a33"
            status = "Remisión parcialmente desactualizada por renumeración"
            note = ("La cita al 33.1 para la selección temporal conserva correspondencia. La cita al 33.2 para el período de prueba "
                    "era correcta en 2019. Desde el Real Decreto-ley 12/2022, el período de prueba está en el 33.3 y el 33.2 "
                    "regula la cobertura de plazas interinas. Conviene actualizar solo la segunda cita y explicar la transitoria "
                    "para nombramientos o contratos anteriores. [Reforma de 2022](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2022-11132).")
        elif entry["ids"] == ["R0664"]:
            target, anchor = "BOE-A-2018-16673", "da-14"
            status = "Conservación expresa del régimen anterior"
            note = "La disposición adicional decimocuarta preserva expresamente los artículos 23 y 24 de la ley anterior en los términos que establece. La cláusula derogatoria exceptúa este supuesto."
        elif entry["ids"] == ["R0221"]:
            target, anchor = "BOE-A-2015-11724", ""
            status = "Sustitución expresa"
            note = ("El texto refundido de la Seguridad Social integra la disposición adicional decimoquinta de la Ley 30/1995. "
                    "Su disposición adicional única reconduce las referencias a los preceptos integrados. "
                    "Para el encuadramiento y la opción por una mutualidad, véase la disposición adicional decimoctava.")
        elif entry["ids"] == ["R0503"]:
            target, anchor = "BOE-A-2025-6597", ""
            status = "Entrada en vigor anterior a la publicación prevista expresamente"
            note = ("La disposición final duodécima modifica la Ley de Contratos. La disposición final vigésima fija el 2 de enero de 2025 "
                    "como fecha general de entrada en vigor aunque la publicación sea del 2 de abril. La modificación contractual no figura "
                    "entre las excepciones de entrada en vigor al día siguiente de la publicación. Para un expediente del intervalo debe analizarse "
                    "por separado la aplicación temporal concreta.")
        elif len(entry["ids"]) == 1 and entry["ids"][0] in verified:
            target, anchor, note = verified[entry["ids"][0]]
            status = "Remisión correcta cotejada"
        elif entry["avisos"] and citation in historical_targets:
            target, note = historical_targets[citation]
            anchor = ""
            status = "Referencia histórica correcta"
        elif entry["avisos"] and citation == "real decreto 1191/2012":
            target, anchor = "BOE-A-2012-10476", ""
            status = "Remisión correcta cotejada"
            note = "El Real Decreto 1191/2012 regula el complemento de pensión no contributiva para el alquiler de vivienda."
        elif entry["avisos"] and origin == "BOE-A-2017-5192" and citation == "ley 7/1988":
            target, anchor = "BOE-A-1988-8678", ""
            status = "Remisión correcta cotejada"
            note = "La fecha y el título identifican la Ley de Funcionamiento del Tribunal de Cuentas."
        elif entry["destino"] in rules:
            status, target, anchor, note = rules[entry["destino"]]
        elif origin == "BOE-A-1991-6088" and citation == "ley 6/1986":
            status, target, anchor = "Referencia histórica correcta", "BOE-A-1986-21599", ""
            note = "La ley del presupuesto de 1991 cita el marco presupuestario asturiano de 1986 aplicable entonces. Conservar la cita histórica."
        elif (origin, entry["destino"]) in groups:
            target, anchor = entry["destino"], ""
            status = "Correspondencia material cotejada"
            note = groups[origin, target]
        elif entry["avisos"] and citation in warning_targets:
            target, anchor = warning_targets[citation], ""
            if (origin, citation) in warning_reviews:
                status, note = warning_reviews[origin, citation]
            elif origin in historical_origins:
                status = "Destino de remisión en norma histórica"
                note = ("El destino se identifica en el boletín. La norma de origen fue derogada. "
                        f"[Disposición posterior]({official(historical_origins[origin])}). "
                        "Para expedientes anteriores procede comprobar las transitorias aplicables.")
                if citation in {"ley 2/1986", "ley 4/2000"}:
                    note += " El extractor tomó solo la palabra Ley de la expresión Real Decreto Ley."
            elif citation in warning_rules:
                status = "Remisión desactualizada con regulación sucesora"
                successor, note = warning_rules[citation]
                note += f" [Regulación sucesora]({official(successor)})."
            else:
                status = "Destino documental identificado"
                note = "El BOE identifica el destino por denominación y por la materia del pasaje. El efecto jurídico en un expediente requiere atender a su fecha y a la versión aplicable."
        else:
            control = article_controls[" ".join(entry["ids"])]
            if control["control"] == "Artículo localizado":
                status = "Cotejo documental. Norma y artículo identificados"
            elif control["control"] == "Identidad localizada. Alcance pendiente":
                status = "Cotejo documental. Norma identificada"
            else:
                status = "Requiere revisión adicional"
            name = ""
        if note:
            links = f"[Pasaje]({official(origin, block)}) · [Destino o regla]({official(target, anchor)})"
            if status in {"Error material confirmado", "Defecto de redacción confirmado"}:
                links += f" · [Publicación inicial](https://www.boe.es/diario_boe/txt.php?id={origin})"
            (repo / "fichas" / f"{name}.md").write_text(
                f"# {name} · {origin}, {block}\n\n**{status}**\n\n> {excerpt}\n\n{note}\n\n{links}\n"
            )
        writer.writerow([origin,block,citation," ".join(entry["ids"]),entry["avisos"],status,
                         f"fichas/{name}.md" if name else "", individual_note])
