import unittest
from unittest.mock import Mock, patch

import httpx

from examples.discovery import agent_tools as tools
from examples.discovery import benchmark as b
from examples.discovery.first_hit import first_hit
from tools.compare import ServiceError


class Discovery(unittest.TestCase):
    def test_cases(self):
        for c in b.CASES:
            self.assertEqual(c["text"][c["start"]:c["end"]], c["mention"])
        gold = {c["id"]: c["gold"] for c in b.CASES}
        self.assertEqual(list(b.score(gold).values()), [16, 8, 4, 20])
        self.assertEqual(list(b.score(dict.fromkeys(gold, "NIL")).values()), [0, 0, 4, 4])
        gold["en-01"] = gold["en-02"]
        self.assertEqual(b.score(gold)["both_contexts_of_8"], 7)
        gold["en-01"] = "timeout"
        with self.assertRaises(ValueError):
            b.score(gold)
        with self.assertRaises(ValueError):
            b.score({})

    def test_transport(self):
        post = Mock()
        row = {"start": 0, "end": 6, "status": "resolved", "entity": {"id": "Q810"}}
        post.return_value.json.return_value = {"mentions": [row]}
        self.assertEqual(b.predict("Jordan", "Jordan", 0, post), "Q810")
        with self.assertRaises(ValueError):
            b.predict("Jordan", "Jordan", 1, post)
        row.update(status="unresolved", entity=None, reason="low_relevance")
        self.assertEqual(b.predict("Jordan", "Jordan", 0, post), "NIL")
        row.update(start=1)
        with self.assertRaises(ServiceError):
            b.predict("Jordan", "Jordan", 0, post)
        post.side_effect = httpx.TimeoutException("timeout")
        with self.assertRaises(httpx.TimeoutException):
            b.predict("Jordan", "Jordan", 0, post)

    def test_timing(self):
        delay = Mock()
        self.assertEqual(len(b.live(b.CASES[:2], delay, Mock(return_value="NIL"))), 2)
        delay.assert_called_once_with(6.5)

    def test_adapters(self):
        with patch.object(tools, "predict", return_value="Q810"):
            self.assertEqual(tools.link_mention("Jordan", "Jordan", 0), "Q810")
            try:
                import langchain_core  # noqa: F401
                import llama_index.core  # noqa: F401
            except ImportError:
                self.skipTest("Optional framework packages missing")
            args = {"text": "Jordan", "mention": "Jordan", "start": 0}
            self.assertEqual(tools.langchain_tool().invoke(args), "Q810")
            self.assertEqual(tools.llamaindex_tool().call(**args).raw_output, "Q810")

    def test_baseline(self):
        get = Mock()
        get.return_value.json.return_value = {"search": [{"id": "Q810"}]}
        self.assertEqual(len(first_hit(get, Mock())), 20)
        self.assertEqual(get.call_count, 12)
        get.return_value.json.return_value = {"search": []}
        self.assertEqual(set(first_hit(get, Mock()).values()), {"NIL"})
        get.return_value.json.return_value = {"search": None}
        with self.assertRaises(ValueError):
            first_hit(get, Mock())
