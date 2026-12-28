# One-off for production after the 4.6.1 packages: the seven apps into fair/apps/4.6.1/. Reads the database, writes
# seven zips. A second run stops at the first zip that exists.
import io, os, shutil, tempfile, zipfile
from django.core.management import call_command
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from dmgen.models import DM
MODELS = {
    'brfss_respondent': 'nbj8jjou284fnttropldxlxx', 'cms_beneficiary': 'rh01ba3d43fede9233iq3p56',
    'cms_inpatient_claim': 'yqkg9o23dby293pycivymr1t', 'cms_outpatient_claim': 'wqw5x9fxarsbwo0ahjnun8dm',
    'cms_prescription_drug_event': 'wb5zqa6g9ishu3v9ggoskqf1', 'nhanes_medication': 'tndwtr3a7jjpqts8sfelkqac',
    'nhanes_participant': 'eu6yusgq2pgxgrjtyyfxb148',
}
for app, ct in MODELS.items():
    dm = DM.objects.get(ct_id=ct)
    assert dm.published and dm.title.endswith(' 4.6.0' if app == 'nhanes_medication' else ' 4.6.1'), (ct, dm.title)
    path = f'fair/apps/4.6.1/{app}_sdc_project.zip'
    assert not default_storage.exists(path), path
    out = tempfile.mkdtemp()
    call_command('generate_app', dm=ct, standalone=True, output_dir=out, app_name=app)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(out):
            for f in files:
                p = os.path.join(root, f); z.write(p, os.path.relpath(p, out))
    name = default_storage.save(path, ContentFile(buf.getvalue()))
    print('APP', app, ct, name, len(buf.getvalue()), flush=True)
    shutil.rmtree(out, ignore_errors=True)
print('DONE')
