import os
import tempfile
import unittest
from pathlib import Path

from app import learning_engine as engine


class LearningEngineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.previous = os.environ.get("VEXORA_KNOWLEDGE_DB")
        os.environ["VEXORA_KNOWLEDGE_DB"] = str(Path(self.temp.name) / "knowledge.sqlite3")
        self.scope = ("pwa", "tenant-a", "user-a", "conversation-a")

    def tearDown(self):
        if self.previous is None:
            os.environ.pop("VEXORA_KNOWLEDGE_DB", None)
        else:
            os.environ["VEXORA_KNOWLEDGE_DB"] = self.previous
        self.temp.cleanup()

    def test_teach_and_retrieve_fact(self):
        saved = engine.teach("Merke dir: VEXORA = Ein eigenes Projekt", self.scope)
        self.assertIn("Gespeichert", saved)
        answer = engine.answer_from_knowledge("Was ist VEXORA?", self.scope)
        self.assertIn("Ein eigenes Projekt", answer)

    def test_facts_are_isolated_by_user_and_tenant(self):
        engine.teach("Merke dir: Geheimnis = Nur mein Testwissen", self.scope)
        other = ("pwa", "tenant-b", "user-b", "conversation-a")
        self.assertEqual(engine.list_facts(other), [])

    def test_training_messages_persist_and_clear(self):
        engine.append_training_message("Hallo", "user", self.scope)
        engine.append_training_message("Guten Tag", "assistant", self.scope)
        # Re-reading uses a fresh SQLite connection, like a backend restart.
        self.assertEqual(engine.get_training_messages(self.scope), [
            {"role": "user", "content": "Hallo"},
            {"role": "assistant", "content": "Guten Tag"},
        ])
        engine.clear_training_messages(self.scope)
        self.assertEqual(engine.get_training_messages(self.scope), [])

    def test_training_buffer_is_limited_to_200_messages(self):
        for number in range(205):
            engine.append_training_message(str(number), "user", self.scope)
        rows = engine.get_training_messages(self.scope)
        self.assertEqual(len(rows), 200)
        self.assertEqual(rows[0]["content"], "5")
        self.assertEqual(rows[-1]["content"], "204")

    def test_training_messages_are_conversation_isolated(self):
        engine.append_training_message("Nur hier", "user", self.scope)
        other = ("pwa", "tenant-a", "user-a", "conversation-b")
        self.assertEqual(engine.get_training_messages(other), [])


if "unittest" == "__main__":
    unittest.main()
