"""Rastreo al corte del piloto y consulta inversa por norma y artículo."""
import argparse
import csv
import gzip
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
sys.path.insert(0, str(PROJECT / "ampliacion"))
from preparar import DAY, aliases, clean, date_in_citation, index_data, local_path, resolve

NORM = re.compile(r"\b(?:real decreto legislativo|real decreto[- ]ley|real decreto|decreto legislativo|decreto[- ]ley|decreto|ley(?: orgánica)?)\s+\d+/\d{4}\b", re.I)
NUM = r"\d+(?:\s+(?:bis|ter|quáter|quater|quinquies|sexies|septies|octies|nonies|decies))?(?:\.\d+)*"
PREFIX = re.compile(r"\bartículos?\s+(" + NUM + r"(?:\s*(?:,|y|e)\s*" + NUM + r")*)\s+(?:de la|del)\s*$", re.I)
SELF = re.compile(r"\bartículo\s+(" + NUM + r")\s+de\s+(?:esta(?: misma)?\s+ley|este(?: mismo)?\s+(?:real decreto(?:-ley)?|texto refundido|decreto legislativo))\b", re.I)
# Segunda pasada posterior al sorteo: las variantes cortas también identifican
# el texto refundido; los nombres territoriales acotan leyes homónimas.
SELF_EXTENDED = re.compile(SELF.pattern.replace("texto refundido", "texto(?: refundido)?"), re.I)
NORM_EXTENDED = re.compile(NORM.pattern.replace(r"\s+\d+/", r"(?:\s+del Principado de Asturias)?\s+\d+/"), re.I)
TITLE = re.compile(r"^artículo\s+(" + NUM + r")\.?$", re.I)
REPEALED = re.compile(r"^\W*(?:derogad[oa]|suprimid[oa]|anulad[oa])\W*$", re.I)
RISK = re.compile(r"\b(plazos?|derechos?|sanci[oó]n\w*|adjudica\w*|subasta\w*|embargo\w*|prestaci[oó]n\w*)\b", re.I)
OMIT = {"nota_pie","articulo","titulo","centro"}
FIELDS = "pasaje origen bloque parrafo clase entrecomillada redaccion desde cita destino articulo ancla_destino comprobacion cambio_destino reforma prioridad texto atribucion".split()

def link(ident, anchor=""):
    return "https://www.boe.es/buscar/act.php?id=" + ident + ("#" + anchor if anchor else "")

def write_csv(path, rows, fields):
    with path.open("w", newline="", encoding="utf-8") as f:
        out = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        out.writeheader()
        out.writerows(rows)

def xml(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rb") as f:
        return ET.parse(f)

def editions(block):
    return sorted((v for v in block.findall("version") if len(v.get("fecha_vigencia","")) == 8
                   and v.get("fecha_vigencia") <= DAY and v.get("fecha_publicacion","") <= DAY),
                  key=lambda v: (v.get("fecha_vigencia"), v.get("fecha_publicacion","")))

def paragraphs(version, legacy=False):
    return [" ".join("".join(p.itertext()).split()) for p in version.iter("p")
            if p.get("class") not in OMIT and (legacy or not p.get("class","").startswith("nota_pie"))]

def scope(title):
    for kind in ("transitoria","derogatoria","final"):
        if title.casefold().startswith("disposición " + kind):
            return kind
    return "ordinaria"

def quoted(text, start_depth, position):
    part = text[:position]
    return start_depth + part.count("«") - part.count("»") > 0

def sortition(key):
    return sha256(("revision-200-20261209-v1|" + key).encode()).hexdigest()

def norm_label(label):
    return clean(label).replace("decreto ley", "decreto-ley")

def refs(text, expanded=False):
    pattern = NORM_EXTENDED if expanded else NORM
    for m in pattern.finditer(text):
        prefix = PREFIX.search(text[:m.start()])
        numbers = re.findall(NUM, prefix[1], re.I) if prefix else [""]
        for num in numbers:
            yield m, clean(num), False
    for m in (SELF_EXTENDED if expanded else SELF).finditer(text):
        yield m, clean(m[1]), True

def examine(manifest, out_dir, pilot):
    index = index_data()
    catalog = aliases(index)
    inputs = list(csv.DictReader(manifest.open()))
    files = {r["id"]: PROJECT / r["ruta"] for r in inputs}
    if not pilot:
        with (HERE/"corpus/destinos_auxiliares.csv").open() as source:
            for row in csv.DictReader(source):
                path = PROJECT / row["ruta"]
                with gzip.open(path, "rb") as f:
                    if sha256(f.read()).hexdigest() != row["sha256"]:
                        raise ValueError(f"Ha cambiado la fuente auxiliar {row['id']}")
                files.setdefault(row["id"], path)

    def locate(ident):
        return files.get(ident) or local_path(ident)

    @lru_cache(maxsize=None)
    def articles(ident):
        result = defaultdict(list)
        for block in xml(locate(ident)).findall(".//bloque"):
            match = TITLE.fullmatch(block.get("titulo","").strip())
            if not match:
                continue
            versions = []
            for v in editions(block):
                body = " ".join(paragraphs(v, legacy=pilot))
                headings = [p for p in v.findall("p") if p.get("class") == "articulo"]
                heading = " ".join("".join(p.itertext()) for p in headings)
                signature = sha256(clean(heading + " " + body).encode()).hexdigest()
                versions.append((v.get("fecha_vigencia"), signature, v.get("id_norma"), bool(REPEALED.fullmatch(body))))
            if versions:
                result[clean(match[1])].append((block.get("id"), versions))
        return result

    @lru_cache(maxsize=None)
    def check_target(target, art, since):
        if not art:
            return "", "identidad_documental", "", ""
        if not locate(target).exists():
            return "", "sin_xml_destino", "", ""
        hits = articles(target).get(art.partition(".")[0], [])
        if len(hits) != 1:
            return "", "articulo_no_univoco" if hits else "articulo_no_localizado", "", ""
        key, history = hits[0]
        if history[-1][3]:
            return key, "articulo_suprimido", "", history[-1][2]
        before = [h for h in history if h[0] <= since]
        if not before:
            return key, "sin_redaccion_al_origen", "", ""
        if before[-1][1] != history[-1][1]:
            first = next(h for h in history if h[0] > since and h[1] != before[-1][1])
            return key, "cambio_de_contenido", first[0], first[2]
        if "." in art:
            return key, "apartado_pendiente_de_cotejo", "", ""
        return key, "articulo_estable", "", ""

    rows = []
    coverage = []
    for src in inputs:
        origin = src["id"]
        start = len(rows)
        block_count = para_count = 0
        for b in xml(locate(origin)).findall(".//bloque"):
            kind_xml = b.get("tipo")
            if kind_xml != "precepto" and (pilot or kind_xml not in {"parte_dispositiva", "encabezado"}):
                continue
            if not pilot and b.get("id","").startswith(("informacionrelacionada","firma")):
                continue
            versions = editions(b)
            if not versions and not pilot and not any(v.get("fecha_vigencia") for v in b.findall("version")):
                # Texto publicado con vigencia sin fechar en la API. Se etiqueta y no se
                # infiere el inicio de vigencia a partir de la fecha de publicación.
                versions = sorted((v for v in b.findall("version") if "00000000" < v.get("fecha_publicacion","") <= DAY),
                                  key=lambda v: v.get("fecha_publicacion"))
            if not versions:
                continue
            if kind_xml == "encabezado" and not any(p.get("class","").startswith("parrafo")
                                                    for p in versions[-1].iter("p")):
                continue
            # Antigüedad continua del párrafo: una reforma de otro apartado no reinicia el reloj.
            previous = {}
            for v in versions:
                pars = paragraphs(v, legacy=pilot)
                previous = {clean(p): previous.get(clean(p), v.get("fecha_vigencia")) for p in pars}
            block_count += 1
            para_count += len(pars)
            block = b.get("id")
            kind = scope(b.get("titulo","")) if kind_xml == "precepto" else kind_xml
            depth = 0
            carrying = None
            for n,p in enumerate(pars,1):
                since = previous[clean(p)]
                # El párrafo introductor puede identificar expresamente la ley modificada.
                # La asignación caduca con el fin de las comillas o con otro párrafo sin cita textual.
                if depth == 0 and not p.lstrip().startswith("«"):
                    carrying = None
                for m, art, internal in refs(p, expanded=not pilot):
                    inside = quoted(p, depth, m.start())
                    label = norm_label(m[0])
                    key = f"{origin}:{block}:{n}"
                    target, anchor, change, reform = "", "", "", ""
                    if internal and inside and (pilot or carrying is None):
                        status = "norma_modificada_por_identificar"
                    else:
                        if internal:
                            record, reason = (carrying if inside else index[origin]), ""
                        elif " del principado de asturias" in label:
                            short = label.replace(" del principado de asturias", "")
                            matches = [r for r in catalog.get(short, []) if "Principado de Asturias" in r["departamento"]["texto"]]
                            record, reason = (matches[0], "") if len(matches) == 1 else (None, "identidad_autonomica_pendiente")
                        else:
                            record, reason = resolve(label, p, m.end(), catalog)
                        dt = None if internal else date_in_citation(p,m.end(),label)
                        if not record:
                            status = reason
                            if dt and catalog.get(label) and not any(r["fecha_disposicion"] == dt for r in catalog[label]):
                                status = "fecha_sin_coincidencia"
                        else:
                            target = record["identificador"]
                            if dt and record["fecha_disposicion"] != dt:
                                status = "fecha_discordante"
                            elif not since:
                                status = "fecha_origen_no_acreditada"
                            elif record["vigencia_agotada"] == "S":
                                status = "destino_historico"
                            else:
                                anchor,status,change,reform = check_target(target, art, since)
                    rows.append(dict(zip(FIELDS,(key,origin,block,n,kind,int(inside),versions[-1].get("fecha_vigencia"),since,
                        m[0],target,art,anchor,status,change,reform,"preferente" if RISK.search(p) else "ordinaria",p,("norma reformada expresa" if carrying and inside and internal else "contexto pendiente" if internal and inside else "texto")))))
                depth = max(0,depth+p.count("«")-p.count("»"))
                if not pilot and not depth and p.rstrip().endswith(":") and re.search(
                    r"(?:queda(?:rá)?(?:n)? redactad|se (?:modifica|añade|introduce|incorpora))", p, re.I
                ):
                    labels = list(NORM.finditer(p))
                    if len(labels) == 1:
                        m = labels[0]
                        record, _ = resolve(norm_label(m[0]), p, m.end(), catalog)
                        dt = date_in_citation(p,m.end(),norm_label(m[0]))
                        if record and (not dt or record["fecha_disposicion"] == dt):
                            carrying = record
        segment = rows[start:]
        coverage.append(dict(origen=origin, serie=src["serie"], ambito=src["ambito"],
                             bloques=block_count, parrafos=para_count, menciones=len(segment),
                             pasajes_con_mencion=len({r["pasaje"] for r in segment})))
    out_dir.mkdir(exist_ok=True, parents=True)
    write_csv(out_dir/"remisiones.csv",rows,FIELDS)
    write_csv(out_dir/"cobertura.csv",coverage,list(coverage[0]))
    inverse = sorted((r for r in rows if r["destino"]), key=lambda r:(r["destino"],r["articulo"],r["pasaje"]))
    write_csv(out_dir/"indice_inverso.csv",inverse,"destino articulo ancla_destino pasaje origen bloque desde comprobacion cambio_destino reforma".split())
    clean_states = {"identidad_documental","articulo_estable"}
    by_passage = defaultdict(list)
    for r in rows:
        by_passage[r["pasaje"]].append(r)
    clean_passages = [k for k,rr in by_passage.items() if all(r["comprobacion"] in clean_states for r in rr)]
    if not pilot:
        queue = []
        for passage,rr in by_passage.items():
            flagged = [r for r in rr if r["comprobacion"] not in clean_states]
            if not flagged:
                continue
            r = rr[0]
            historical = index[r["origen"]]["vigencia_agotada"] == "S"
            substantive = any(x["comprobacion"] in {"articulo_suprimido","cambio_de_contenido"} for x in flagged)
            band = 4 if historical else (1 if substantive and r["prioridad"] == "preferente" else 2 if substantive else 3)
            rule = ""
            if any(x["destino"] == "BOE-A-1992-26318" for x in flagged):
                rule = "Examinar DF 4 y DT 3 Ley 39/2015 según materia, fecha y función de la cita"
            queue.append(dict(orden=band, pasaje=passage, boe=link(r["origen"],r["bloque"]),
                              origen_historico=int(historical), contexto=r["clase"],
                              senales=" | ".join(sorted({x["comprobacion"] for x in flagged})),
                              regla_a_cotejar=rule))
        queue.sort(key=lambda q:(q["orden"],q["pasaje"]))
        write_csv(out_dir/"cola_de_cotejo.csv",queue,list(queue[0]))
    if pilot:
        sample = []
        for k in sorted(clean_passages, key=sortition)[:50]:
            rr = by_passage[k]
            sample.append({"pasaje":k,"origen_boe":link(rr[0]["origen"],rr[0]["bloque"]),"texto":rr[0]["texto"],
                           "destinos":" | ".join(dict.fromkeys(link(r["destino"],r["ancla_destino"]) for r in rr)),
                           "citas":" | ".join(r["cita"]+" "+r["articulo"] for r in rr)})
        assert len(sample) == 50
        write_csv(out_dir/"muestra_50.csv",sample,list(sample[0]))
    tests = [("HUNOSA","BOE-A-2017-12902","da-55","ley 9/2007",{"fecha_sin_coincidencia","fecha_discordante"}),
             ("Subvenciones","BOE-A-2003-20977","a17","ley 50/1997",{"cambio_de_contenido"}),
             ("Subasta","BOE-A-2017-12902","a2-87","ley 1/2000",{"cambio_de_contenido"})]
    evidence = []
    for name,origin,block,label,signals in tests:
        match = [r for r in rows if (r["origen"],r["bloque"],norm_label(r["cita"])) == (origin,block,label)
                 and r["comprobacion"] in signals and (name!="Subvenciones" or r["articulo"]=="24")
                 and (name!="Subasta" or r["articulo"]=="671")]
        if not match:
            raise ValueError(f"No se recuperó {name}")
        evidence.append({"control":name, **match[0]})
    write_csv(out_dir/"controles.csv",evidence,["control"]+FIELDS)
    stats = dict(normas=len(inputs), menciones=len(rows),pasajes=len(by_passage),pasajes_sin_aviso=len(clean_passages),
                 menciones_con_destino=len(inverse), entrecomilladas=sum(r["entrecomillada"] for r in rows),
                 estados=Counter(r["comprobacion"] for r in rows),bloques=Counter(r["clase"] for r in rows))
    (out_dir/"resumen.json").write_text(json.dumps(stats,ensure_ascii=False,indent=2)+"\n")
    print(stats)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fase",choices=["piloto","500"])
    arg = parser.parse_args()
    pilot = arg.fase == "piloto"
    examine(HERE/"corpus"/("piloto.csv" if pilot else "inventario.csv"),HERE/("base200" if pilot else "total500"),pilot)
