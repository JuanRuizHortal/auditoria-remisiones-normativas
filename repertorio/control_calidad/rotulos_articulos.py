"""Contrasta los rótulos que nombran un artículo con su encabezado en el BOE."""
import csv
import hashlib
import subprocess
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit

OUT=Path(__file__).resolve().parent
def read(name):
    with (OUT/name).open(newline='') as stream:
        return list(csv.DictReader(stream))

def normalize(text):
    return ''.join(c for c in unicodedata.normalize('NFKD',text.lower()) if not unicodedata.combining(c))

number=re.compile(r'\bart(?:iculo|\.)\s*(\d+)(?:\.\d+)*(?:\s+(bis|ter|quater|quinquies|sexies|septies|octies|nonies|decies))?\b')
def main():
    urls={r['url']:r for r in read('urls_externas.csv')}
    with (OUT/'rotulos_articulos.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['archivo','línea','rótulo','encabezado','url','resultado'])
        for r in read('apariciones_enlaces.csv'):
            u=urls[r['url']]
            label=normalize(r['rótulo'])
            if not r['archivo'].endswith('.md') or not urlsplit(r['url']).fragment:
                continue
            expected=number.findall(label)
            if len(expected)!=1:
                continue
            heading=u['encabezado_ancla_html'] or u['título_ancla_xml']
            actual=number.search(normalize(heading))
            parts=urlsplit(r['url'])
            if parts.fragment.startswith('page=') and parts.fragment[5:].isdigit():
                base=r['url'].split('#')[0]
                body=Path('/tmp/qc-fetch')/(hashlib.sha256(base.encode()).hexdigest()+'.body')
                page=parts.fragment[5:]
                text=(subprocess.check_output(['pdftotext','-layout','-f',page,'-l',page,str(body),'-']).decode() if body.is_file() else '')
                pattern=r'(?:^|\s{3,})articulo\s+'+re.escape(expected[0][0])+r'\s*[.—–-]'
                state=('artículo localizado en la página del PDF' if re.search(pattern,normalize(text),re.M) else 'PDF pendiente de cotejo de contenido')
            elif 'reforma del' in label and heading.startswith('Disposición final segunda. Modificación del Real Decreto 778/2012'):
                state='el rótulo identifica el precepto modificado por la disposición'
            elif not actual:
                state='encabezado sin número comparable'
            elif actual.groups(default='')==expected[0]:
                state='coincide el artículo'
            else:
                state='requiere verificar qué elemento describe el rótulo'
            writer.writerow([r['archivo'],r['línea'],r['rótulo'],heading,r['url'],state])
if __name__=='__main__':
    main()
