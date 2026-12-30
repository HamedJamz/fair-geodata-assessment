import csv
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from fairgeo.indicators import INDICATORS, assess, identifier_schemes, scores  # noqa: E402
from fairgeo.stats import wilson_interval  # noqa: E402

RICH = {
    "doi": "10.1234/example", "state": "findable", "url": "https://example.org/ds/1",
    "contentUrl": ["https://example.org/ds/1/data.nc"], "sizes": ["12 MB"], "formats": ["application/x-netcdf"],
    "schemaVersion": "http://datacite.org/schema/kernel-4",
    "descriptions": [{"description": "x" * 150, "descriptionType": "Abstract"},
                     {"description": "processing steps", "descriptionType": "Methods"}],
    "subjects": [{"subject": "sea level", "subjectScheme": "GCMD", "valueUri": "https://gcmd.example/1"}],
    "creators": [{"name": "A, B", "nameIdentifiers": [{"nameIdentifier": "https://orcid.org/0000-0000-0000-0000"}],
                  "affiliation": [{"name": "Uni", "affiliationIdentifier": "https://ror.org/00x"}]}],
    "geoLocations": [{"geoLocationPlace": "Baltic Sea"}],
    "dates": [{"date": "2019/2021", "dateType": "Collected"}],
    "relatedIdentifiers": [{"relatedIdentifier": "10.1/x", "relationType": "IsSupplementTo"}],
    "rightsList": [{"rights": "CC BY 4.0", "rightsUri": "https://creativecommons.org/licenses/by/4.0/legalcode",
                    "rightsIdentifier": "cc-by-4.0"}],
    "fundingReferences": [{"funderName": "DFG"}],
}


def test_rich_record_passes_everything():
    ind = assess(RICH)
    assert set(ind) == set(INDICATORS) and all(ind.values())
    assert scores(ind)["score_FAIR"] == 100.0


def test_empty_record_fails_everything():
    ind = assess({})
    assert not any(ind.values()) and scores(ind)["score_FAIR"] == 0.0


def test_non_open_license_and_old_string_affiliation():
    rec = dict(RICH, rightsList=[{"rights": "CC BY-NC 4.0", "rightsIdentifier": "cc-by-nc-4.0"}],
               creators=[{"name": "A", "affiliation": ["Uni"], "nameIdentifiers": []}])
    ind = assess(rec)
    assert ind["R1_license"] == 1 and ind["R1_license_machine"] == 1 and ind["R1_license_open"] == 0
    assert ind["I3_affiliation_pid"] == 0 and ind["F2_creator_pid"] == 0


# ---------------------------------------------------------------- identifier schemes
def test_identifier_schemes_distinguish_orcid_and_ror_from_other_schemes():
    assert identifier_schemes(RICH) == {"creator_orcid": 1, "affiliation_ror": 1}
    other = {"creators": [{"nameIdentifiers": [{"nameIdentifier": "https://ror.org/04d77de73",
                                                "nameIdentifierScheme": "ROR"}],
                           "affiliation": [{"affiliationIdentifier": "http://www.isni.org/isni/1",
                                            "affiliationIdentifierScheme": "ISNI"}]}]}
    ind = assess(other)
    assert ind["F2_creator_pid"] == 1 and ind["I3_affiliation_pid"] == 1
    assert identifier_schemes(other) == {"creator_orcid": 0, "affiliation_ror": 0}


# ---------------------------------------------------------------- statistics
def test_wilson_interval():
    lo, hi = wilson_interval(25, 50)
    assert abs(lo - 36.6) < 0.1 and abs(hi - 63.4) < 0.1
    assert wilson_interval(0, 50)[0] == 0 and wilson_interval(0, 50)[1] > 5
    assert wilson_interval(50, 50)[1] == 100


# ---------------------------------------------------------------- snapshot and results
def snapshot():
    for row in csv.DictReader((ROOT / "data" / "sample_dois.csv").open(encoding="utf-8")):
        yield row["client_id"], row["doi"].lower()


def test_snapshot_holds_exactly_the_frozen_sample():
    frozen = sorted(snapshot())
    raw = sorted((f.name[len("datacite_"):-len(".json")], r["attributes"]["doi"].lower())
                 for f in (ROOT / "data" / "raw").glob("datacite_*.json")
                 for r in json.loads(f.read_text(encoding="utf-8")))
    assert len(frozen) == 300 and raw == frozen


def test_published_table_follows_from_the_snapshot():
    table = {r["doi"].lower(): r for r in csv.DictReader(
        (ROOT / "results" / "fair_assessment_table.csv").open(encoding="utf-8"))}
    for f in (ROOT / "data" / "raw").glob("datacite_*.json"):
        for r in json.loads(f.read_text(encoding="utf-8")):
            a = r["attributes"]
            for k, v in {**assess(a), **identifier_schemes(a)}.items():
                assert int(table[a["doi"].lower()][k]) == v, (a["doi"], k)


def test_refetch_reports_changes_and_never_touches_the_snapshot(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("harvest", ROOT / "scripts" / "01_harvest_datacite.py")
    harvest = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(harvest)
    before = {f: f.read_bytes() for f in [*(ROOT / "data" / "raw").glob("*.json"), ROOT / "data" / "sample_dois.csv"]}
    records = json.loads((ROOT / "data" / "raw" / "datacite_tib.bgr.json").read_text(encoding="utf-8"))
    by_doi = {r["attributes"]["doi"].lower(): r for r in records}
    dois = list(by_doi)[:3]
    changed = json.loads(json.dumps(by_doi[dois[1]]))
    changed["attributes"]["state"] = "registered"
    answers = {dois[0]: by_doi[dois[0]], dois[1]: changed}
    monkeypatch.setattr(harvest, "REFETCH", tmp_path)
    monkeypatch.setattr(harvest, "get", lambda s, url, params=None: (
        {"data": answers[url.split("/dois/")[1]]} if url.split("/dois/")[1] in answers else None))
    harvest.refetch(None, "https://api", {"tib.bgr": dois})
    rows = list(csv.DictReader((tmp_path / "changes.csv").open(encoding="utf-8")))
    assert [(r["doi"], r["change"]) for r in rows] == [(dois[1], "F1_doi_findable: 1 -> 0"), (dois[2], "not found")]
    assert all(f.read_bytes() == b for f, b in before.items())
