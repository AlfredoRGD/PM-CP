"""REQ-SIM-017: the recorder replaces names and identifiers in a recorded response so that none
of the original values remains, and the same original always gets the same placeholder."""

import json
from pathlib import Path
from typing import Any

from tools.record import anonymize, anonymize_file

SAMPLE = Path(__file__).parent / "samples" / "recorded_work_item.json"
SAMPLE_REVISION = 7

ORIGINAL_VALUES = [
    "Lucía Gómez Herrero",
    "Tomás Villaverde Ibarra",
    "lucia.gomez@norteaereo-demo.com",
    "tomas.villaverde@norteaereo-demo.com",
    "3f2b8c1e-6a47-4d0b-9b1e-5c7a2d9e4f10",
    "a91d77c4-02be-4e35-8f6a-1b3c5d7e9f20",
    "aad.OTk3MTIzNDUtZGVtby1sdWNpYQ",
    "norteaereo-pmo",
    "norteaereo-demo",
]


def load_sample() -> Any:
    return json.loads(SAMPLE.read_text(encoding="utf-8"))


def test_REQ_SIM_017_no_original_value_remains_anywhere_in_the_output() -> None:
    output = json.dumps(anonymize(load_sample()), ensure_ascii=False)
    for original in ORIGINAL_VALUES:
        assert original not in output, original


def test_REQ_SIM_017_same_original_gets_the_same_placeholder() -> None:
    result = anonymize(load_sample())
    fields = result["fields"]
    assigned = fields["System.AssignedTo"]
    assert assigned["displayName"] in fields["System.History"]
    assert fields["System.CreatedBy"]["displayName"] in fields["System.History"]
    assert result["_links"]["html"]["href"].count(fields["System.CreatedBy"]["id"]) == 1
    assert assigned["displayName"] != fields["System.CreatedBy"]["displayName"]


def test_REQ_SIM_017_placeholders_are_stable_across_runs() -> None:
    assert anonymize(load_sample()) == anonymize(load_sample())


def test_REQ_SIM_017_values_that_are_not_names_or_identifiers_are_kept() -> None:
    result = anonymize(load_sample())
    assert result["fields"]["System.State"] == "Active"
    assert result["fields"]["System.Title"] == "Revisar tarifas del tramo MAD-LIS"
    assert result["rev"] == SAMPLE_REVISION


def test_REQ_SIM_017_anonymize_file_writes_the_anonymized_recording(tmp_path: Path) -> None:
    target = tmp_path / "recording.json"
    anonymize_file(SAMPLE, target)
    written = target.read_text(encoding="utf-8")
    for original in ORIGINAL_VALUES:
        assert original not in written, original
    assert json.loads(written)["fields"]["System.State"] == "Active"
