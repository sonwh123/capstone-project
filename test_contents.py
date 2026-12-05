"""Offline regression tests, independent of real API calls."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np
import pandas as pd

import contents_lib as cl

ROOT = Path(__file__).resolve().parent


class ContentsTests(unittest.TestCase):
    def test_future_filter_and_deduplication(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            def csv(name, rows):
                pd.DataFrame(rows).to_csv(root / name, index=False)
            csv("books.csv", [{"book_id": "1", "title": "심리", "description": "감정"}])
            csv("posts.csv", [
                {"post_id": "10", "user_id": "2", "book_id": "1", "room_id": "", "content": "과거",
                 "created_at": "2020-01-01"},
                {"post_id": "20", "user_id": "1", "book_id": "1", "room_id": "", "content": "미래",
                 "created_at": "2020-01-03"}])
            csv("comments.csv", [
                {"comment_id": "30", "post_id": "10", "user_id": "1", "post_type": "FEED",
                 "content": "좋다", "created_at": "2020-01-01"},
                {"comment_id": "31", "post_id": "10", "user_id": "1", "post_type": "FEED",
                 "content": "미래 의견", "created_at": "2020-01-02"}])
            csv("saved_books.csv", [{"user_id": "1", "book_id": "1", "created_at": "2020-01-02"}])
            csv("saved_feeds.csv", [{"user_id": "1", "post_id": "10", "created_at": "2020-01-01"}])
            csv("post_likes.csv", [{"user_id": "1", "post_id": "10", "created_at": "2020-01-01"}])
            config = {"dataset_dir": str(root), "id_prefixes": {"user": "u"},
                      "contents": {"raw_text_dir": str(root), "max_text_chars": 100, "max_evidence": 60}}
            evidence = cl.collect_evidence(config, "u1", cl.stamp("2020-01-02"))
            self.assertEqual({r["id"] for r in evidence}, {"post:10", "comment:30"})
            self.assertEqual(len(next(r for r in evidence if r["id"] == "post:10")["actions"]), 2)
            self.assertNotIn("미래", json.dumps(evidence, ensure_ascii=False))

    def test_grounding_and_negative_separation(self):
        profile = {"interests": [{"text": "심리학", "evidence_ids": ["post:1"]}],
                   "preferences": [], "negative_preferences": [
                       {"text": "철학책 불호", "evidence_ids": ["post:1"]}]}
        self.assertEqual(cl.profile_text(profile, [{"id": "post:1"}]), "심리학")
        with self.assertRaises(ValueError):
            cl.profile_text(profile, [{"id": "post:2"}])

    def test_failed_profile_repair_and_local_acceptance(self):
        import importlib
        from types import SimpleNamespace
        from unittest.mock import Mock, patch
        generator = importlib.import_module("7_generate_user_profiles")
        request = {"profile_key": "failure", "stage": "test", "user_id": "u1",
                   "cutoff": "2020-01-02", "messages": [{"role": "user", "content": "fixture"}],
                   "evidence": [{"id": "post:1"}]}
        valid = {"interests": [{"text": "심리학", "evidence_ids": ["post:1"]}],
                 "preferences": [], "negative_preferences": []}
        invalid = {"interests": [{"text": "심리학", "evidence_ids": ["invented"]}],
                   "preferences": [], "negative_preferences": []}
        def response(profile):
            return SimpleNamespace(model="fixture", usage=None, choices=[
                SimpleNamespace(finish_reason="stop",
                                message=SimpleNamespace(content=json.dumps(profile)))])
        client = Mock()
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)
            client.chat.completions.create.return_value = response(invalid)
            self.assertFalse(generator.generate_one(client, {"llm_model": "fixture"}, request, out))
            failed_path = out / "failed_profiles/failure.json"
            failed = cl.read_json(failed_path)
            self.assertIn("interests[0].evidence_ids", failed["errors"][0])
            self.assertFalse((out / "profiles/failure.json").exists())
            client.chat.completions.create.return_value = response(valid)
            self.assertTrue(generator.generate_one(client, {"llm_model": "fixture"}, request, out, failed))
            messages = client.chat.completions.create.call_args.kwargs["messages"]
            self.assertIn("validation_errors", messages[-1]["content"])
            self.assertEqual(cl.read_json(failed_path)["status"], "resolved")

            # Local edits can be validated/promoted without any API call.
            (out / "profiles/failure.json").unlink()
            failed["profile"] = valid
            cl.write_json(failed_path, failed)
            config_path = out / "config.json"
            cl.write_json(config_path, {"contents": {"output_dir": str(out)}})
            cl.write_json(out / "requests.json", [request])
            with patch.object(sys, "argv", ["7", str(config_path), "--accept-fixed"]), \
                    patch("openai.OpenAI") as api:
                generator.main()
                api.assert_not_called()
            self.assertTrue(cl.read_json(out / "profiles/failure.json")["manually_corrected"])
            self.assertEqual(cl.read_json(failed_path)["status"], "resolved")

    def test_non_object_profile_has_actionable_error(self):
        self.assertIn("JSON object", cl.profile_errors(None, [])[0])

    def test_metrics_and_missing_profile_denominator(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)
            books = out / "books.npz"
            np.savez(books, book_id=[1, 2, 3], embedding=[[0., 1.], [1., 0.], [-1., 0.]])
            config = {"id_prefixes": {"book": "b"}, "contents": {
                "output_dir": str(out), "book_embeddings": str(books), "embedding_model": "fixture"}}
            config_path = out / "config.json"
            cl.write_json(config_path, config)
            requests = [
                {"stage": "test", "user_id": "u1", "targets": ["b2"], "seen": ["b1"],
                 "ppr_eligible": True, "profile_key": "one", "evidence": [{"id": "post:1"}]},
                {"stage": "test", "user_id": "u2", "targets": ["b3"], "seen": [],
                 "ppr_eligible": True, "profile_key": "empty", "evidence": []}]
            cl.write_json(out / "requests.json", requests)
            cl.write_json(out / "manifest.json", {"config": config, "catalog": ["b1", "b2", "b3"]})
            cl.write_json(out / "profiles/one.json", {"profile": {
                "interests": [{"text": "test", "evidence_ids": ["post:1"]}],
                "preferences": [], "negative_preferences": []}})
            cl.write_json(out / "profiles/empty.json", {"profile": {
                "interests": [], "preferences": [], "negative_preferences": []}})
            np.savez(out / "user_profiles.npz", profile_key=["one"], embedding=[[1., 0.]])
            cl.write_json(out / "embedding_manifest.json", {"embedding_model": "fixture",
                "book_embeddings_sha256": __import__("hashlib").sha256(books.read_bytes()).hexdigest(),
                "profile_text_hashes": {"one": cl.digest("test")}})
            subprocess.run([sys.executable, str(ROOT / "9_contents_evaluation.py"), str(config_path)],
                           check=True, capture_output=True)
            result = cl.read_json(out / "evaluation_test_ppr.json")
            summary = result["summary"][0]
            self.assertEqual(summary["n"], 2)
            self.assertEqual(summary["no_profile"], 1)
            self.assertEqual(summary["MRR@3"], .5)
            self.assertEqual(summary["HR@10"], .5)
            scores = pd.read_csv(out / "scores_test_ppr.csv")
            self.assertNotIn("b1", scores.book_id.tolist())
            self.assertEqual(result["per_label"][0]["rank"], 1)


if __name__ == "__main__":
    unittest.main()
