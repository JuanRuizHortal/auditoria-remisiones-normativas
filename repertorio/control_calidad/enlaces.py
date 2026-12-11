"""Registra enlaces del repertorio y contrasta sus fragmentos con HTML y XML del boletín."""
import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import re
import subprocess
import tarfile
from urllib.parse import parse_qs, unquote, urldefrag, urlsplit
from xml.etree import ElementTree

from lxml import html

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
ID_BOE = re.compile(r"(?:BOE|DOUE)-[A-Z]-\d{4}-\d+")
URL = re.compile(r'https?://[^\s,<>|\]"“”»]+')
LINK_MD = re.compile(r'\[([^\[\]\n]+)\]\(([^\s)]+)\)')
ALLOW = {'.md', '.tsv', '.csv', '.json', '.lean'}
HEADINGS = "./*[self::h2 or self::h3 or self::h4 or self::h5 or self::h6 or contains(@class,'articulo') or contains(@class,'titulo')]"


def clean_url(value):
    value = value.rstrip(".,;:»'")
    while value.endswith(")") and value.count(")") > value.count("("):
        value = value[:-1]
    return value


def rows_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t" if path.suffix == ".tsv" else ","))


def original_ids():
    result = defaultdict(set)
    cotejo = REPO / "ampliacion_500/cotejo"
    for path in cotejo.glob("*.tsv"):
        for row in rows_csv(path):
            if row.get('ficha') and row.get('pasaje'):
                result[(cotejo / row['ficha']).resolve()].add(row['pasaje'].rsplit(':', 1)[0])
    return result


def collect():
    sources = original_ids()
    externa = defaultdict(list)
    local = []
    for path in sorted(REPO.rglob("*")):
        name = path.relative_to(REPO)
        if name.parts[0] == ".git" or not path.is_file() or path.suffix not in ALLOW:
            continue
        if name.parts[0] == HERE.name and path.suffix != '.md':
            continue
        origins = sources[path.resolve()].copy()
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        if path.suffix == ".md" and 'fichas' in name.parts and lines:
            heading_id = ID_BOE.search(lines[0])
            if heading_id:
                origins.add(heading_id.group())
        fence = None
        for line_num, line in enumerate(lines, 1):
            if path.suffix == ".md":
                marker = re.match(r'^ {0,3}(`{3,}|~{3,})', line)
                if marker:
                    character = marker[1][0]
                    if fence is None:
                        fence = character
                    elif character == fence:
                        fence = None
                    continue
                if fence:
                    continue
            links = {clean_url(link): label for label, link in LINK_MD.findall(line)}
            for target, label in links.items():
                if target.startswith(("https://", "http://")):
                    continue
                if ":" in target:
                    continue
                p, anchor = urldefrag(target)
                file_target = path.parent / unquote(p) if p else path
                local.append([str(name), line_num, label, target, 'existe' if file_target.exists() else 'no_existe'])
            for match in URL.finditer(line):
                target = clean_url(match.group())
                if "):" in target:
                    candidate = target.split("):", 1)[0]
                    if candidate in links:
                        target = candidate
                if not urlsplit(target).hostname:
                    continue
                label = links.get(target, "")
                boe = ID_BOE.search(target)
                frag = urlsplit(target).fragment
                if boe and boe.group() + "#" + frag in origins and frag:
                    role = "origen_por_pasaje"
                elif re.search(r"pasaje|\borigen\b|\btexto \d+", label, re.I):
                    role = "origen_rotulado"
                elif re.search(r"destino correcto|precepto correcto", label, re.I):
                    role = "destino_correcto_rotulado"
                elif re.search(r"destino", label, re.I):
                    role = "destino_o_regla_rotulado"
                elif re.search(r"reforma|derogaci|correcci", label, re.I):
                    role = "reforma_rotulada"
                else:
                    role = "requiere_cotejo_de_función"
                externa[target].append([str(name), line_num, label, target, role])
    return externa, local


class NormasXML:
    def __init__(self):
        self.by_id = {}
        root = REPO / "ampliacion_500/corpus"
        for path in (root / "inventario.csv", root / "destinos_auxiliares.csv"):
            for row in rows_csv(path):
                self.by_id[row["id"]] = (REPO.parent / row["ruta"], row['sha256'])
        for folder in (REPO.parent / 'fuentes', REPO.parent / 'ampliacion/fuentes'):
            if folder.exists():
                for path in folder.glob("BOE-*.xml"):
                    self.by_id.setdefault(path.stem, (path, ""))
        path = root / "xml_ampliacion.tar"
        self.pack = tarfile.open(path) if path.exists() else None
        self.members = {Path(p).name: p for p in self.pack.getnames()} if self.pack else {}

    @lru_cache(maxsize=None)
    def get(self, ident):
        path, expected_hash = self.by_id.get(ident, (None, ''))
        if path is None:
            return {}, "", ""
        if path.exists():
            data = path.read_bytes()
        elif path.name in self.members:
            data = self.pack.extractfile(self.members[path.name]).read()
        else:
            return {}, "", ""
        if path.suffix == ".gz":
            data = gzip.decompress(data)
        digest = hashlib.sha256(data).hexdigest()
        doc = ElementTree.fromstring(data)
        blocks = {b.attrib['id']: b.attrib.get('titulo','') for b in doc.findall(".//bloque") if 'id' in b.attrib}
        if expected_hash and digest != expected_hash:
            return blocks, digest, "discrepancia_sha256"
        return blocks, digest, "contraste_sha256" if expected_hash else "sin_hash_en_manifiesto"


@lru_cache(maxsize=None)
def get_http(url, cache):
    key = hashlib.sha256(url.encode()).hexdigest()
    metadata = cache / (key + ".json")
    if not metadata.exists():
        return {}, {}, ""
    info = json.loads(metadata.read_text())
    body = cache / (key + ".body")
    if not body.exists():
        return info, {}, ""
    data = body.read_bytes()
    info['sha256_respuesta'] = hashlib.sha256(data).hexdigest()
    info['bytes_respuesta'] = len(data)
    if "xml" in info.get("type","").lower() and info["status"] == 200:
        try:
            xml = ElementTree.fromstring(data)
        except ElementTree.ParseError:
            info["xml_invalido"] = True
        else:
            info["identificadores_xml"] = {n.text for n in xml.findall(".//identificador")} | {
                n.get("id_norma") for n in xml.findall(".//version")}
    if data.startswith(b"%PDF-"):
        result = subprocess.run(["pdfinfo", str(body)], capture_output=True, text=True)
        pages = re.search(r"^Pages:\s*(\d+)", result.stdout, re.M)
        if pages:
            info["paginas_pdf"] = int(pages[1])
    if not data or 'html' not in info['type'].lower():
        return info, {}, ""
    tree = html.fromstring(data)
    title = tree.xpath("string(//title)").strip()
    anchors = {}
    for node in tree.xpath("//*[@id] | //a[@name]"):
        anchor = node.get('id') or node.get('name')
        direct = node.xpath(HEADINGS)
        if direct:
            anchors[anchor] = ' '.join(direct[0].text_content().split())
        elif node.tag in {'h2','h3','h4','h5','h6'}:
            anchors[anchor] = ' '.join(node.text_content().split())
        else:
            anchors.setdefault(anchor,'')
    return info, anchors, title


def inspect(link, cache, norms):
    base, frag = urldefrag(link)
    frag = unquote(frag)
    info, anchors, title = get_http(base, cache)
    boe_hint = ID_BOE.search(base) if urlsplit(base).hostname in {'www.boe.es','boe.es'} else None
    boe_title = ID_BOE.search(title)
    boe_expected = boe_hint.group() if boe_hint else ''
    boe_ident = boe_title.group() if boe_title else ''
    xml_blocks, xml_hash, xml_status = norms.get(boe_expected) if boe_expected else ({},'','')
    code = info.get('status',0)
    if code != 200:
        res = f'HTTP_{code}' if code else 'sin_respuesta_http'
    elif boe_expected and title and boe_expected != boe_ident:
        res = 'página_distinta_o_sin_identificador'
    elif not info.get('bytes_respuesta'):
        res = 'respuesta_sin_contenido'
    elif frag:
        pdf_link = re.fullmatch(r'page=(\d+)', frag)
        if pdf_link and info.get('paginas_pdf'):
            res = ('página_pdf_dentro_del_documento' if 1 <= int(pdf_link[1]) <= info['paginas_pdf']
                   else 'página_pdf_fuera_del_documento')
        elif frag in anchors:
            res = 'ancla_html_comprobada'
        elif not anchors:
            res = 'ancla_sin_contraste_en_respuesta'
        else:
            ranges = parse_qs(urlsplit(base).query).get('tn',[])
            res = 'ancla_ausente_en_html' if ranges not in [['1'],['6']] else 'ancla_ausente_en_vista_solicitada'
    elif info.get('xml_invalido'):
        res = 'xml_no_interpretable'
    elif xml_hash and xml_hash == info.get('sha256_respuesta'):
        res = 'xml_oficial_idéntico_al_archivado'
    elif boe_expected and boe_expected in info.get('identificadores_xml', ()):
        res = 'xml_oficial_con_identificador_contrastado'
    else:
        res = 'página_comprobada' if boe_ident or not boe_expected else 'página_sin_identificador_en_título'
    return [res, info.get('ts',''), code, info.get('effective',''), boe_ident, title,
            anchors.get(frag,''), 'si' if frag in xml_blocks else ('no' if xml_blocks and frag else ''),
            xml_blocks.get(frag,''), xml_status, xml_hash,
            info.get('sha256_respuesta',''), info.get('paginas_pdf',''), info.get('error','')]


def write_csv(name, fields, rows):
    with (HERE / name).open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path('/tmp/qc-fetch'))
    parser.add_argument("--listar", action="store_true", help="enumera URLs antes de descargar")
    args = parser.parse_args()
    externa, local = collect()
    if args.listar:
        print('\n'.join(sorted(externa)))
        return
    norms = NormasXML()
    result = {url: inspect(url,args.cache,norms) for url in externa}
    fields = ['resultado','comprobado_utc','http','url_final_sin_fragmento','boe_página','título_página',
              'encabezado_ancla_html','ancla_xml','título_ancla_xml','estado_xml','sha256_xml',
              'sha256_respuesta','páginas_pdf','error_red']
    write_csv('urls_externas.csv', ['url', 'apariciones', *fields],
              ([url, len(externa[url]), *result[url]] for url in sorted(externa)))
    write_csv('apariciones_enlaces.csv', ['archivo','línea','rótulo','url','función'],
              (r for url in sorted(externa) for r in externa[url]))
    write_csv('enlaces_locales.csv', ['archivo','línea','rótulo','ruta','resultado'],local)
    print('URLs distintas',len(externa),'páginas distintas',len({urldefrag(s)[0] for s in externa}),
          'apariciones externas',sum(map(len,externa.values())))
    print(Counter(r[0] for r in result.values()), Counter(r[-1] for r in local))


if __name__ == '__main__':
    main()
