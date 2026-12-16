"""The Start here walkthrough: plain names cover every rule and the page renders."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "dashboard"))

from story import CHECKS, PLAIN, SCENES, story_html  # noqa: E402

from rules.registry import RULES


def test_every_rule_has_a_plain_name():
    assert set(PLAIN) == set(RULES)


def test_scenes_are_consistent():
    for sc in SCENES:
        if sc["fail"] is None:
            assert sc["risk"] == 0
        else:
            assert 0 <= sc["fail"] < len(CHECKS)
            assert sc["stamp"] and sc["why"] and 0 < sc["risk"] <= sc["total"]


def test_story_html_embeds_grace_and_data():
    html = story_html({"bills": "13,875", "problems": "2,307", "at_risk": "$24.64M"})
    assert "__GRACE__" not in html and "__DATA__" not in html
    assert "data:image/webp;base64," in html
    data = json.loads(html.split("const D = ", 1)[1].split(";\n", 1)[0])
    assert data["stats"]["bills"] == "13,875" and len(data["scenes"]) == len(SCENES)
