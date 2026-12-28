# Changelog

All notable changes to the FAIR Data Demo. Version numbers follow the SDC4 release line the models are published on.

## 4.6.2 (2026-12-28)

**The first `make demo` builds its image once.** The web server and the task worker share one image, and Docker Compose
built it for both at the same time. On recent Docker versions the second build could stop with `image already exists`.
`make up` now builds the image before the stack starts. If 4.6.1 stopped there, running `make demo` again also works.

The models, the records and the applications are those of 4.6.1.

## 4.6.1 (2026-12-28)

There is no 4.6.0 of the demo: its models were published as 4.6.0 and revised as 4.6.1 before a release was made.
`models-4.6.0.json` and `models-4.6.1.json` record both steps.

**Every number limit is in the schema.** SDCStudio 4.37.17 writes every limit a component states into the published schema:
total and fraction digits, exclusive bounds and bounds of zero. Six of the seven models are revised for it; NHANES
Medication already carried all of its limits and stays at 4.6.0.

- **The survey weights allow the digits the agencies publish:** _LLCPWT, WTINT2YR and WTMEC2YR are 18 digits with 16
  decimals; they stated 12 and 4.
- **The FHIR body measures and temperature, and BMI, allow the decimals the records carry.**

**The console says what a stated absence is.** Its front page listed records that carry an Exceptional Value under
"Records the platform refused" and called them invalid. They are valid, and the page now counts and explains them as
records that state an absence.

**One condition indicator per definition.** Studies shared a condition component wherever the name matched, though the
questions and code lists behind it differ. BRFSS asks about COPD, emphysema or chronic bronchitis in one question; NHANES
asks about each apart; CMS's flag adds bronchiectasis. An indicator is now shared only where the sources ask the same thing.

- **Shared:** asthma, heart attack and stroke (NHANES, BRFSS) and diabetes (BRFSS, CMS). The condition basis is still
  shared by all three.
- **Now apart, 12 new components:** arthritis, coronary heart disease, COPD and cancer each have one component per study;
  heart failure, stroke or transient ischemic attack, depression or bipolar disorder, and chronic kidney disease are CMS's own.
- **The SNOMED CT subjects say what each covers,** so a question about COPD can still reach all three studies by concept.
- **Skin Cancer is Skin Cancer Other Than Melanoma,** as BRFSS asks it; melanoma is asked with the other cancers.
- **Diabetes only during pregnancy is no longer a Yes on the shared indicator:** CMS's codes leave it out. A new component,
  Diabetes Status (DIABETE4), keeps the agency's own answer, with pre-diabetes.
- The basis says that a claims flag is about one year and a survey answer about a lifetime.
- A test holds each generator to the definitions in `build/author.py`.

The generators, the queries and the entity graph name the published components.

**The seven applications are generated again** by SDCStudio 4.37.17 from the published models.

**Fixes:**

- **Query 4, the console's conditions question and the entity graph left out records that state an absence.** Their
  identifiers start `i-ev-`, and the address built from them kept the `ev-`. In 4.6.1's records that was 1,659 BRFSS and
  608 NHANES participants. Every such record is counted and drawn now.
- **Saving a record from a data-entry form failed.** The image installed a redis client older than its task queue accepts.
  redis is 6.4.0 and celery 5.7.0.
- **A form with an answer chosen from a list could not be saved,** and the BRFSS and NHANES Participant forms sent more
  values than Django accepts by default. Both save; all seven forms were filled and saved.
- **The sign-in the person-level applications ask for led to a page that does not exist.** It is the admin's sign-in page.
- The walk-through said BRFSS asked about high blood pressure. The 2022 questionnaire did not.

## 4.5.1 (2026-12-24)

**The graph files carry the models' concept links.** SDCStudio up to 4.37.3 left the SKOS links out of a model's `.ttl`,
`.rdf` and `.gql`, and wrote them as text in the `.jsonld`. SDCStudio 4.37.5 rebuilt those four files for the published
models, and the seven models' are replaced here, in the app and in `sdcstudio_downloads/models/`. The schemas, templates and records are unchanged. Some enumeration
value IRIs are corrected (`%2520` is now `%20`).

- **New query 7, Smoked 100 Cigarettes by Concept:** NHANES and BRFSS each ask the question in a component of their own.
  The query names only the LOINC term both link to (63581-3).
- **Fix: queries 4, 5 and 6 and the entity graph named components that 4.5.0 had revised.** Query 4 returned no rows,
  query 5 left out NHANES drug names and ICD-10-CM reasons, query 6 left out race and ethnicity, and the entity graph
  did not draw eight shared components. Each now names the current component.
- **A test holds the queries and the entity graph to the models:** every component they name must be in one of the
  seven schemas, and the graph files must carry every SKOS link their schema has.
- The enrichment client keeps SDCStudio's refusal text, and says the key it needs is a build key.

A store that is already loaded keeps the old links until the model files are loaded again.

## 4.5.0 (2026-12-08)

**Every value can be stated absent.** SDCStudio 4.24.0 publishes a value so that an Exceptional Value can stand in
its place; 4.3.0 revised the answers that can be refused or not known, and this release revises every other component
the demo's seven models compose that the current publisher writes differently: 202 components, the 83 clusters above
them, one audit and all seven models (293 revisions), published by SDCStudio 4.30.15's `revise_models` in publish
order. The previous versions stay published and resolvable, retired with the reason naming their revision.
`models-4.5.0.json` records every model and the one it revises.

- **BRFSS Respondent 4.5.0** (`evrcleb8cgcwvt6x4hc1s769`), **CMS Beneficiary 4.5.0** (`h5bxv1zp7498lkpe7l0n43dk`),
  **CMS Inpatient Claim 4.5.0** (`hsf1h3w6ltspa1u75zxiyqpk`), **CMS Outpatient Claim 4.5.0**
  (`zr1ocetljznrrn8cmc06t96g`), **CMS Prescription Drug Event 4.5.0** (`ivxef4mw9zbocfvguzj3j7rw`), **NHANES Medication
  4.5.0** (`d2gn54secwgfuc02zjecjags`) and **NHANES Participant 4.5.0** (`iaffblv1bi8vnevlw001yxln`).
- The seven packages and apps are rebuilt; each app takes its regenerated model, field mapping, wizard settings and
  instance skeleton, and keeps the demo's loader and RDF extraction, so the saved SPARQL queries read the same shapes.
  The queries, the entity graph and the generators name the new components.
- The engine test now asserts that a record stating an absence in place of a required value is valid; before 4.5.0
  that was its one expected error. It also runs again: it had looked models up by titles 4.3.x no longer carried.

**The record counts say 84,486 everywhere.** 4.3.0 added 134 NHANES Medication records (a medicine whose name is
unknown, refused or not known is a record with an Exceptional Value), but the README's load table and dashboard
caption, the Makefile, the two guides and the SPARQL README still said 84,352. The README's "Check it worked" table
now shows the console's own third figure, Refused (0), in place of "Records stating an absence: 0", and says how
many records carry an Exceptional Value: 3,118 records, 4,812 values. The CMS sample carries 55,798 claims and events.
Nothing generated or loaded changes.

## 4.3.1 (2026-10-27)

**No exact-match claim on a compound concept.** NIH describes most data elements with a compound concept: "State" is
Address + State + Code, and only the whole means the element. The NIH CDE library had claimed each compound's first
part as an exact match ("Are you pregnant now?" as exactly Person); its R-2026-10-27 round writes every part as what
the element is about (`dcterms:subject`) and claims no match. Found by a code audit of every component library on 27
October 2026, which found no code missing from its terminology and no answer bound to a wrong code outside the demo.

- The demo composes four of those answers (pregnancy, insurance category, educational attainment, race and ethnicity)
  in the NHANES, BRFSS and CMS demographics, so those clusters and the six above them are revisions, and three models
  are revisions of theirs: **NHANES Participant 4.3.1** (`fafj69kdii37997sy7dpsz13`), **BRFSS Respondent 4.3.1**
  (`avde43dotjjt10duhuvs4mo2`) and **CMS Beneficiary 4.3.1** (`z5cw245lvxw7atrbgqukyvbh`). `models-4.3.1.json`.
- The answers and their Exceptional Values are unchanged; the records are regenerated on the new models (84,486 in
  all) and a sample validates against each published schema.

## 4.3.0 (2026-10-27)

**A refused or unknown answer is an Exceptional Value, not a gap.** NHANES and BRFSS code a refusal and a don't-know
with 7s and 9s, the opposite way round from each other; 4.2.x left both out and counted them. 4.3.0 carries each as
the Exceptional Value it names, ASKR (Asked and Refused) or ASKU (Asked but Unknown), in place of the answer, by each
survey's own codebook ([SOURCE-ERRATA.md](SOURCE-ERRATA.md)). The medication file's 55555, 77777 and 99999 are UNK,
ASKR and ASKU.

- **Published so an Exceptional Value can stand in place of a value.** SDCStudio published every value as required
  before 4.24, so a refused answer had no valid form. Every answer that can be refused or not known is a revision
  published under SDCStudio 4.24 (92 here; 4 in the NIH CDE library and 3 in the FHIR library), and four models are
  revisions of theirs: **NHANES Participant 4.3.0** (`drjvqb171q9pqwcdq6nxxrr4`), **BRFSS Respondent 4.3.0**
  (`zmlfrxyorqbb1e2id0cwhjyy`), **NHANES Medication 4.3.0** (`plc9gto1kzy244g1r2op257f`) and **CMS Beneficiary 4.3.0**
  (`n7y449kzry6ax839d9g3oecd`). `models-4.3.0.json` records every model.
- **NHANES's prevention reason codes are their own code system.** `I21.P` (prevent heart attack) is not ICD-10-CM;
  it is carried as NHANES's code with its description, never as ICD-10-CM (SOURCE-ERRATA.md states the
  non-conformance). The days taken has the range NHANES documents, 1 to 21,900 (E-2026-10-04).
- **134 more medication records** (84,486 in all): a medicine whose name is unknown, refused or not known is a record
  now, with an Exceptional Value for the name.
- The four apps and packages are rebuilt and the records regenerated; a sample weighted to records with an
  Exceptional Value validates against each published schema. The previous models stay published and resolvable,
  retired with the reason naming their revision.

## 4.2.4 (2026-10-26)

**The value bindings name what they say.** In 24 records, a value or a component was bound to a code that names
something else in its terminology ("Underweight" to NCIt Multimedia, every level of the difficulty scale to Unknown, two
pregnancy answers to one code). Each now carries a code looked up in its terminology, or the agency's codebook where no
concept says exactly what the value says: [SOURCE-ERRATA.md](SOURCE-ERRATA.md), E-2026-10-03.

- The 24 records and the 14 clusters above them are revisions of their published versions, and three models are
  revisions of theirs: **NHANES Participant 4.2.4** (`tp5pg0u4dasqarie0b3ujn2u`), **BRFSS Respondent 4.2.4**
  (`j6wmvhr46irxht2ls90nry8k`) and **CMS Beneficiary 4.2.4** (`vj0hr75146j0pbedvc0iaqrz`). `models-4.2.4.json` records
  every model.
- The two demographics clusters compose the NIH CDE library's corrected Current Educational Attainment
  (`yqqm7og0x00fbmazzm00s86e`, its E-2026-10-02: NIH's export carries the Windows-1252 apostrophe as the control
  character U+0092 in "Bachelor's Degree" and two other values). The demo's records leave that element out, so no record
  carried the character; the schemas did.
- `build/verify_codes.py` looks up every code the records name and keeps each terminology's name for it in
  `build/verified-codes.json`; `build/tests/test_bindings.py` refuses a code nobody looked up, two values of one list
  bound to one concept, and a value bound to Unknown that is not an unknown.
- The three models' packages, applications and generated records are rebuilt (9,254, 5,000 and 1,000 records). The
  other four models and their records are as in 4.2.3.
- The previous versions of the three models stay published and resolvable, retired with the reason naming their
  revision.

## 4.2.3 (2026-10-25)

**The pregnancy answers carry the right codes.** The NIH CDE "Are you pregnant now?" (`LiUWCWluP`) that the NHANES
Participant and BRFSS Respondent models compose bound each answer to the next value's LOINC code (Yes to LA26683-5,
Not pregnant), as NIH's own record does. The NIH CDE library published the correction (`zmpqfc6tb0o2hgu8qs6lj8tp`,
E-2026-10-01), and this release moves the two models onto it: see [SOURCE-ERRATA.md](SOURCE-ERRATA.md).

- Six clusters are revisions of their published versions (NHANES Demographics, NHANES Participant, NHANES Participant
  Governed Record and the three BRFSS clusters), and the two models are revisions of theirs, published as **NHANES
  Participant 4.2.3** (`eehpfapwgvxtzdrofgstdcfs`, revising `xy8upneajsb8vdcmnve01g6g`) and **BRFSS Respondent 4.2.3**
  (`w9ozx00idgs5k8tw4359skvn`, revising `iymux9kjv8ndbkoi36xzx17i`). A model's title is unique in its project, retired
  models included, so a revision carries the release that first ships it. `models-4.2.3.json` records every model.
- The two models' packages, applications and generated records are rebuilt (9,254 and 5,000 records; 1,110 and 870
  answer the question). Nothing else changes: the other five models and their records are as in 4.2.2.
- The 4.2.0 models stay published and resolvable, retired with the reason naming their revision.
- `build/author.py` and `build/make_review.py` keep the review decisions already marked when they regenerate (they had
  blanked them); a record whose content changed is reviewed again.
- [SOURCE-ERRATA.md](SOURCE-ERRATA.md) documents the NIH error and NHANES's reason-code conventions.

## 4.2.2 (2026-10-25)

Rebuilt with pip 26.2.2 pinned by hash in CI and the release job (the eMudhra/emSign CA compromise: pip before 26.2.2 trusts the compromised root through its vendored certifi). This release also carries the models' schemas with their units enumerated (the 2026-09-28 entry below), which had not been released.

## 2026-09-28: the models' schemas now enumerate their units

- SDCStudio issue #707 (fixed in PR #708): Units components were published without their enumeration, so every quantity in the seven models validated any string as a unit. The 14 Units the seven active models compose were republished on production and the seven packages rebuilt; `app/sdc4/mediafiles/dmlib/` carries the rebuilt XSD and template of each. Model identifiers did not change.
- The 84,352 generated records are unaffected: the survey weights and the income ratio carry the unit `1`, which is exactly what the FAIR `units-sample-weight` record enumerates; a 2,100-record sample across the seven apps found no unit outside its enumeration. The engine test now takes its unit from the schema's enumeration instead of a placeholder.
- Every receipt issued for these models before 2026-09-28 names a schema hash the served schema no longer reproduces.

All notable changes to the FAIR Data Demo. Version numbers follow the SDC4 release line the models are published on.

## 4.2.1 (2026-09-27)

- The compose project is named `fair`. Compose names a project after its directory, every generated stack lives in a directory called `sdc4`, and two stacks on one machine reconciled each other's containers away. `.env.example` carries the ports the README states (15433, 17300, 18081, 16380, 19444, 18100).

## 4.2.0 (2026-09-26)

The second build. The three studies now share their components, and the cross-study queries return rows from a loaded store.

### Models

- Seven data models replace the first build's eight, each composed from the published component libraries by identifier slot: Default (person demographics, gender, birth date, money), NIH CDE (race and ethnicity, age, education, marital status, income, insurance, employment, pregnancy), FHIR (blood pressure, vital signs, laboratory result, condition, medication order, encounter, hospitalization, insurance coverage, patient), ProvGov (activity, agent, audit event, system audit). NHANES Participant (`xy8upneajsb8vdcmnve01g6g`), NHANES Medication (`epbdfmvxc3gbh5f66hhb3o2m`), BRFSS Respondent (`iymux9kjv8ndbkoi36xzx17i`), CMS Beneficiary (`fnv3zi2btk3s0sfodjsc25eb`), CMS Inpatient Claim (`ji1eccop92mlmikwq5gwp7cr`), CMS Outpatient Claim (`mllwhe842wtnim4ms48qonio`), CMS Prescription Drug Event (`nvemvhvdkctdlm9alwwgcay7`); each records the first-build model it revises in `models-4.2.0.json`.
- 266 component records authored in this project (`build/author.py`, reviewed in `review/fair.csv`): what the studies share and no library holds (smoking status on LOINC 72166-2, twenty-one chronic-condition indicators each with a SNOMED CT subject, a condition basis component, general health, veteran status), what one study alone needs (survey identifiers, weights, PSU and stratum with the agency's definition, ICD-9-CM, HCPCS and NDC coded values, the agencies' own codes beside every harmonized value), and fourteen Units records.
- The first build's 976 components and eight models remain published and are retired with a reason naming the successor slot, or the reason the column was not carried forward.
- Every record carries the governance envelope of CordovaOS 4.4.0: the ProvGov activity (used entity: the federal file by URL and release), agent, audit event, and the FAIR Pipeline Audit naming the system and the source file. No model binds a workflow.

### Data

- One generator per model in `datagen/`, on the template engine of CordovaOS 4.4.0 (label paths, no element identifiers; tuple paths for labels carrying a slash; labels the scaffold cut at an apostrophe repaired from the schema). NHANES joins its files on SEQN into one participant record; medications are one record per row naming a medicine. Refused and don't-know answers are left out and counted per variable.
- `make demo` = every NHANES row, a seeded 5,000 BRFSS respondents, a seeded 1,000 CMS beneficiaries with all their claims and events: 84,352 records, generated in about three minutes. `make demo-full` = every row (about 7 million).

### Stack

- The CordovaOS 4.4.0 skeleton (settings, compose, batch loader, console, demo pages, entity graph) with the seven generated applications merged in verbatim. Ports 18100 (web), 17300 (GraphDB), 18081 (Keycloak), 15433 (PostgreSQL), 16380 (Redis), 19444 (SirixDB). The Keycloak realm SirixDB needs is tracked.
- Six cross-study SPARQL queries rewritten against the RDF the applications emit and run before release; a six-beat walk-through; the console's cross-study page (the shared-component audit and the chronic-condition question, each with its query printed); the entity graph draws a shared component as a node the records of different studies meet at.

### Findings recorded

- Medications do not join across studies (NHANES name and identifier, CMS NDC, no RxNorm in either source).
- Education and income are not harmonized (the NIH CDE lists do not nest with the agencies' bands).
- BRFSS 2022 did not ask blood pressure or cholesterol history.
- The CMS claims are coded as recorded (ICD-9-CM, HCPCS); 244 inpatient procedure slots in the sample carry diagnosis-shaped codes and are left out.

## 4.0.0 (2026-03)

The first build: the SDC_Agents pipeline over NHANES 2017-2018, BRFSS 2022 and CMS DE-SynPUF (introspect, discover, enrich, assemble by API). 976 components and eight models published; the studies shared none of them, because the agencies' metadata was too thin for the agents to match concepts across studies. The README of 2026-07-25 recorded that and kept the six queries as a specification. The enrichment code stays in `scripts/enrichment/` as the record of what the first pass took.
