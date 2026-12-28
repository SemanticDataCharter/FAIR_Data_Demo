"""One condition indicator per definition: what the generators write is what build/author.py says each source asks."""
import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUNDLE = {r["tiny_id"]: r for r in json.loads((ROOT / "build" / "bundle.json").read_text())}


def literal(path: str, name: str, **names):
    """The value a module assigns to ``name``, read without importing it (a generator needs the published models)."""
    for node in ast.parse((ROOT / path).read_text()).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == name:
            for n in ast.walk(node.value):
                for field, value in ast.iter_fields(n):
                    if isinstance(value, list):
                        setattr(n, field, [ast.Constant(names[v.id]) if isinstance(v, ast.Name) else v for v in value])
            return ast.literal_eval(node.value)
    raise AssertionError((path, name))


CONDITIONS = literal("build/author.py", "CONDITIONS")
SAYS = {study: {row[col]: row[0] for row in CONDITIONS.values() if row[col]} for study, col in (("nhanes", 2), ("brfss", 3), ("cms", 4))}
#: The 2022 BRFSS core file does not carry these two.
NOT_IN_2022 = {"BPHIGH6", "TOLDHI3"}


def test_each_generator_writes_a_variable_to_the_indicator_that_covers_it():
    assert literal("datagen/nhanes.py", "CONDITIONS") == SAYS["nhanes"]
    brfss = {var: label for var, label, _ in literal("datagen/brfss_respondent.py", "CONDITIONS", YESNO="yes/no", DIABETE4="diabetes")}
    assert brfss == {v: label for v, label in SAYS["brfss"].items() if v not in NOT_IN_2022}
    assert literal("datagen/cms_beneficiary.py", "CONDITIONS") == {v: f"Condition: {label}" for v, label in SAYS["cms"].items()}


def test_studies_share_an_indicator_only_where_they_ask_the_same_thing():
    shared = {key: tuple(s for s, col in (("NHANES", 2), ("BRFSS", 3), ("CMS", 4)) if row[col]) for key, row in CONDITIONS.items()}
    assert {k: v for k, v in shared.items() if len(v) > 1} == {
        "asthma": ("NHANES", "BRFSS"), "heart-attack": ("NHANES", "BRFSS"), "stroke": ("NHANES", "BRFSS"), "diabetes": ("BRFSS", "CMS")}


def test_every_indicator_is_in_the_shared_cluster():
    assert BUNDLE["chronic-condition-indicators"]["members"] == ["condition-indicator-basis"] + [f"condition-{k}" for k in CONDITIONS]


def test_brfss_diabetes_keeps_the_agencys_own_answer():
    """The shared indicator is diabetes outside pregnancy; what BRFSS recorded is not lost by the mapping."""
    shared, own = literal("datagen/brfss_respondent.py", "DIABETE4"), literal("datagen/brfss_respondent.py", "DIABETE4_STATUS")
    assert shared == {"1": "Yes", "2": "No", "3": "No", "4": "No"}
    assert list(own.values()) == [e["value"] for e in BUNDLE["brfss-diabetes-status"]["enumeration"]]
