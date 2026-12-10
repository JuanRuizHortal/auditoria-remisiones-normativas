"""Regenera el balance a partir de las salidas locales del control."""
import csv
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent

def rows(name):
    with (OUT / name).open(newline='', encoding='utf-8-sig') as source:
        return list(csv.DictReader(source))

def section(title, records, column):
    counts = Counter(r[column] or 'Sin clasificar' for r in records)
    values = '\n'.join(f'| {key} | {count} |' for key, count in sorted(counts.items()))
    return f'## {title}\n\n| Resultado | Número |\n|---|---:|\n{values}\n'

def main():
    passages = rows('trazabilidad_4238.csv')
    pilot = rows('trazabilidad_piloto.csv')
    links = rows('urls_externas.csv')
    reviews = rows('registro_juridico.csv')
    versions = rows('redacciones_origen.csv')
    cards = rows('inventario_fichas.csv')
    main_cards = [r for r in cards if r['principal'] == r['ficha']]
    local = rows('enlaces_locales.csv')
    ambiguities = [r for r in main_cards if r['importancia']=='Indeterminada']
    doubts = '\n'.join(f"- {r['ficha']}. {r['criterio_importancia']}" for r in ambiguities)
    assert len({r['ficha'] for r in cards}) == len(cards)
    assert all((OUT.parent/r['principal']).is_file() and (OUT.parent/r['ficha']).is_file() for r in cards)
    assert len({r['pasaje'] for r in passages}) == 4238 and len(pilot) == 630
    assert all(r['fundamento'] for r in pilot)
    assert len(reviews) == len(cards)
    assert {r['ficha'] for r in reviews} == {r['ficha'] for r in cards}
    roles = rows('cadena_documental.csv')
    alternate = rows('alternativas_DOUE.csv')
    healthy = {'ancla_html_comprobada','página_comprobada','página_pdf_dentro_del_documento',
               'xml_oficial_con_identificador_contrastado','xml_oficial_idéntico_al_archivado'}
    uses = rows('apariciones_enlaces.csv')
    md_urls = {r['url'] for r in uses if r['archivo'].endswith('.md')}
    md_issues = [r for r in links if r['url'] in md_urls and r['resultado'] not in healthy]
    open_roles = sum('pendiente de cotejo adicional' in r['destino_correcto_o_regla'] for r in roles)
    lines = ['# Control de calidad del repertorio normativo',
        'Versión de las normas examinada a 9 de diciembre de 2026. Control local del 10 de diciembre de 2026.',
        f'La ampliación contiene {len(set(r["pasaje"] for r in passages))} pasajes con dictamen y {len(passages)} señales. El piloto conserva {len(pilot)} filas de revisión. Las dos series pueden abarcar el mismo precepto. El índice por norma reúne las apariciones y sus alias.',
        f'Hay {len(cards)} documentos, {len(main_cards)} fichas principales y {len(cards)-len(main_cards)} antecedentes o duplicados enlazados a su principal. Cada archivo se conserva en su ubicación original.',
        section('Dictamen de las fichas principales',main_cards,'categoria'),
        section('Importancia de las fichas principales',main_cards,'importancia'),
        '## Casos en que la importancia depende de una prueba adicional',
        doubts or 'Todos los casos principales tienen valoración.',
        section('Enlaces locales',local,'resultado'),
        section('Cotejo literal del origen en las versiones oficiales', versions, 'estado_literal'),
        section('Vigencia de los pasajes de origen según los metadatos oficiales',versions,'situación_origen'),
        'En un bloque derogado puede seguir leyéndose la redacción que tuvo antes de su derogación. El control de caducidad detectó, entre otras, las referencias históricas de los antiguos artículos 114 y 115 del reglamento de contratos y dos pasajes asturianos sobre bomberos y estadística.',
        section('Comprobación de enlaces externos únicos', links, 'resultado'),
        section('Excepciones de acceso en documentos Markdown', md_issues,'resultado') if md_issues else 'Todos los enlaces de los documentos Markdown abren el documento o el fragmento indicado.',
        f'Para {len(alternate)} direcciones EUR-Lex se comprobó también el texto del DOUE servido por el BOE. Las equivalencias entre los enlaces, los títulos de las publicaciones y sus huellas se conservan en alternativas_DOUE.csv.',
        section('Cobertura de los preceptos de origen', roles,'origen'),
        section('Cobertura del destino documental', roles,'fuentes_fuera_del_pasaje_de_origen'),
        f'El registro de función jurídica identifica {open_roles} fichas con el papel del destino pendiente de cotejo adicional.',
        section('Revisión jurídica adicional de los documentos', reviews, 'estado_juridico'),
        '## Cómo interpretar las cifras',
        'El cotejo literal permite localizar el texto en la edición examinada. Para sostener una corrección jurídica hay que identificar también el destino, su vigencia, la reforma y, cuando proceda, la disposición transitoria. Una dirección que responde puede abrir una página distinta de la citada.',
        '## Comprobaciones formales',
        'Lean 4.19.0 verificó las cuatro demostraciones del contraste a partir de 52 hechos derivados de 27 ediciones en 11 XML. En cuatro ensayos separados se alteró una premisa en una copia temporal y la prueba correspondiente falló. Los registros son contraste_lean.log y prueba_mutaciones.log.',
        '## Archivos de comprobación',
        'La tabla de pasajes y señales está en trazabilidad_4238.csv. Para el piloto, véase trazabilidad_piloto.csv. Las fechas de las versiones se encuentran en redacciones_origen.csv. Las comprobaciones externas están en urls_externas.csv y los enlaces internos en enlaces_locales.csv. El registro_juridico.csv identifica el estado de cada documento. Las fichas y sus pruebas están en pruebas_por_ficha.csv y cadena_documental.csv. El índice navegable está en ../ampliacion_500/cotejo/INDICE_POR_NORMA.md. Los ejemplos de reclasificación se explican en CAMBIOS_DESTACADOS.md.',
    ]
    (OUT / 'INFORME_CONTROL_CALIDAD.md').write_text('\n\n'.join(lines)+'\n')

if __name__ == '__main__':
    main()
