"""REQ-SIM-018: the fidelity check reports every difference between a recorded response and the
simulator's answer to the same request, each with its JSON path."""

import json
from pathlib import Path

from tools.contract_check import Difference, compare, compare_files

SAMPLES = Path(__file__).parent / "samples"
SAMPLE_DIFFERENCES = 10


def test_REQ_SIM_018_identical_responses_have_no_differences() -> None:
    assert compare({"a": [1, {"b": "x"}]}, {"a": [1, {"b": "x"}]}) == []


def test_REQ_SIM_018_reports_value_type_missing_and_extra_with_their_paths() -> None:
    recorded = {"rev": 7, "state": "Active", "count": 1, "tags": ["a", "b"], "gone": True}
    simulated = {"rev": 8, "state": "Active", "count": "1", "tags": ["a"], "new": 0}
    assert compare(recorded, simulated) == [
        Difference("$.count", "type", 1, "1"),
        Difference("$.gone", "missing", True, None),
        Difference("$.new", "extra", None, 0),
        Difference("$.rev", "value", 7, 8),
        Difference("$.tags[1]", "missing", "b", None),
    ]


def test_REQ_SIM_018_paths_quote_keys_that_are_not_plain_identifiers() -> None:
    differences = compare({"fields": {"System.State": "A"}}, {"fields": {"System.State": "B"}})
    assert [d.path for d in differences] == ['$.fields["System.State"]']


def test_REQ_SIM_018_bool_and_int_are_different_types() -> None:
    assert [d.kind for d in compare({"x": True}, {"x": 1})] == ["type"]


def test_REQ_SIM_018_sample_recording_against_sample_simulator_answer() -> None:
    differences = compare_files(
        SAMPLES / "recorded_work_item.json", SAMPLES / "simulator_work_item.json"
    )
    by_path = {d.path: d.kind for d in differences}
    assert by_path['$.fields["System.State"]'] == "value"
    assert by_path['$.fields["System.CreatedBy"]'] == "missing"
    assert by_path['$.fields["System.Tags"]'] == "extra"
    assert by_path['$.fields["System.AssignedTo"].descriptor'] == "missing"
    assert by_path["$.url"] == "value"
    assert by_path["$._links"] == "missing"
    assert '$.fields["System.Title"]' not in by_path
    assert len(differences) == SAMPLE_DIFFERENCES


def test_REQ_SIM_018_compare_files_accepts_a_dict_as_the_simulator_answer(
    tmp_path: Path,
) -> None:
    recording = tmp_path / "r.json"
    recording.write_text(json.dumps({"a": 1}), encoding="utf-8")
    assert compare_files(recording, {"a": 2}) == [Difference("$.a", "value", 1, 2)]
