"""
The console renders one record three ways. These tests render the templates
with canned context and check the things that broke once: the page title
carried a <script> (fixed in #19), and the version badge drifted from the
tag (now read from app/sdc4/VERSION).
"""
import importlib
import re
from pathlib import Path

from django.conf import settings
from django.template.loader import render_to_string
from django.test import RequestFactory, SimpleTestCase, override_settings

# Plain static storage: the tests render templates, they do not need a collectstatic
# manifest, and the CI runner has none.
PLAIN_STATIC = override_settings(STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
})


def render(template, ctx):
    """Render with a request so the context processors (the version among them) run."""
    return render_to_string(template, ctx, request=RequestFactory().get('/'))


@PLAIN_STATIC
class ConsoleTemplateTests(SimpleTestCase):
    def test_instance_title_is_clean_and_script_sits_before_body_end(self):
        html = render('console/instance.html', {
            'h': {'dm_label': 'CivilRegistry', 'instance_id': 'i-test', 'ct_id': 'dm-test',
                  'validation_status': 'valid', 'validation_label': 'Valid', 'stated_absences': []},
            'pane': 'table', 'panes': ['table', 'document', 'graph'], 'rows': [],
            'nav': {'prev': 'i-prev', 'next': 'i-next', 'position': 2, 'total': 3}, 'governed': None,
        })
        title = re.search(r'<title>(.*?)</title>', html, re.S).group(1)
        self.assertIn('CivilRegistry i-test', title)
        self.assertNotIn('<script', title)
        self.assertLess(html.index('keydown'), html.index('</body>'))
        self.assertGreater(html.index('keydown'), html.index('<main>'))


@PLAIN_STATIC
class VersionTests(SimpleTestCase):
    def test_version_file_is_the_single_source(self):
        on_disk = (Path(settings.BASE_DIR) / 'VERSION').read_text().strip()
        self.assertRegex(on_disk, r'^\d+\.\d+\.\d+$')
        self.assertEqual(settings.APP_VERSION, on_disk)

    def test_templates_carry_the_version_not_a_literal(self):
        for template, ctx in (('demo/base.html', {}), ('index.html', {})):
            html = render(template, ctx)
            self.assertIn(f'v{settings.APP_VERSION}', html, template)
            found = set(re.findall(r'\bv(\d+\.\d+\.\d+)\b', html))
            self.assertEqual(found, {settings.APP_VERSION}, template)


@PLAIN_STATIC
class FrontPageTests(SimpleTestCase):
    """The front page says what the records with a gap are: they state an absence, and they pass."""

    def test_a_stated_absence_is_not_called_a_refusal(self):
        page = render('console/index.html', {
            'domains': [{'label': 'NHANES Medication', 'ct_id': 'x', 'count': 244, 'invalid': 0, 'stated': 7, 'latest': None}],
            'stated': [{'ct_id': 'x', 'label': 'NHANES Medication', 'instance_id': 'i-ev-1', 'status': 'valid_with_ev', 'absences': ['Generic Drug Name']}],
            'total_records': 244, 'total_invalid': 0, 'total_stated': 7})
        self.assertIn('stating an absence', page)
        self.assertIn('Generic Drug Name', page)
        self.assertIn('passed', page)
        self.assertNotIn('refused', page)
        self.assertNotIn('invalid', page)


class DataEntryTests(SimpleTestCase):
    """Each app's record builder is one generator's file, whole: a mix of two writes yes/no fields with a name it lacks."""

    def test_every_app_writes_a_boolean_as_the_reference_model_names_it(self):
        apps = sorted(p.parent.parent.name for p in Path(settings.BASE_DIR).glob('*/utils/xml_builder.py'))
        self.assertEqual(len(apps), 7)
        for app in apps:
            builder = importlib.import_module(f'{app}.utils.xml_builder').XMLBuilder
            self.assertEqual(builder.BOOLEAN_VALUE_ELEMENTS, ('true-value', 'false-value'), app)
            name = builder._get_value_element_name
            self.assertEqual((name(None, 'XdBoolean', {}, True), name(None, 'XdBoolean', {}, False)), ('true-value', 'false-value'), app)
