"""
The entity graph is derived, never invented: every node is a record the query
returned, every edge a value two of them share in an identifier component.
These tests feed the builder canned triple-store answers and check the shape
it hands the page.
"""
import html
import importlib
import re
from importlib.metadata import requires, version

from django.conf import settings
from django.shortcuts import resolve_url
from django.test import SimpleTestCase, override_settings
from django.urls import resolve
from packaging.requirements import Requirement

from console.question import conditions_query
from sdc4_shared.utils.dm_components import reifier_iri

from . import entity_graph as eg
from .sparql_loader import QUERY_CATALOG, load_query

SDC4 = eg.SDC4


def _res(rows):
    """A SPARQL JSON result from plain dict rows."""
    return {'head': {'vars': list(rows[0]) if rows else []},
            'results': {'bindings': [{k: {'type': 'uri' if str(v).startswith('http') else 'literal', 'value': v}
                                      for k, v in r.items()} for r in rows]}}


class FakeClient:
    """Answers each of the builder's four queries by what the query asks for."""

    def __init__(self, nodes, titles, values, parties, fail=False):
        self.nodes, self.titles, self.values, self.parties, self.fail = nodes, titles, values, parties, fail
        self.queries = []

    def query_sparql(self, q):
        self.queries.append(q)
        if self.fail:
            raise RuntimeError('down')
        if 'sdc4:partyRef' in q:
            return _res(self.parties)
        if 'VALUES ?ra ' in q:
            return _res(self.values)
        if 'VALUES ?r ' in q:
            return _res(self.titles)
        return _res(self.nodes)


PART = f'{SDC4}i-nhanesp0000000000000001'
MED = f'{SDC4}i-nhanesm0000000000000001'
RESP = f'{SDC4}i-brfss000000000000000001'
BENE = f'{SDC4}i-cmsbene00000000000000001'
DM_PART = f'{SDC4}dm-eu6yusgq2pgxgrjtyyfxb148'
DM_MED = f'{SDC4}dm-tndwtr3a7jjpqts8sfelkqac'
DM_RESP = f'{SDC4}dm-nbj8jjou284fnttropldxlxx'
DM_BENE = f'{SDC4}dm-rh01ba3d43fede9233iq3p56'
SEQN = f'{SDC4}mc-f0rsytc7qo3amp4fg4mkiv09'
SMOKING = f'{SDC4}mc-ux0ja75r42wwxr0zaa7f821t'
DIABETES = f'{SDC4}mc-hnagitqufjif3d7lge2b3vuf'
SYSTOLIC = f'{SDC4}mc-fpt3z9us817us78ksr84zz91'


def client():
    return FakeClient(
        nodes=[{'inst': PART, 'dm': DM_PART, 'status': 'valid', 'title': 'NHANES Participant'},
               {'inst': MED, 'dm': DM_MED, 'status': 'invalid', 'title': 'NHANES Medication'},
               {'inst': RESP, 'dm': DM_RESP, 'status': 'valid', 'title': 'BRFSS Respondent'},
               {'inst': BENE, 'dm': DM_BENE, 'status': 'valid', 'title': 'CMS Beneficiary'}],
        titles=[{'inst': PART, 'label': 'Respondent Sequence Number (SEQN)', 'v': '93705'},
                {'inst': MED, 'label': 'Generic Drug Name (RXDDRUG)', 'v': 'ATORVASTATIN'},
                {'inst': MED, 'label': 'Respondent Sequence Number (SEQN)', 'v': '93705'},
                {'inst': RESP, 'label': 'Annual Sequence Number (SEQNO)', 'v': '2022000001'},
                {'inst': BENE, 'label': 'Beneficiary Code (DESYNPUF_ID)', 'v': '00013D2EFD8E45D1'}],
        values=[{'a': PART, 'la': 'Respondent Sequence Number (SEQN)', 'mc': SEQN, 'v': '93705'},
                {'a': MED, 'la': 'Respondent Sequence Number (SEQN)', 'mc': SEQN, 'v': '93705'},
                {'a': PART, 'la': 'Smoking Status', 'mc': SMOKING, 'v': 'Former smoker'},
                {'a': RESP, 'la': 'Smoking Status', 'mc': SMOKING, 'v': 'Never smoker'},
                {'a': RESP, 'la': 'Condition: Diabetes', 'mc': DIABETES, 'v': 'No'},
                {'a': BENE, 'la': 'Condition: Diabetes', 'mc': DIABETES, 'v': 'Yes'},
                {'a': PART, 'la': 'Systolic Blood Pressure', 'mc': SYSTOLIC, 'v': '124'}],
        parties=[],
    )


@override_settings(GRAPHDB_WORKBENCH_URL='http://wb.example:7200/')
class EntityGraphTests(SimpleTestCase):
    def test_every_record_is_a_node_addressed_by_the_console(self):
        g = eg.build([PART, MED, RESP, BENE], client())
        by = {n['iri']: n for n in g['nodes'] if n['type'] == 'record'}
        self.assertEqual(set(by), {PART, MED, RESP, BENE})
        self.assertEqual(by[PART]['title'], '93705')
        self.assertEqual(by[MED]['title'], 'ATORVASTATIN')   # the drug name names the record, the SEQN is the fallback
        self.assertEqual(by[PART]['console_url'], '/console/instance/eu6yusgq2pgxgrjtyyfxb148/i-nhanesp0000000000000001/')
        self.assertEqual(by[MED]['status'], 'invalid')
        self.assertEqual(by[BENE]['workbench_url'],
                         'http://wb.example:7200/graphs-visualizations?uri=' + BENE.replace(':', '%3A').replace('/', '%2F'))

    def test_a_shared_subject_identifier_is_a_node_with_an_edge_per_record(self):
        g = eg.build([PART, MED, RESP, BENE], client())
        ids = {n['id']: n for n in g['nodes'] if n['type'] == 'identifier'}
        self.assertEqual(set(ids), {'id:nhanes-participant:93705'})
        seqn = ids['id:nhanes-participant:93705']
        self.assertEqual((seqn['kind'], seqn['title'], seqn['components'], seqn['degree']),
                         ('nhanes-participant', '93705', ['Respondent Sequence Number (SEQN)'], 2))
        edges = {(e['source'], e['target']): e['label'] for e in g['edges']}
        self.assertEqual(edges[(PART, 'id:nhanes-participant:93705')], 'Respondent Sequence Number (SEQN)')
        self.assertEqual(edges[(MED, 'id:nhanes-participant:93705')], 'Respondent Sequence Number (SEQN)')

    def test_a_component_two_studies_compose_is_a_node_labelled_with_each_value(self):
        g = eg.build([PART, MED, RESP, BENE], client())
        comps = {n['id']: n for n in g['nodes'] if n['type'] == 'component'}
        self.assertEqual(set(comps), {f'comp:{eg._local(SMOKING)[3:]}', f'comp:{eg._local(DIABETES)[3:]}'})
        smoking = comps[f'comp:{eg._local(SMOKING)[3:]}']
        self.assertEqual((smoking['title'], smoking['degree'], smoking['studies']),
                         ('Smoking Status', 2, ['BRFSS Respondent', 'NHANES Participant']))
        edges = {(e['source'], e['target']): e['label'] for e in g['edges']}
        self.assertEqual(edges[(PART, smoking['id'])], 'Smoking Status = Former smoker')
        self.assertEqual(edges[(RESP, smoking['id'])], 'Smoking Status = Never smoker')
        self.assertEqual(edges[(BENE, f'comp:{eg._local(DIABETES)[3:]}')], 'Condition: Diabetes = Yes')
        self.assertEqual(len(g['edges']), 6)

    def test_a_value_only_one_record_carries_is_not_a_join(self):
        g = eg.build([PART, MED, RESP, BENE], client())
        self.assertNotIn(f'comp:{eg._local(SYSTOLIC)[3:]}', {n['id'] for n in g['nodes']})
        self.assertEqual(g['legend'], ['BRFSS Respondent', 'CMS Beneficiary', 'NHANES Medication', 'NHANES Participant'])

    def test_the_join_components_are_the_only_ones_asked_for(self):
        c = client(); eg.build([PART, RESP], c)
        value_query = next(q for q in c.queries if 'VALUES ?ra ' in q)
        for comps in eg.JOIN_KEYS.values():
            for ct in comps:
                self.assertIn(f'/dm/v_{ct}_nhanesp0000000000000001>', value_query)   # the reifier of the component in the record
        for ct in eg.SHARED_COMPONENTS:
            self.assertIn(f'/dm/v_{ct}_brfss000000000000000001>', value_query)
        self.assertNotIn('v_uk8p1ggkgmm2ma4q97htm5lb_', value_query)  # income-to-poverty ratio: one study, not a join

    def test_a_record_the_store_cannot_describe_still_counts(self):
        ghost = f'{SDC4}i-ghost0000000000000000001'
        g = eg.build([PART, ghost], client())
        by = {n['iri']: n for n in g['nodes'] if n['type'] == 'record'}
        self.assertEqual(by[ghost]['domain'], 'unknown')
        self.assertEqual(by[ghost]['console_url'], '')

    def test_more_records_than_the_cap_is_said_not_hidden(self):
        many = [f'{SDC4}i-{i:024d}' for i in range(eg.MAX_RECORDS + 5)]
        c = client(); g = eg.build(many, c)
        self.assertTrue(g['truncated'])
        self.assertEqual(sum(1 for q in c.queries if f'<{many[-1]}>' in q), 0)

    def test_a_dead_store_leaves_a_reason_not_an_error(self):
        c = client(); c.fail = True
        g = eg.build([PART], c)
        self.assertEqual(g['nodes'], [])
        self.assertIn('did not answer', g['reason'])

    def test_no_records_no_queries(self):
        c = client()
        self.assertEqual(eg.build([], c)['nodes'], [])
        self.assertEqual(c.queries, [])


class RecordVariableTests(SimpleTestCase):
    def test_record_variables_are_inst_and_numbered_inst(self):
        for v in ('inst', 'inst_2', 'inst_10'):
            self.assertTrue(eg.RECORD_VAR.fullmatch(v), v)
        for v in ('instance', 'inst_city', 'institution', 'domain'):
            self.assertIsNone(eg.RECORD_VAR.fullmatch(v), v)

    def test_record_iris_are_distinct_and_in_result_order(self):
        bindings = [{'inst': {'type': 'uri', 'value': MED}, 'inst_2': {'type': 'uri', 'value': PART}},
                    {'inst': {'type': 'uri', 'value': MED}},
                    {'inst': {'type': 'literal', 'value': 'not an iri'}}]
        self.assertEqual(eg.record_iris_from_bindings(['x', 'inst', 'inst_2'], bindings), [MED, PART])


class ModelFilesTests(SimpleTestCase):
    """The saved queries and the entity graph name components, and the store is loaded from the models' graph files."""
    DMLIB = settings.BASE_DIR / 'mediafiles' / 'dmlib'
    CT_ID = re.compile(r'(?<![a-z0-9])[a-z][a-z0-9]{23}(?![a-z0-9])')
    MATCH = re.compile(r'<skos:(\w+Match) rdf:resource="([^"]+)"')

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.schemas = {p.stem: p.read_text() for p in cls.DMLIB.glob('dm-*.xsd')}
        cls.components = {c for x in cls.schemas.values() for c in re.findall(r'"mc-([a-z0-9]{24})"', x)}

    def test_every_component_a_query_names_is_in_a_model(self):
        for num, entry in QUERY_CATALOG.items():
            named = set(re.findall(r'(?:mc-|/v_)([a-z0-9]{24})', load_query(num)))
            self.assertEqual(named - self.components, set(), entry['file'])

    def test_every_component_the_entity_graph_names_is_in_a_model(self):
        named = set(eg.SHARED_COMPONENTS) | {c for ids in eg.JOIN_KEYS.values() for c in ids}
        self.assertEqual(named - self.components, set())

    def test_the_graph_files_carry_every_concept_link(self):
        self.assertEqual(len(self.schemas), 7)
        for stem, xsd in self.schemas.items():
            links = {(p, html.unescape(o)) for p, o in self.MATCH.findall(xsd)}
            self.assertTrue(links, stem)
            rdf = {(p, html.unescape(o)) for p, o in self.MATCH.findall((self.DMLIB / f'{stem}.rdf').read_text())}
            self.assertEqual(links - rdf, set(), f'{stem}.rdf')
            ttl = (self.DMLIB / f'{stem}.ttl').read_text()
            for name, iri in re.findall(r'^@prefix (\S*:) <([^>]+)> \.', ttl, re.M):     # prov:Plan is <http://www.w3.org/ns/prov#Plan>
                ttl = re.sub(rf'(?<=\s){re.escape(name)}([\w-]+)', lambda m, iri=iri: f'<{iri}{m.group(1)}>', ttl)
            self.assertEqual([o for _, o in links if f'<{o}>' not in ttl], [], f'{stem}.ttl')


class DataEntryTests(SimpleTestCase):
    """What a data-entry form needs before it can store a record."""
    APPS = ('brfss_respondent', 'cms_beneficiary', 'cms_inpatient_claim', 'cms_outpatient_claim',
            'cms_prescription_drug_event', 'nhanes_medication', 'nhanes_participant')

    def test_an_answer_chosen_from_a_list_can_be_written(self):
        for app in self.APPS:
            builder = importlib.import_module(f'{app}.utils.xml_builder').XMLBuilder
            config = importlib.import_module(f'{app}.utils.wizard_config')
            ct = next(ct for ct, m in config.FIELD_METADATA.items() if m['type'] == 'XdToken')
            xml = builder(dm_ct_id=config.COMPONENT_TREE['ct_id'], field_metadata=config.FIELD_METADATA).build_from_wizard(
                'i-test', {'setup': {}, 'data': {ct: 'x'}})
            self.assertIn('<xdtoken-value>x</xdtoken-value>', xml, app)

    def test_the_largest_form_is_under_the_field_limit(self):
        self.assertGreaterEqual(settings.DATA_UPLOAD_MAX_NUMBER_FIELDS, 5000)

    def test_the_sign_in_page_exists(self):
        self.assertTrue(resolve(resolve_url(settings.LOGIN_URL)))

    def test_the_task_queue_accepts_the_redis_client(self):
        wanted = [Requirement(r) for r in requires('kombu') if r.startswith('redis')]
        self.assertTrue(wanted)
        for r in wanted:
            self.assertIn(version('redis'), r.specifier)


class ReifierTests(SimpleTestCase):
    def test_a_record_that_states_an_absence_has_the_same_address(self):
        for prefix in ('i-', 'i-ev-'):
            self.assertEqual(reifier_iri('c' * 24, f'{SDC4}{prefix}abc'), f'https://semanticdatacharter.com/ns/dm/v_{"c" * 24}_abc')

    def test_no_query_builds_an_address_that_keeps_the_ev_prefix(self):
        for text in [load_query(n) for n in QUERY_CATALOG] + [conditions_query()]:
            self.assertNotIn('"/i-")', text)
