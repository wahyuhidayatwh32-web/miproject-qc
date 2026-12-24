import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from miproject_qc import diff_projects, summarize

BASE = {
    "format": 34,
    "created_in": "2.0.2",
    "timelines": [
        {"id": "c1", "type": "char", "model_part_name": "root",
         "keyframes": {"0": {"ROT_Z": 0}}},
        {"id": "b1", "type": "bodypart", "model_part_name": "body",
         "parent": "c1", "keyframes": {}},
        {"id": "h1", "type": "bodypart", "model_part_name": "head",
         "parent": "b1", "keyframes": {}},
    ],
}


def test_single_value_change_is_exactly_one_change():
    edited = copy.deepcopy(BASE)
    edited["timelines"][2]["keyframes"] = {"0": {"ROT_Z": 10}}
    changes = diff_projects(BASE, edited)
    assert changes == ["root > body > head f0: keyframe added {'ROT_Z': 10}"]


def test_reordered_timelines_are_not_changes():
    reordered = copy.deepcopy(BASE)
    reordered["timelines"] = list(reversed(reordered["timelines"]))
    assert diff_projects(BASE, reordered) == []


def test_summary_lists_timelines():
    text = summarize(BASE)
    assert "timelines: 3" in text
    assert "root > body > head" in text
