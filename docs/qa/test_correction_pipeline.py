import sys
import unittest
import copy
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import apply_corrections as cp


class CorrectionPipelineTests(unittest.TestCase):
    def setUp(self):
        self.tree = ET.ElementTree(ET.fromstring(
            '<annotations><image name="d19_001.jpg"><box label="car" xtl="10" ytl="10" xbr="30" ybr="30" /></image></annotations>'))

    def test_add_box_and_min_height_validation(self):
        entry = {"image_id": "d19_001", "action": "ADD_BOX", "proposed_class": "truck",
                 "proposed_coordinates_xyxy": {"xtl": 40, "ytl": 40, "xbr": 70, "ybr": 56}}
        cp.apply_entry(self.tree, entry)
        cp.validate_tree(self.tree)
        self.assertEqual(len(self.tree.getroot().find("image").findall("box")), 2)

    def test_duplicate_add_is_rejected(self):
        entry = {"image_id": "d19_001", "action": "ADD_BOX", "proposed_class": "car",
                 "proposed_coordinates_xyxy": {"xtl": 10, "ytl": 10, "xbr": 30, "ybr": 30}}
        with self.assertRaisesRegex(ValueError, "duplicate box"):
            cp.apply_entry(self.tree, entry)

    def test_underheight_or_out_of_bounds_proposal_is_rejected(self):
        entry = {"image_id": "d19_001", "action": "ADD_BOX", "proposed_class": "truck",
                 "proposed_coordinates_xyxy": {"xtl": 40, "ytl": 40, "xbr": 70, "ybr": 55}}
        with self.assertRaisesRegex(ValueError, "Invalid proposed box"):
            cp.apply_entry(self.tree, entry)

    def test_approval_requires_reviewer_authority_and_exact_proposal(self):
        entry = {"image_id": "d19_051", "round": "round1", "action": "ADD_BOX", "status": "PROPOSED_PENDING_COACH",
                 "proposed_coordinates_xyxy": {"xtl": 111, "ytl": 124, "xbr": 146, "ybr": 140}}
        decision = {"reviewer": "Coach A", "authority": "Coach", "decisions": [{
            "image_id": "d19_051", "action": "ADD_BOX", "proposed_coordinates_xyxy": copy.deepcopy(entry["proposed_coordinates_xyxy"]),
            "decision": "APPROVE", "decided_at": "2026-12-03T00:00:00Z"}]}
        selected, who = cp.verified_approvals([entry], decision, "round1", set())
        self.assertEqual(selected, [entry])
        self.assertEqual(who["authority"], "Coach")
        decision["decisions"][0]["proposed_coordinates_xyxy"]["xtl"] = 110
        with self.assertRaisesRegex(ValueError, "does not match"):
            cp.verified_approvals([entry], decision, "round1", set())

    def test_reject_and_needs_review_are_not_applicable(self):
        entry = {"image_id": "d19_051", "round": "round1", "action": "ADD_BOX", "status": "PROPOSED_PENDING_COACH",
                 "proposed_coordinates_xyxy": {"xtl": 111, "ytl": 124, "xbr": 146, "ybr": 140}}
        decisions = {"reviewer": "Reviewer", "authority": "Coach", "decisions": [{"image_id": "d19_051", "decision": "REJECT"}]}
        with self.assertRaisesRegex(ValueError, "No APPROVE"):
            cp.verified_approvals([entry], decisions)

    def test_earliest_phase_is_selected(self):
        self.assertEqual(cp.phase_to_retrain({"round1", "round2"}), "round1")
        self.assertEqual(cp.phase_to_retrain({"round2"}), "round2")

    def test_locked_test_xml_cannot_be_a_target(self):
        with self.assertRaisesRegex(ValueError, "locked test.xml"):
            cp.assert_not_locked_test(ROOT / "labels/test.xml")


if __name__ == "__main__":
    unittest.main()
