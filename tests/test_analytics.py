import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from app.analytics import ElevatorAnalyticsEngine
from app import main


class ElevatorRulesTests(unittest.TestCase):
    def setUp(self):
        self.engine = ElevatorAnalyticsEngine()
        self.engine.register_camera(main.CAMERAS[0])
        self.camera_id = main.CAMERAS[0]["id"]
        self.clock = patch("app.analytics.time", return_value=1000.0)
        self.now = self.clock.start()
        self.addCleanup(self.clock.stop)

    def detect(self, duration, track="synthetic-1", paused=False):
        return self.engine.ingest_detection(
            self.camera_id, track, 0.9, [0.3, 0.2, 0.6, 0.8], duration, paused
        )

    def test_threshold_and_duplicate(self):
        self.assertIsNone(self.detect(119.9)["event"])
        event = self.detect(120)["event"]
        self.assertEqual(event["duration_s"], 120)
        self.assertEqual(event["integration_payload"]["camera_reference"], self.camera_id)
        self.now.return_value += 61
        self.assertIsNone(self.detect(181)["event"])
        self.assertEqual(len(self.engine.list_events()), 1)

    def test_cooldown_and_independent_track(self):
        self.assertIsNotNone(self.detect(120)["event"])
        self.now.return_value += 59
        self.assertIsNone(self.detect(120, "synthetic-2")["event"])
        self.now.return_value += 1
        self.assertIsNotNone(self.detect(121, "synthetic-2")["event"])

    def test_paused_then_resumed(self):
        self.assertIsNone(self.detect(130, paused=True)["event"])
        self.assertIsNotNone(self.detect(130, paused=False)["event"])

    def test_stale_camera(self):
        self.detect(0)
        self.assertEqual(self.engine.system_health()["state"], "HEALTHY")
        self.now.return_value += 31
        self.assertEqual(self.engine.system_health()["state"], "DEGRADED")
        self.assertEqual(self.engine.system_health()["issues"][0]["reason"], "no_recent_frames")


class ElevatorAPITests(unittest.TestCase):
    def test_demo_event_and_readback(self):
        fresh = ElevatorAnalyticsEngine()
        for camera in main.CAMERAS:
            fresh.register_camera(camera)
        with patch.object(main, "engine", fresh), TestClient(main.app) as client:
            response = client.post("/api/demo/elevator-dwell")
            self.assertEqual(response.status_code, 200)
            event = response.json()["event"]
            self.assertEqual(event["type"], "elevator_dwell_time")
            self.assertEqual(client.get("/api/events").json()[0]["id"], event["id"])

    def test_http_validation_and_missing_camera(self):
        with TestClient(main.app) as client:
            self.assertEqual(client.get("/api/cameras/missing").status_code, 404)
            payload = {"track_id": "x", "confidence": 1.5, "bbox": [0, 0, 1, 1], "observed_for_s": 0}
            self.assertEqual(client.post("/api/cameras/elev-social-a01/detections", json=payload).status_code, 422)
