"""Contrasta, por separado, las ubicaciones documentales de cada papel de la prueba."""

from collections import Counter, defaultdict
from urllib.parse import unquote, urlsplit

from cribado_juridico import BOE, COTEJO, OUTPUT, PASSAGE, ROOT, URL, get_blocks, read, write


def link_key(href, final_url):
    identifiers = BOE.findall(href) or BOE.findall(final_url)
    return (identifiers[0] if identifiers else "", unquote(urlsplit(href).fragment))


def describe_cited(reference, urls):
    ident = reference["destino"]
    anchor = reference["ancla_destino"]
    if not ident:
        return "destino no identificado por el rastreo"
    matches = {a for i, a in urls if i == ident}
    if not matches:
        return "candidato literal sin enlace en la ficha"
    if anchor and anchor in matches:
        return "enlace al candidato literal con bloque"
    if anchor:
        return "candidato literal enlazado sin el bloque exacto"
    if reference["articulo"]:
        return "sin ancla de artículo identificada por el rastreo"
    return "enlace al candidato literal por norma"


def main():
    lookup = defaultdict(list)
    by_origin = defaultdict(list)
    for row in read(ROOT / "ampliacion_500/total500/remisiones.csv"):
        lookup[row["pasaje"]].append(row)
        by_origin[(row["origen"], row["bloque"])].append(row)
    technical = {row["url"]: row for row in read(OUTPUT / "urls_externas.csv")}
    evidence = defaultdict(list)
    for row in read(OUTPUT / "pruebas_por_ficha.csv"):
        evidence[row["ficha"]].append(row)
    orig = {row["ficha"]: row["citas"] for row in read(OUTPUT / "inventario_fichas.csv")}
    individual = {row["ficha"]: row
                  for group in ("cotejo_juridico_indice.csv", "cotejo_juridico_v2.csv", "cotejo_juridico_individual.csv", "cotejo_defensa.csv", "cotejo_cierre_1.csv", "cotejo_cierre_2.csv")
                  for row in read(OUTPUT / group)}
    result = []
    for row in read(OUTPUT / "registro_juridico.csv"):
        path = row["ficha"]
        mentions = {}
        for ident, anchor, point in PASSAGE.findall(orig[path]):
            refs = lookup[f"{ident}:{anchor}:{point}"] if point else by_origin[(ident, anchor)]
            for r in refs:
                key = (r["pasaje"], r["cita"], r["articulo"], r["destino"])
                mentions[key] = r
        urls = list(dict.fromkeys(URL.findall((ROOT / path).read_text(encoding="utf-8"))))
        keys = {
            link_key(u, technical.get(u, {}).get("url_final_sin_fragmento", "")) for u in urls
        }
        blocks_origin = {
            (i, a) for i, a, _ in PASSAGE.findall(orig[path])
        }
        source_norms = {i for i, _ in blocks_origin}
        observed_origin = keys & blocks_origin
        extra = {(i, a) for i, a in keys if (i, a) not in blocks_origin and i and (i not in source_norms or a)}
        externals = [u for u in urls if not BOE.search(u)]
        if observed_origin:
            origin = "precepto de origen localizado"
        elif any(i in source_norms for i, _ in keys):
            origin = "enlace a la norma de origen sin ancla exacta"
        else:
            origin = "sin enlace BOE identificable al origen"
        if extra:
            destination = "fuente BOE distinta del pasaje de origen identificada"
        elif externals:
            destination = "solo otras fuentes no identificadas por BOE-A"
        else:
            destination = "solo se enlaza el origen o su publicación"
        candidate_results = Counter(describe_cited(ref, keys) for ref in mentions.values())
        inspected = individual.get(path, {})
        exact_anchors = [f"{i}#{a}" for i, a in sorted(extra) if a and a in get_blocks(i)]
        needs_successor = row["categoria"] in {
            "Error material", "Problema de remisión o coordinación", "Sustitución prevista",
            "Error material / Problema de remisión o coordinación", "Conclusión pendiente",
        }
        if inspected:
            successor_status = inspected["estado"]
            successor_note = inspected["resultado"]
        elif needs_successor:
            successor_status = "papel jurídico del destino pendiente de cotejo adicional"
            successor_note = "Los enlaces de destino, reforma o sustitución requieren validarse por la función que corresponde a este pasaje."
        else:
            successor_status = "sucesión no exigible por la categoría registrada"
            successor_note = ""
        result.append({
            "ficha": path,
            "categoria": row["categoria"],
            "origen": origin,
            "fuentes_fuera_del_pasaje_de_origen": destination,
            "destinos_distintos_con_bloque_xml": " | ".join(exact_anchors),
            "comparacion_con_candidatos_previos": " | ".join(f"{k} ({v})" for k, v in sorted(candidate_results.items())),
            "candidatos_literales_sin_bloque": " | ".join(
                sorted({f"{r['cita']} {r['articulo']} → {r['destino']}#{r['ancla_destino']}"
                        for r in mentions.values()
                        if describe_cited(r, keys) in {"candidato literal enlazado sin el bloque exacto", "candidato literal sin enlace en la ficha"}})
            ),
            "destino_correcto_o_regla": successor_status,
            "fundamento_y_limite": successor_note,
        })
    write(OUTPUT / "cadena_documental.csv", result)
    for key in ("origen", "fuentes_fuera_del_pasaje_de_origen", "destino_correcto_o_regla"):
        print(key, Counter(row[key] for row in result))


if __name__ == "__main__":
    main()
