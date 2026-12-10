"""Resuelve avisos repetidos cuando coinciden función y apartado cotejado."""
import csv
from collections import defaultdict
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
RULES = {
    ("BOE-A-2015-10565","14.2"): (r"(?:electr[óo]nic|por medios digitales)",r"obligad|personas? jur[ií]dicas|relacionarse",
        "El apartado 14.2 enumera los sujetos obligados a relacionarse por medios electrónicos."),
    ("BOE-A-2015-10565","16.4"): (r"registro|oficinas|medios electr",r"present|lugares|remisi",
        "El apartado 16.4 enumera los lugares y registros habilitados para presentar documentos."),
    ("BOE-A-2015-10565","45.1"): (r"publica|diario oficial",r"convocatoria|concurren|resoluci[oó]n|procedimiento",
        "El apartado 45.1 prevé la publicación de actos según el procedimiento y determina su efecto de notificación en los casos previstos."),
    ("BOE-A-2015-10565","24.1"): (r"silencio|desestimad|estimad",r"plazo|solicitud",
        "El apartado 24.1 contiene los efectos del silencio en procedimientos iniciados a solicitud del interesado, con las excepciones legales."),
    ("BOE-A-2015-10565","28.2"): (r"document|certificad",r"oposi|obrar|aport|consult|recab",
        "El apartado 28.2 regula la dispensa de aportar documentos que ya obran en poder de las Administraciones y su consulta."),
    ("BOE-A-2003-20977","22.1"): (r"concurrencia competitiva",r"concesi[oó]n|subvenci[oó]n|ayudas",
        "El apartado 22.1 establece la concurrencia competitiva como procedimiento ordinario de concesión."),
    ("BOE-A-2003-20977","25.4"): (r"plazo",r"resolv|resoluci[oó]n|notifi",
        "El apartado 25.4 regula desde cuándo se computa el plazo máximo de resolución y notificación y sus excepciones."),
    ("BOE-A-2003-20977","25.5"): (r"silencio|desestimad",r"plazo|solicitud",
        "El apartado 25.5 prevé la desestimación por silencio al vencer el plazo para resolver y notificar."),
    ("BOE-A-2003-20977","23.5"): (r"subsan|desistid",r"d[ií]as|requerir",
        "El apartado 23.5 regula el requerimiento de subsanación y los efectos sobre la solicitud."),
    ("BOE-A-2003-20977","23.3"): (r"solicit|document",r"acompa|declaraci[oó]n|aport|presen",
        "El apartado 23.3 regula qué debe acompañar a la solicitud y el uso de declaraciones en los supuestos previstos."),
    ("BOE-A-2003-20977","24.4"): (r"propuesta",r"provisional|alegacion|audiencia",
        "El apartado 24.4 regula la propuesta provisional, su notificación y el trámite de alegaciones."),
    ("BOE-A-2003-20977","11.3"): (r"agrupac|comunidad(?:es)? de bienes|personalidad",r"beneficiari|solicit|subvenci",
        "El apartado 11.3 regula cuándo pueden ser beneficiarias las agrupaciones sin personalidad y sus obligaciones."),
    ("BOE-A-2003-20977","11.2"): (r"miembros asociados",r"beneficiari|actividad",
        "El apartado 11.2 se refiere a los miembros asociados de la persona beneficiaria."),
    ("BOE-A-2003-20977","18.4"): (r"publicidad|difusi|publicitar",r"p[úu]blic|financia",
        "El apartado 18.4 exige publicidad del carácter público de la financiación."),
    ("BOE-A-1998-23233","5.2"): (r"entidades",r"sujetos pasivos|obligados al pago",
        "El apartado 5.2 identifica entidades sin personalidad que pueden resultar obligadas al pago de la tasa."),
    ("BOE-A-2003-20977","37.1"): (r"reintegr|devoluci",r"subvenci|ayuda",
        "El apartado 37.1 enumera causas de reintegro y regula el devengo de intereses."),
    ("BOE-A-2003-20977","34.4"): (r"pagos? anticipad|pagos? a cuenta",r"pag[oa]|anticip",
        "El apartado 34.4 regula pagos anticipados y pagos a cuenta."),
    ("BOE-A-2003-20977","34.5"): (r"pag[oa]",r"requisitos|corriente|reintegro",
        "El apartado 34.5 establece los requisitos de estar al corriente para el pago."),
    ("BOE-A-2003-20977","14.1"): (r"beneficiari",r"obligaciones|deber",
        "El apartado 14.1 enumera obligaciones de la persona beneficiaria."),
    ("BOE-A-2015-10565","14.3"): (r"electr[óo]nic",r"solicit|obligad|relacionarse",
        "El apartado 14.3 habilita a establecer reglamentariamente la relación electrónica para los colectivos previstos."),
    ("BOE-A-2015-10565","69.4"): (r"inexactitud|falsedad|omisi",r"declaraci[oó]n|comunicaci[oó]n",
        "El apartado 69.4 regula los efectos de la falsedad, omisión o inexactitud en declaraciones y comunicaciones."),
    ("BOE-A-2015-10565","69.1"): (r"declaraci[oó]n responsable",r"requisitos|documentaci[oó]n|manifiest",
        "El apartado 69.1 define el contenido y alcance de la declaración responsable."),
    ("BOE-A-2015-10566","2.2"): (r"sector p[úu]blico institucional",r"entidad|organismo",
        "El apartado 2.2 delimita el sector público institucional."),
    ("BOE-A-2015-10566","85.3"): (r"supervisi[oó]n continua",r"intervenci[oó]n|hacienda|organismo",
        "El apartado 85.3 prevé la supervisión continua de organismos y entidades."),
    ("BOE-A-2003-23186","35.4"): (r"entidades",r"sujetos pasivos|obligad|tasa",
        "El apartado 35.4 identifica entidades sin personalidad que pueden ser obligados tributarios."),
    ("BOE-A-2003-23186","62.2"): (r"plazo",r"pago|ingreso|periodo voluntario",
        "El apartado 62.2 establece plazos de pago en el período voluntario de determinadas deudas tributarias."),
    ("BOE-A-2003-23186","167.1"): (r"apremio",r"procedimiento|providencia",
        "El apartado 167.1 regula el inicio del procedimiento de apremio mediante providencia."),
    ("BOE-A-2017-12902","323.4"): (r"redacci[oó]n|documentaci[oó]n t[ée]cnica",r"junta de contrataci[oó]n",
        "El apartado 323.4 establece la incompatibilidad en la Junta de Contratación para quien participó en la documentación técnica."),
    ("BOE-A-2015-10565","5.3"): (r"representaci[oó]n|representante",r"acredit",
        "El apartado 5.3 señala cuándo debe acreditarse la representación."),
    ("BOE-A-2015-10565","68.1"): (r"subsan|desistid",r"requer|plazo|solicitud",
        "El apartado 68.1 regula el requerimiento para subsanar solicitudes."),
    ("BOE-A-2015-10565","66.1"): (r"solicitud",r"contendr|requisitos|datos",
        "El apartado 66.1 enumera el contenido de las solicitudes."),
    ("BOE-A-2015-10566","16.2"): (r"secretari",r"legalidad|actuaciones|funciones",
        "El apartado 16.2 fija las funciones de la secretaría del órgano colegiado."),
    ("BOE-A-2003-20977","19.3"): (r"subvenci[oó]n|ayudas",r"coste|superar|concurrencia",
        "El apartado 19.3 impide superar el coste de la actividad al acumular financiación."),
    ("BOE-A-2003-20977","19.4"): (r"alteraci[oó]n|modificaci[oó]n",r"concesi[oó]n|resoluci[oó]n",
        "El apartado 19.4 prevé modificar la resolución por alteración de las condiciones de concesión."),
    ("BOE-A-2003-20977","10.2"): (r"consejo de ministros|comisi[oó]n delegada",r"autoriz|millones",
        "El apartado 10.2 regula la autorización por cuantía antes de conceder subvenciones."),
    ("BOE-A-2015-10565","41.1"): (r"notificaci[oó]n|notificar",r"electr[óo]nic|medios|preferent",
        "El apartado 41.1 establece condiciones y medios generales para la notificación."),
    ("BOE-A-2015-10565","43.2"): (r"notificaci[oó]n|notificar",r"acceso|rechaz|d[ií]as",
        "El apartado 43.2 regula la práctica o el rechazo por falta de acceso de la notificación electrónica."),
}

def read(name, delimiter=","):
    with name.open(encoding="utf-8",newline="") as stream:
        return list(csv.DictReader(stream,delimiter=delimiter))

def main():
    out=HERE/"lote_apartados_repetidos.tsv"
    used={r["pasaje"] for path in HERE.glob("*.tsv") if path!=out for r in read(path,"\t")}
    controls=defaultdict(list)
    for r in read(HERE/"apartados_textualmente_iguales.csv"):
        controls[r["pasaje"]].append(r)
    alerts=defaultdict(list)
    for r in read(BASE/"total500/remisiones.csv"):
        if r["comprobacion"] not in {"identidad_documental","articulo_estable"}:
            alerts[r["pasaje"]].append(r)
    rows=[]
    for q in read(BASE/"total500/cola_de_cotejo.csv"):
        k=q["pasaje"]
        if q["orden"] != "3" or k in used or not alerts[k]:
            continue
        matched = {(c["destino"], c["articulo"]) for c in controls[k]}
        reasons = []
        sources = [q["boe"]]
        for r in alerts[k]:
            rule = RULES.get((r["destino"], r["articulo"]))
            destination = f"https://www.boe.es/buscar/act.php?id={r['destino']}#{r['ancla_destino']}"
            if not rule or r["entrecomillada"] == "1" or (destination, r["articulo"]) not in matched:
                break
            first, second, reason = rule
            if not all(re.search(pattern, r["texto"], re.I) for pattern in (first, second)):
                break
            reasons.append(reason)
            sources.append(destination)
        else:
            rows.append((k, "correspondencia por regla cotejada",
                         " ".join(dict.fromkeys(reasons)) +
                         " El texto de los apartados coincide antes y al corte. El origen invoca esas mismas funciones.",
                         " | ".join(dict.fromkeys(sources)), ""))
    with out.open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f,delimiter="\t")
        writer.writerow(("pasaje","dictamen","fundamento","fuentes","ficha"))
        writer.writerows(rows)
    print(f"{len(rows)} remisiones repetidas con comprobación del apartado y de la función")

if __name__=="__main__":
    main()
