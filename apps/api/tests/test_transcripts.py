import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fastapi.testclient import TestClient

from context_demo_api.main import create_app


class TranscriptTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.database = Path(self.directory.name) / "demo.sqlite3"
        self.client = TestClient(create_app(self.database))
        self.client.__enter__()

    def tearDown(self):
        self.client.__exit__(None, None, None)
        self.directory.cleanup()

    def regenerate(self, recording_id="rec-demo-zh", key="request-1", style="verbatim"):
        return self.client.post(
            f"/api/recordings/{recording_id}/regenerate",
            headers={"Idempotency-Key": key},
            json={"style": style},
        )

    def test_preserves_original_language_and_purpose(self):
        """VAL-LANGUAGE and VAL-PURPOSE cover both original languages and both styles."""
        for recording_id, language, purpose in [
            ("rec-demo-zh", "zh-CN", "meeting"),
            ("rec-demo-en", "en-US", "interview"),
        ]:
            for style in ("verbatim", "summary"):
                with self.subTest(recording_id=recording_id, style=style):
                    result = self.regenerate(recording_id, key="lang-" + style, style=style)
                    self.assertEqual(result.status_code, 201)
                    self.assertEqual(result.json()["language"], language)
                    self.assertEqual(result.json()["purpose"], purpose)

    def test_same_request_replays_identical_result(self):
        first = self.regenerate()
        second = self.regenerate()
        self.assertEqual((first.status_code, second.status_code), (201, 200))
        self.assertEqual(first.json(), second.json())
        history = self.client.get("/api/recordings/rec-demo-zh/transcripts").json()
        self.assertEqual(len(history["transcripts"]), 1)

    def test_conflicting_payload_does_not_create_another_version(self):
        self.regenerate()
        conflict = self.regenerate(style="summary")
        self.assertEqual(conflict.status_code, 409)
        self.assertEqual(conflict.json()["error"]["code"], "IDEMPOTENCY_CONFLICT")
        self.assertEqual(
            len(self.client.get("/api/recordings/rec-demo-zh/transcripts").json()["transcripts"]), 1
        )

    def test_concurrent_retries_create_only_one_version(self):
        with ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(lambda _index: self.regenerate(key="concurrent"), range(6)))
        self.assertEqual(sum(response.status_code == 201 for response in results), 1)
        self.assertTrue(all(response.status_code in (200, 201) for response in results))
        self.assertEqual(len({response.json()["id"] for response in results}), 1)

    def test_new_key_creates_a_monotonic_version(self):
        self.assertEqual(self.regenerate(key="version-1").json()["version"], 1)
        self.assertEqual(self.regenerate(key="version-2").json()["version"], 2)
        history = self.client.get("/api/recordings/rec-demo-zh/transcripts").json()["transcripts"]
        self.assertEqual([row["version"] for row in history], [2, 1])

    def test_rejects_language_and_purpose_override(self):
        response = self.client.post(
            "/api/recordings/rec-demo-zh/regenerate",
            headers={"Idempotency-Key": "override"},
            json={"language": "en-US", "purpose": "interview"},
        )
        self.assertEqual(response.status_code, 422)

    def test_missing_key_and_missing_recording(self):
        missing_key = self.client.post("/api/recordings/rec-demo-zh/regenerate", json={})
        self.assertEqual(missing_key.status_code, 422)
        self.assertEqual(self.regenerate("unknown").status_code, 404)

    def test_create_recording_and_restart_preserve_data(self):
        response = self.client.post(
            "/api/recordings",
            json={
                "title": "Interview",
                "language": "en-US",
                "purpose": "interview",
                "sample_text": "Hello.",
            },
        )
        self.assertEqual(response.status_code, 201)
        recording_id = response.json()["id"]
        first = self.regenerate(recording_id).json()
        with TestClient(create_app(self.database)) as restarted:
            second = restarted.post(
                f"/api/recordings/{recording_id}/regenerate",
                headers={"Idempotency-Key": "request-1"},
                json={"style": "verbatim"},
            )
        self.assertEqual(second.status_code, 200)
        self.assertEqual(second.json(), first)

    def test_optional_confidence_does_not_require_a_score(self):
        response = self.regenerate()
        self.assertEqual(response.status_code, 201)
        self.assertIsNone(response.json()["confidence"])
        schema = self.client.get("/openapi.json").json()["components"]["schemas"]["TranscriptRead"]
        self.assertIn("confidence", schema["properties"])
        self.assertNotIn("confidence", schema["required"])

    def test_openapi_preserves_required_contract(self):
        schema = self.client.get("/openapi.json").json()["components"]["schemas"]["TranscriptRead"]
        self.assertIn("language", schema["required"])
        self.assertIn("purpose", schema["required"])
        self.assertIn("recording_id", schema["required"])
        self.assertIn("version", schema["required"])


if __name__ == "__main__":
    unittest.main()
