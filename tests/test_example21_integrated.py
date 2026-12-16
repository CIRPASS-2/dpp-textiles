"""Example 21: module coverage, declared terms, profiles and selected entailments."""
import shutil
import pytest
from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL
from migration import mat_alignment as m
from scripts import release_metadata as release
from scripts.build_textile_complete import MODULES

ROOT = m.ROOT
EX = Namespace('https://example.org/cirpass-textile/demo-jacket/')
D = Namespace('https://w3id.org/eudpp#')
T = Namespace('https://w3id.org/eudpp/textile-core#')
S = Namespace('https://w3id.org/eudpp/textile-soc#')
# IDENT is not supplied with the package; the example guide names these terms.
IDENT = {D.identifierValue, D.hasGranularity, D.hasScheme, D.item, D.ProductIdentifierScheme}


def example():
    return Graph().parse(ROOT/release.INTEGRATED_EXAMPLE)


def core_snapshots():
    graph = Graph()
    for path in sorted((ROOT/'dependencies/current-core').glob('*.owl')):
        graph.parse(path, format='xml')
    return graph


def declared(graph):
    return {s for s in graph.subjects(RDF.type) if isinstance(s, URIRef)}


def test_every_module_is_instantiated_and_every_project_term_is_declared():
    data, active = example(), m.closure()
    terms = {t for triple in data for t in triple if isinstance(t, URIRef)}
    types, predicates = set(data.objects(None, RDF.type)), set(data.predicates())
    for module in MODULES:
        source = Graph().parse(ROOT/f'ontology/textile-{module}.ttl')
        owned = set(source.subjects(RDFS.isDefinedBy, URIRef('https://w3id.org/eudpp/textile-' + module)))
        assert types & owned and predicates & owned, module
    assert not {t for t in terms if t.startswith('https://w3id.org/eudpp/textile-')} - declared(active)
    outside = {t for t in terms if t.startswith(str(D))} - declared(active)
    assert outside - declared(core_snapshots()) == IDENT


def test_default_and_optional_profiles_conform():
    shapes = Graph()
    for path in sorted((ROOT/'shacl').rglob('*.ttl')):
        shapes.parse(path)
    ok, _, report = validate(m.closure() + example(), shacl_graph=shapes, inference='rdfs',
                             advanced=True, do_owl_imports=False)
    assert ok, report


def test_roles_stay_distinct_with_full_core_snapshots():
    model = m.closure() + core_snapshots() + example()
    DeductiveClosure(OWLRL_Semantics).expand(model)
    constituents = {s for s in model.subjects(RDF.type, T.FibreCompositionComponent) if str(s).startswith(str(EX))}
    assert constituents == {EX.cottonConstituent, EX.polyesterConstituent}
    assert (EX.outerFabricMaterialGroup, RDF.type, S.MaterialGroup) in model
    assert (EX.outerFabricMaterialGroup, RDF.type, D.MaterialOfComposition) not in model
    for part in (EX.zipper, EX.packaging, EX.cottonConstituent, EX.outerFabricMaterialGroup):
        assert (part, RDF.type, D.Product) not in model
    for product in (EX.jacket, EX.fabric, EX.yarn, EX.fibre):
        assert (product, RDF.type, D.Product) in model
    pairs = set(model.subject_objects(OWL.disjointWith))
    for group in set(model.subjects(RDF.type, OWL.AllDisjointClasses)):
        members = list(model.items(model.value(group, OWL.members)))
        pairs |= {(a, b) for a in members for b in members if a != b}
    for individual in {s for s in example().subjects() if isinstance(s, URIRef)}:
        types = set(model.objects(individual, RDF.type))
        assert not [(a, b) for a, b in pairs if a in types and b in types], individual


def test_changed_example_bytes_are_not_authorised(tmp_path):
    assert release.approved_example_additions() == {release.INTEGRATED_EXAMPLE}
    target = tmp_path/release.INTEGRATED_EXAMPLE
    target.parent.mkdir()
    shutil.copyfile(ROOT/release.INTEGRATED_EXAMPLE, target)
    target.write_bytes(target.read_bytes() + b'\n# unapproved\n')
    with pytest.raises(ValueError, match='integrated example bytes changed'):
        release.approved_example_additions(tmp_path)
