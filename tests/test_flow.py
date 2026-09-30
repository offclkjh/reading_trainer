import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from trainer.analysis import DemoAnalyzer
from trainer.store import InvalidAction, Store


class FlowTest(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.store = Store(Path(self.temp.name) / "test.sqlite3")
        self.analyzer = DemoAnalyzer()
        self.session = self.store.create_session("garden")

    def tearDown(self):
        self.temp.cleanup()

    def submit(self, answer="답", strokes=None):
        return self.store.submit(self.session["id"], {
            "answer": answer, "note": "메모", "response": "",
            "strokes": strokes if strokes is not None else []
        }, self.analyzer)

    def test_original_and_assisted_revision_are_distinct(self):
        first = self.submit("최초 답", [{"tool": "pen", "points": [[10, 20, 1]]}])
        self.assertEqual([e["kind"] for e in first["events"]],
                         ["submission", "analysis", "coaching_plan"])
        with self.assertRaises(InvalidAction):
            self.submit("코칭 노출 전 수정")
        plan_id = first["events"][-1]["id"]
        seen = self.store.delivered(self.session["id"], plan_id)
        self.assertEqual(seen["events"][-1]["payload"]["actual_message"],
                         first["events"][-1]["payload"]["plan"]["message"])
        revised = self.submit("수정 답")
        self.assertEqual(revised["events"][0]["payload"]["answer"], "최초 답")
        self.assertEqual(revised["events"][0]["payload"]["strokes"][0]["points"],
                         [[10, 20, 1]])
        self.assertEqual(revised["events"][-3]["payload"]["phase"], "after_coaching")
        self.assertEqual(revised["events"][-2]["payload"]["result"]["help_context"],
                         "after_coaching")
        with self.assertRaises(InvalidAction):
            self.submit("두 번째 코칭 노출 전 수정")

    def test_snapshot_and_closed_session(self):
        original_title = self.session["passage"]["title"]
        self.submit()
        closed = self.store.close(self.session["id"])
        self.assertEqual(closed["passage"]["title"], original_title)
        with self.assertRaises(InvalidAction):
            self.submit("완료 후 답")

    def test_previous_session_history_is_available_to_adapter(self):
        first = self.submit("첫 지문 답")
        self.store.delivered(self.session["id"], first["events"][-1]["id"])
        self.store.close(self.session["id"])
        next_session = self.store.create_session("library")

        class RecordingAnalyzer(DemoAnalyzer):
            def analyze(self, passage, submission, session_history, learner_history):
                self.seen = learner_history
                return super().analyze(passage, submission, session_history, learner_history)

        analyzer = RecordingAnalyzer()
        result = self.store.submit(next_session["id"], {
            "answer": "두 번째 지문 답", "note": "", "response": "", "strokes": []
        }, analyzer)
        self.assertTrue(any(e["kind"] == "coaching_delivered" for e in analyzer.seen))
        self.assertEqual(result["events"][0]["payload"]["phase"], "independent")

    def test_incomplete_adapter_response_rolls_back(self):
        class BrokenAnalyzer(DemoAnalyzer):
            def analyze(self, passage, submission, session_history, learner_history):
                return {}, {}

        with self.assertRaises(InvalidAction):
            self.store.submit(self.session["id"], {
                "answer": "답", "note": "", "response": "", "strokes": []
            }, BrokenAnalyzer())
        self.assertEqual(self.store.get_session(self.session["id"])["events"], [])

    def test_invalid_strokes_rejected_without_events(self):
        with self.assertRaises(InvalidAction):
            self.submit(strokes=[{"tool": "pen", "points": [[-1, 10, 1]]}])
        self.assertEqual(self.store.get_session(self.session["id"])["events"], [])


if __name__ == "__main__":
    unittest.main()
