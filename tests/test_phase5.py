import tempfile
import unittest
from pathlib import Path
from src import database
# Load pure agent-routing functions from the source without importing optional
# Gemini/LangGraph dependencies; these tests do not call an LLM.
import ast
import re
AGENTS_PATH = Path(__file__).resolve().parents[1] / "src" / "agents.py"
_agent_tree = ast.parse(AGENTS_PATH.read_text(encoding="utf-8"))
_selected = [node for node in _agent_tree.body
             if isinstance(node, ast.FunctionDef)
             and node.name in {"route_after_review", "supervisor_agent"}]
_agent_namespace = {"re": re, "SupportState": dict}
exec(compile(ast.Module(body=_selected, type_ignores=[]), str(AGENTS_PATH), "exec"), _agent_namespace)
route_after_review = _agent_namespace["route_after_review"]
supervisor_agent = _agent_namespace["supervisor_agent"]


class Phase5DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_dir.name) / "test_resolveai.db"
        database.init_db()
        self.case_id = database.save_case(
            "TEST-1", "My order is delayed", {"intent": "order_delay"},
            "investigation",
            {"response_variations": [{"label": "Draft", "text": "Old draft"}]},
            {"objective": "Check order"},
        )
        database.update_preferred_response(self.case_id, "Old preferred draft")

    def tearDown(self):
        database.DB_PATH = self.original_path
        self.temp_dir.cleanup()

    def test_regeneration_clears_stale_preferred_response(self):
        database.update_agent_content(
            self.case_id,
            {"response_variations": [{"label": "New", "text": "New draft"}]},
            preferred_response=None, plan={"objective": "Recheck order"},
        )
        saved = database.get_case(self.case_id)
        self.assertIsNone(saved["preferred_response"])
        self.assertEqual(saved["agent_content"]["response_variations"][0]["text"], "New draft")

    def test_approval_status_validation(self):
        with self.assertRaises(ValueError):
            database.set_case_approval(self.case_id, "sent")

    def test_approved_response_is_saved_locally(self):
        database.set_case_approval(self.case_id, "approved", "Approved text")
        saved = database.get_case(self.case_id)
        self.assertEqual(saved["approval_status"], "approved")
        self.assertEqual(saved["approved_response"], "Approved text")


class Phase5AgentLogicTests(unittest.TestCase):
    def test_review_revises_only_once(self):
        state = {"quality_review": {"needs_revision": True}, "revision_count": 0}
        self.assertEqual(route_after_review(state), "revise")
        state["revision_count"] = 1
        self.assertEqual(route_after_review(state), "finalize")

    def test_explicit_human_request_routes_to_human(self):
        result = supervisor_agent({
            "triage": {"recommended_agent": "knowledge", "urgency": "low", "needs_human": False},
            "query": "Please let me speak to a human agent",
        })
        self.assertEqual(result["route"], "human")


if __name__ == "__main__":
    unittest.main()
