import os
import tempfile
import unittest
from fastapi.testclient import TestClient

from app.main import app
from app.services import sandbox_store
from app.services.db_storage import SQLiteStore
from app.services.sports_engine import SportsEngine
from app.services.sports.weather import (
    adjust_pace_for_weather as pkg_adjust_pace_for_weather,
    calculate_dew_point as pkg_calculate_dew_point,
)


class TestSchemaAndBugfixConsolidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_01_profile_update_preserves_pro_subscription_tier(self):
        """Partial PUT /api/v1/profile updates must never silently downgrade a Pro user to free."""
        email = "test-pro-tier-preserve@goalie.fit"
        reg_res = self.client.post(
            "/api/v1/auth/register",
            json={"full_name": "Pro Runner", "email": email, "password": "StrongPass123!"},
        )
        self.assertEqual(reg_res.status_code, 200)
        uid = reg_res.json()["user_id"]
        sandbox_store.set_subscription(uid, plan="monthly")

        login_res = self.client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": "StrongPass123!"},
        )
        self.assertEqual(login_res.status_code, 200)
        token = login_res.json()["access_token"]

        put_res = self.client.put(
            "/api/v1/profile",
            headers={"Authorization": f"Bearer {token}"},
            json={"full_name": "Pro Runner Updated", "subscription_tier": "free"},
        )
        self.assertEqual(put_res.status_code, 200)
        prof = sandbox_store.get_profile(uid)
        self.assertEqual(prof.get("full_name"), "Pro Runner Updated")
        self.assertEqual(prof.get("subscription_tier"), "pro")

    def test_02_biometric_login_rejects_empty_payload(self):
        """POST /api/v1/auth/biometric must reject empty payload or missing email/credential_id."""
        res_empty = self.client.post("/api/v1/auth/biometric", json={})
        self.assertIn(res_empty.status_code, (400, 401))

        res_short = self.client.post(
            "/api/v1/auth/biometric",
            json={"credential_id": "abc", "email": "rizkyaryendigumilang@gmail.com"},
        )
        self.assertIn(res_short.status_code, (400, 401))

        res_no_email = self.client.post(
            "/api/v1/auth/biometric",
            json={"credential_id": "valid_passkey_12345"},
        )
        self.assertIn(res_no_email.status_code, (400, 401))

    def test_03_strava_configure_requires_admin_and_disconnect_works(self):
        """POST /api/v1/strava/configure requires admin auth, and /strava/disconnect clears connection."""
        unauth_cfg = self.client.post(
            "/api/v1/strava/configure",
            json={"client_id": "123", "client_secret": "secret"},
        )
        self.assertIn(unauth_cfg.status_code, (401, 403))

        sandbox_store.set_strava_integration(
            sandbox_store.OWNER_USER_ID,
            {
                "user_id": sandbox_store.OWNER_USER_ID,
                "provider": "strava",
                "external_user_id": "99999",
                "access_token": "tok_test_99999",
                "raw_data": {"athlete_name": "Rizky Runner"},
            },
        )
        status_before = self.client.get("/api/v1/strava/status")
        self.assertEqual(status_before.status_code, 200)
        self.assertTrue(status_before.json().get("connected"))
        self.assertEqual(status_before.json().get("athlete_name"), "Rizky Runner")

        disc_res = self.client.post("/api/v1/strava/disconnect")
        self.assertEqual(disc_res.status_code, 200)
        self.assertFalse(disc_res.json().get("connected"))

        status_res = self.client.get("/api/v1/strava/status")
        self.assertEqual(status_res.status_code, 200)
        self.assertFalse(status_res.json().get("connected"))

    def test_04_golie_subpath_pwa_assets_return_200(self):
        """Reverse proxy /golie subpath PWA assets must resolve with HTTP 200."""
        manifest_res = self.client.get("/golie/manifest.json")
        self.assertEqual(manifest_res.status_code, 200)
        self.assertIn("name", manifest_res.json())

        sw_res = self.client.get("/golie/sw.js")
        self.assertEqual(sw_res.status_code, 200)
        self.assertIn("self.addEventListener", sw_res.text)

    def test_05_weekly_calendar_force_regenerate_and_marathon_plan_profile_link(self):
        """GET /weekly-calendar accepts force_regenerate and /marathon-plan reflects profile race target."""
        cal_res = self.client.get("/api/v1/training/weekly-calendar?force_regenerate=true")
        self.assertEqual(cal_res.status_code, 200)
        self.assertIn("days", cal_res.json())

        plan_res = self.client.get("/api/v1/training/marathon-plan")
        self.assertEqual(plan_res.status_code, 200)
        plan = plan_res.json()
        self.assertEqual(plan.get("total_weeks"), 31)
        self.assertAlmostEqual(plan.get("total_planned_volume_km", 0.0), 977.2, places=1)
        self.assertIn(plan.get("race_name", ""), plan["weeks"][-1]["checkpoint"])

    def test_06_enterprise_divisions_match_real_squad_without_dummy_ids(self):
        """Team divisions count and squad must reflect real members without pre-seeded dummy IDs."""
        squad_res = self.client.get("/api/v1/team/squad")
        self.assertEqual(squad_res.status_code, 200)
        members = squad_res.json().get("members", [])
        self.assertGreaterEqual(len(members), 1)
        member_ids = {m["id"] for m in members}
        for phantom in ("squad-coach-03", "squad-athlete-04", "squad-athlete-05"):
            self.assertNotIn(phantom, member_ids)

        div_res = self.client.get("/api/v1/team/divisions")
        self.assertEqual(div_res.status_code, 200)
        total_div_count = sum(d.get("active_members_count", 0) for d in div_res.json().get("divisions", []))
        self.assertGreaterEqual(total_div_count, 1)

    def test_07_weather_formula_unified_between_engine_and_package(self):
        """SportsEngine and sports.weather must produce identical dew point and pace penalty."""
        dp_engine = SportsEngine.calculate_dew_point(31.0, 82.0)
        dp_pkg = pkg_calculate_dew_point(31.0, 82.0)
        self.assertEqual(dp_engine, dp_pkg)

        adj_engine = SportsEngine.adjust_pace_for_weather(360, 31.0, 82.0)
        adj_pkg = pkg_adjust_pace_for_weather(360, 31.0, 82.0)
        self.assertEqual(adj_engine["adjusted_pace_sec"], adj_pkg["adjusted_pace_sec"])
        self.assertEqual(adj_engine["final_penalty_pct"], adj_pkg["final_penalty_pct"])
        self.assertEqual(adj_engine["adjusted_pace_sec"], adj_pkg["adjusted_pace_sec_per_km"])

    def test_08_sqlite_store_workout_and_preference_persistence(self):
        """SQLiteStore save_workout/get_workouts and save_preference/get_preference must round-trip cleanly."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_file = os.path.join(tmpdir, "test_goalie.db")
            store = SQLiteStore(db_path=db_file)
            try:
                store.save_workout(
                    "user-1",
                    {
                        "id": "w-101",
                        "start_time": "2026-12-07T06:00:00Z",
                        "sport": "running",
                        "distance_km": 10.5,
                        "duration_minutes": 60.0,
                        "avg_hr": 152,
                    },
                )
                workouts = store.get_workouts("user-1")
                self.assertEqual(len(workouts), 1)
                self.assertEqual(workouts[0]["id"], "w-101")
                self.assertEqual(workouts[0]["distance_km"], 10.5)

                store.save_preference("user-1", "ui_prefs", {"unit": "metric", "alerts": True})
                prefs = store.get_preference("user-1", "ui_prefs")
                self.assertEqual(prefs, {"unit": "metric", "alerts": True})
            finally:
                store.close()

    def test_09_notifications_contain_no_em_dash(self):
        """Dynamic notifications must strictly avoid em-dash (U+2014) characters."""
        res = self.client.get("/api/v1/notifications")
        self.assertEqual(res.status_code, 200)
        for n in res.json().get("notifications", []):
            self.assertNotIn("\u2014", n.get("title", ""))
            self.assertNotIn("\u2014", n.get("message", ""))


if __name__ == "__main__":
    unittest.main()
