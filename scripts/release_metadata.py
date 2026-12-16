"""Exact 2.1.0 header transition from the approved cumulative candidate."""
from functools import lru_cache
import hashlib
from pathlib import Path
import re
import subprocess
from rdflib import Graph
from rdflib.compare import isomorphic

ROOT = Path(__file__).resolve().parents[1]
BASELINE = 'bd4f84d202ea34249f9a2489430a15751e0de3f1'
VERSION = '2.1.0'
DATE = '2026-12-04'
OLD = 'integration-2026-11.3'
DPP_PATH = 'mireot/dpp-textile-mireot.ttl'
DPP_IRI = 'https://w3id.org/eudpp/textile-dpp-mireot'
DPP_DATE = '2026-12-10'
# The current extract differs from the 96-triple Textile 2.0.0 extract (Issue #15
# commodityCode), so it needs its own version identity. Only these three header
# fields change; the historical /2.0.0 graph and its catalogues are untouched.
DPP_HEADER = (
    ('dcterms:modified "2026-10-27"^^xsd:date ;', 'dcterms:modified "' + DPP_DATE + '"^^xsd:date ;'),
    ('owl:versionIRI <' + DPP_IRI + '/2.0.0> ;', 'owl:versionIRI <' + DPP_IRI + '/' + VERSION + '> ;'),
    ('owl:versionInfo "Version 2.0.0 candidate" .', 'owl:versionInfo "Version ' + VERSION + '" .'),
)
DPP_ROUTE = ('  <uri name="' + DPP_IRI + '/2.0.0" uri="' + DPP_PATH + '" />\n',
             '  <uri name="' + DPP_IRI + '/' + VERSION + '" uri="' + DPP_PATH + '" />\n')

# Example 21 postdates every pinned baseline. Authorise exactly this file by its
# bytes, independently of the candidate manifest, and exactly these guide edits.
INTEGRATED_EXAMPLE = 'examples/example-21-integrated-textile-dpp.ttl'
INTEGRATED_EXAMPLE_SHA256 = '9d6e4f22e716e231c8929f0ca176082dc6abbcce7e6f43de56dd575d9d052806'
EXAMPLE_GUIDE_EDITS = (
    (
     b'This directory contains 20 numbered illustrative examples',
     b'This directory contains 21 numbered illustrative examples'),
    (
     b'and 20 disclaims classification of a real product. The remaining graphs present\n',
     b'20 disclaims classification of a real product; and 21 declares all its data\n'
     b'synthetic. The remaining graphs present\n'),
    (
     b'uses all\n'
     b'21 Turtle files as',
     b'uses all\n'
     b'22 Turtle files as'),
    (
     b'| [Optional reference individuals](issue10-textile-reference-individuals.ttl)',
     b'| [21 integrated Textile DPP](example-21-integrated-textile-dpp.ttl) | One fictional item-level jacket linking composition, structure, process, durability, assessment, indicator, use context, repair, recyclability, recycled content, SoC and LCA data. | All twelve modules | Explicit: product, passport, actor, identifier, composition, SoC and LCA terms, partly outside the active import closure; see the section below. | Q + R + S; also compatible with A and optional concentration completeness. No passport, identifier, actor or LCA constraints. |\n'
     b'| [Optional reference individuals](issue10-textile-reference-individuals.ttl)'),
    (
     b'with CORE material constituents and distinct recycled-content mass bases.\n',
     b'with CORE material constituents and distinct recycled-content mass bases.\n'
     b'Use **21** to see all twelve modules connected around one product.\n'),
    (
     b'## Filename versions and package loading\n',
     b'## Integrated product example\n'
     b'\n'
     b'Example **21** shows how the twelve active modules connect around one product,\n'
     b'where the other examples isolate one modelling topic. It is a synthetic,\n'
     b'non-normative illustration: not a DPP template, an exchange profile, a list of\n'
     b'required fields, or evidence of a test, certification or legal determination.\n'
     b'\n'
     b'| Module | Illustrated by |\n'
     b'| --- | --- |\n'
     b'| Core | Apparel type, textile mass fraction, 60/40 fibre composition, fibre-yarn-fabric component chain |\n'
     b'| Common | Quantitative values with units; reference period |\n'
     b'| Structure | Fabric mass per unit area |\n'
     b'| Associated Materials | Zipper and its material, packaging, dye |\n'
     b'| Process | Weaving and dyeing executions; care and end-of-life instructions |\n'
     b'| Durability | Intrinsic durability, dimensional stability, deformation, pilling, zipper failure |\n'
     b'| Assessment | Methods, executions, cycle setting and results bound to assessed aspects |\n'
     b'| Indicator | Robustness score derived from results using a method |\n'
     b'| Context | Washing frequency over a reference period |\n'
     b'| Repairability | Service, guidance, assessment, priority element, repair event |\n'
     b'| Recyclability | Route, criterion results, barrier, score, two recycled-content declarations |\n'
     b'| SoC | Presence, qualification, location, concentration, threshold evaluation, handling |\n'
     b'\n'
     b'Gross mass is 1.00 kg, of which 0.96 kg is textile and 0.04 kg trims. Fibre\n'
     b'fractions are relative to the textile mass. The same 0.24 kg of recycled\n'
     b'polyester is declared twice, on different bases: 0.25 of the 0.96 kg product\n'
     b'mass excluding trims, and 0.625 of the 0.384 kg polyester constituent.\n'
     b'\n'
     b'Validation uses the same offline closure as the other examples. Several CORE\n'
     b'terms are outside that closure, so default validation does not check them:\n'
     b'\n'
     b'- ACTOR, CON, LCA and P_DPP terms (for example `dpp:actorName`,\n'
     b'  `dpp:hasManufacturer`, `dpp:hasLCAStudy` and `dpp:hasDPP`) are defined in the\n'
     b'  [reference snapshots](../dependencies/current-core/README.md). Load those\n'
     b'  sources explicitly to use their axioms.\n'
     b'- `dpp:identifierValue`, `dpp:hasGranularity`, `dpp:hasScheme`, `dpp:item` and\n'
     b'  `dpp:ProductIdentifierScheme` belong to CORE IDENT, which is\n'
     b'  [outside this package](../docs/DEPENDENCIES.md). They were compared with the\n'
     b'  published IDENT 1.3.0; a consumer must select and pin that module.\n'
     b'- Postal-address details use Schema.org properties not declared here.\n'
     b'\n'
     b'Conformance to the selected profiles establishes neither complete CORE\n'
     b'validation nor OWL DL consistency. `dpp:followsPEFCR` identifies a rules document\n'
     b'for a fictional study; it is not a compliance declaration. The repair event is\n'
     b'undated, so the graph does not state which zipper is currently fitted.\n'
     b'\n'
     b'## Filename versions and package loading\n'),
)


@lru_cache(maxsize=None)
def baseline_bytes(path):
    return subprocess.check_output(['git', 'show', BASELINE + ':' + path], cwd=ROOT)


def expected_bytes(raw, path):
    """Change enumerated ontology-header fields; preserve all other source bytes."""
    iri = 'https://w3id.org/eudpp/' + Path(path).stem
    text = raw.decode('utf8')
    if path.startswith('compat/'):
        text = text.replace(iri + '/dev/' + OLD, iri + '/' + VERSION)
        text = text.replace(iri + '/dev/integration-2026-11.2', iri + '/2.0.0')
        text = text.replace('"Version ' + OLD + '"', '"Version ' + VERSION + '"')
    else:
        text = text.replace('owl:versionIRI <' + iri + '/dev/' + OLD + '>',
                            'owl:versionIRI <' + iri + '/' + VERSION + '>')
        text = text.replace('owl:versionInfo "Version ' + OLD + '"',
                            'owl:versionInfo "Version ' + VERSION + '"')
        if path == 'ontology/textile-common.ttl':
            text = text.replace('    owl:priorVersion <' + iri + '/dev/integration-2026-11.2> ;\n', '')
        else:
            text = text.replace('owl:priorVersion <' + iri + '/dev/integration-2026-11.2>',
                                'owl:priorVersion <' + iri + '/2.0.0>')
        text = text.replace('Version ' + OLD + '."@en', 'Version ' + VERSION + '."@en')
        text, count = re.subn(r'(    dcterms:modified ")[^"]+("\^\^xsd:date)',
                              lambda m: m[1] + DATE + m[2], text)
        if count != 1:
            raise ValueError('Expected one revision date: ' + path)
    return text.encode('utf8')


def expected_dpp_bytes(raw):
    """Replace exactly the three approved DPP extract header fields."""
    text = raw.decode('utf8')
    for old, new in DPP_HEADER:
        if text.count('    ' + old + '\n') != 1:
            raise ValueError('DPP MIREOT header precondition failed: ' + old)
        text = text.replace('    ' + old + '\n', '    ' + new + '\n')
    return text.encode('utf8')


def expected_dpp_graph(graph):
    """Apply the same three-triple DPP header transition to a parsed graph."""
    from rdflib import URIRef, Literal, OWL
    from rdflib.namespace import DCTERMS, XSD
    iri = URIRef(DPP_IRI)
    result = graph + Graph()
    for predicate, old, new in (
            (DCTERMS.modified, Literal('2026-10-27', datatype=XSD.date), Literal(DPP_DATE, datatype=XSD.date)),
            (OWL.versionIRI, URIRef(DPP_IRI + '/2.0.0'), URIRef(DPP_IRI + '/' + VERSION)),
            (OWL.versionInfo, Literal('Version 2.0.0 candidate'), Literal('Version ' + VERSION))):
        if set(result.objects(iri, predicate)) != {old}:
            raise ValueError('DPP MIREOT header precondition failed: ' + str(predicate))
        result.remove((iri, predicate, old))
        result.add((iri, predicate, new))
    return result


def expected_dpp_catalogue(raw):
    """Route the DPP /2.1.0 key to the current extract; drop its /2.0.0 key."""
    old, new = (route.encode('utf8') for route in DPP_ROUTE)
    if raw.count(old) != 1 or new in raw:
        raise ValueError('DPP catalogue route precondition failed')
    return raw.replace(old, new)


def expected_example_guide(raw):
    """Apply exactly the approved example 21 edits to the released guide."""
    for old, new in EXAMPLE_GUIDE_EDITS:
        if raw.count(old) != 1:
            raise ValueError('Example guide precondition failed: ' + old.decode('utf8'))
        raw = raw.replace(old, new)
    return raw


def approved_example_additions(root=ROOT):
    """Return the one approved later example after checking its exact bytes."""
    raw = (Path(root)/INTEGRATED_EXAMPLE).read_bytes()
    if hashlib.sha256(raw).hexdigest() != INTEGRATED_EXAMPLE_SHA256:
        raise ValueError('Approved integrated example bytes changed')
    return {INTEGRATED_EXAMPLE}


def preserved_bytes(raw, path):
    """Compose historical byte guards with only the approved later transitions."""
    if path.startswith(('ontology/textile-', 'compat/')):
        return expected_bytes(raw, path)
    if path == DPP_PATH:
        return expected_dpp_bytes(raw)
    if path == 'shacl/README.md':
        raw = raw.replace(b'the issue #20 source implementation records describe test-only guards for', b'the regression fixtures contain test-only guards for')
        raw = raw.replace(b'[cumulative integration record](../migration/PHASE4_IMPLEMENTATION.md)', b'[reproduction guidance](../migration/README.md#reproduction)')
        raw = raw.replace(b'[point-5](../docs/ISSUE20_POINT5_IMPLEMENTATION.md)', b'[outcome guidance](../docs/MODELLING_GUIDE.md#txt-dec-015)')
        raw = raw.replace(b'[point-6](../docs/ISSUE20_POINT6_IMPLEMENTATION.md) source records', b'[timing guidance](../docs/MODELLING_GUIDE.md#assessment-times)')
    if path == 'examples/README.md':
        raw = raw.replace(
            b'reference-individual dataset for the unpublished `integration-2026-11.3`\npackage. They',
            b'reference-individual dataset for Textile Ontology 2.1.0.\nThey')
        raw = expected_example_guide(raw)
    if path == 'tests/test_migration_publication.py':
        raw = raw.replace(b"'integration-2026-11.3' in landing", b"'2.1.0' in landing")
    return raw


def expected_catalogue(raw):
    # Validation profiles have independent, byte-preserved version identities.
    pattern = rb'(name="https://w3id.org/eudpp/textile-[a-z-]+)/dev/integration-2026-11\.3(")'
    return expected_dpp_catalogue(re.sub(pattern, lambda m:m[1]+b'/2.1.0'+m[2], raw))


def expected_public_loader(raw):
    old = b"URIRef(str(ontology)+'/dev/integration-2026-11.3')"
    new = b"URIRef(str(ontology)+'/2.1.0')"
    if raw.count(old) != 1:
        raise ValueError('Public version assertion precondition changed')
    return raw.replace(old, new).replace(b'Current Textile development version mismatch',
                                        b'Current Textile release version mismatch').replace(
        b'Current Textile modules use the approved unpublished development identity.',
        b'Current Textile modules use the approved 2.1.0 release identity.')


def expected_graph(graph, path):
    from migration.integration_contract import _parse_source_turtle as parse_turtle
    original = parse_turtle(baseline_bytes(path).decode('utf8'), path)
    if not isomorphic(graph, original):
        raise ValueError('Release precondition differs from cumulative baseline: ' + path)
    return parse_turtle(expected_bytes(baseline_bytes(path), path).decode('utf8'), path)


def restore_graph(graph, path):
    from migration.integration_contract import _parse_source_turtle as parse_turtle
    original = parse_turtle(baseline_bytes(path).decode('utf8'), path)
    if not isomorphic(graph, expected_graph(original, path)):
        raise ValueError('Unauthorized release graph: ' + path)
    return original


def prepare():
    paths = sorted('ontology/' + p.name for p in (ROOT/'ontology').glob('textile-*.ttl'))
    paths.append('compat/textile-connector.ttl')
    for path in paths:
        (ROOT/path).write_bytes(expected_bytes(baseline_bytes(path), path))
    (ROOT/DPP_PATH).write_bytes(expected_dpp_bytes(baseline_bytes(DPP_PATH)))
    (ROOT/'VERSION').write_text(VERSION + '\n', encoding='utf8', newline='\n')
    (ROOT/'catalog-v001.xml').write_bytes(expected_catalogue(baseline_bytes('catalog-v001.xml')))
    (ROOT/'scripts/validate_public.py').write_bytes(expected_public_loader(baseline_bytes('scripts/validate_public.py')))


if __name__ == '__main__':
    prepare()
