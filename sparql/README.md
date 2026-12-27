# Cross-study SPARQL queries

Seven queries against the knowledge graph the seven applications project, one named graph per
record (84,486 graphs in the `make demo` set; 33 million triples measured before 4.3.0 added 134 records). Queries 1 to 6 anchor on
published components by `ct_id`, and the join across studies is the component itself, composed by every
study model that measures the concept. Query 7 joins two different components by the LOINC term both link to.

| # | File | What it shows | Studies |
|---|------|---------------|---------|
| 1 | `01_shared_component_audit.rq` | Every component that records of more than one model carry, with the models and records that carry it | NHANES, BRFSS, CMS |
| 2 | `02_smoking_status_by_study.rq` | Smoking status (one component, LOINC 72166-2 answers) by study | NHANES, BRFSS |
| 3 | `03_blood_pressure_by_study.rq` | The FHIR systolic, diastolic and heart rate components by study, with ranges | NHANES, BRFSS |
| 4 | `04_chronic_conditions_by_study_and_basis.rq` | Thirty-three condition indicators by study and by the basis each study established them on | NHANES, BRFSS, CMS |
| 5 | `05_medication_coding_by_study.rq` | How NHANES and CMS code a medication, and why those two do not join | NHANES, CMS |
| 6 | `06_demographics_side_by_side.rq` | Gender and race/ethnicity, harmonized on the Default and NIH CDE components, by study | NHANES, BRFSS, CMS |
| 7 | `07_smoked_100_cigarettes_by_concept.rq` | Two components the studies do not share, joined by the LOINC term both link to (63581-3) | NHANES, BRFSS |

## What each returned (release 4.2.0, the `make demo` set, GraphDB with a 4GB heap, idle)

| # | Rows | Time | What the rows say |
|---|---|---|---|
| 1 | 38 | 78 s | 20 components carried by more than one study, 8 by all three (gender, race/ethnicity, the condition basis, and the stroke, cancer, COPD, arthritis and coronary heart disease indicators); 18 more shared between one study's own models (the CMS claim fields, the beneficiary and participant identifiers) |
| 2 | 9 | 2 s | NHANES 3,497 never / 1,338 former / 805 every-day / 216 some-day smokers; BRFSS 2,805 / 1,227 / 401 / 162, plus 6 "current status unknown"; one answer list, two questionnaires |
| 3 | 3 | 7 s | NHANES only: systolic 6,714 readings, mean 121.8 mmHg (72 to 238); diastolic mean 69.3; heart rate mean 73.7. BRFSS returns no row: the 2022 core did not ask |
| 4 | 35 | 23 s | Every condition, study and basis: for example arthritis is "told by a professional" in 1,695 of 5,552 NHANES and 1,623 of 4,961 BRFSS records and "found in claims" in 138 of 1,000 CMS beneficiaries; diabetes 776 of 4,988 BRFSS, 368 of 1,000 CMS |
| 5 | 5 | 68 s | NHANES: 14,300 generic drug names (666 distinct) and 13,760 ICD-10-CM reasons; CMS: 47,280 NDC codes (40,377 distinct) on the events, ICD-9-CM diagnoses on the claims. Three code systems, no shared product component |
| 6 | 18 | 4 s | Gender and race/ethnicity by study on the same two components: NHANES 4,697 female / 4,557 male; BRFSS 2,642 / 2,358; CMS 549 / 451 |

### Measured again after 4.5.0

Queries 2 to 7 were run again on the 4.5.0 records (24 December 2026), with the models' rebuilt graph files and a store
that held only the components these queries name. Queries 2, 3, 4 and 6 returned the rows above. Query 5 returned the
same five rows, with an ICD-10-CM reason on 13,195 NHANES medication records. Query 7 is new:

| # | Rows | Time | What the rows say |
|---|---|---|---|
| 7 | 4 | 2 s | "Smoked at least 100 cigarettes": NHANES 2,359 yes and 3,497 no, BRFSS 1,796 yes and 2,805 no. Each study has its own component; both link to LOINC 63581-3 as a close match |

## The RDF shape, and the one rule for writing a fast query

A field reifier `?r` carries `rdfs:label`, `sdc4:inInstance`, `sdc4:inDataModel`, `sdc4:inCluster` and
`rdf:reifies <<sdc4:mc-<ct_id> ?predicate ?value>>`; the model carries `dc:title`. The reifier's own IRI
is `https://semanticdatacharter.com/ns/dm/v_<component ct_id>_<instance id>`.

**Bind the component.** A triple term with the component unbound (`rdf:reifies <<?mc ?p ?v>>` with
nothing else fixing `?mc`) makes the store scan every reifier; the same query with the component
named (`<<sdc4:mc-ux0ja75r42wwxr0zaa7f821t ?p ?v>>`, or a `VALUES ?mc` list placed before the
pattern) answers in a fraction of a second. When the component is not known in advance, read it
from the reifier's IRI (`STRBEFORE(STRAFTER(STR(?r), "/dm/v_"), "_")`, as query 1 does) or address
the reifier directly by building that IRI from the component and the record (as query 4 does for
the basis, and as the demo's entity graph does).

Run them from the demo's explorer (`/demo/explorer/`), which draws every result's records and the
shared components between them, or directly:

```bash
curl -s -u admin:admin123 -H "Accept: text/csv" --data-urlencode "query@sparql/01_shared_component_audit.rq" http://localhost:17300/repositories/sdc4_rdf
```
