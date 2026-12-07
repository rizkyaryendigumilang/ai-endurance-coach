import json
import os
import subprocess
import sys
import unittest

from app import mcp_server
from app.services import sandbox_store


class TestGoalieMCPServerAndPlugin(unittest.TestCase):
    def test_01_initialize_and_ping(self):
        init_res = mcp_server.handle_request(
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}}
        )
        self.assertEqual(init_res["id"], 1)
        self.assertEqual(init_res["result"]["serverInfo"]["name"], "goalie-athlete-data")
        self.assertIn("tools", init_res["result"]["capabilities"])

        notif_res = mcp_server.handle_request({"jsonrpc": "2.0", "method": "notifications/initialized"})
        self.assertIsNone(notif_res)

        ping_res = mcp_server.handle_request({"jsonrpc": "2.0", "id": 2, "method": "ping"})
        self.assertEqual(ping_res["result"], {})

    def test_02_tools_and_resources_listing(self):
        tools_res = mcp_server.handle_request({"jsonrpc": "2.0", "id": 3, "method": "tools/list"})
        tool_names = {t["name"] for t in tools_res["result"]["tools"]}
        expected = {
            "get_athlete_profile",
            "list_recent_workouts",
            "get_health_readiness",
            "get_marathon_plan",
            "calculate_vdot_and_zones",
            "calculate_weather_pace",
            "get_running_shoes",
            "log_workout_session",
        }
        self.assertTrue(expected.issubset(tool_names))

        res_list = mcp_server.handle_request({"jsonrpc": "2.0", "id": 4, "method": "resources/list"})
        uris = {r["uri"] for r in res_list["result"]["resources"]}
        self.assertIn("goalie://athlete/profile", uris)
        self.assertIn("goalie://athlete/workouts/recent", uris)

        read_prof = mcp_server.handle_request(
            {"jsonrpc": "2.0", "id": 5, "method": "resources/read", "params": {"uri": "goalie://athlete/profile"}}
        )
        prof_json = json.loads(read_prof["result"]["contents"][0]["text"])
        self.assertEqual(prof_json["user_id"], sandbox_store.OWNER_USER_ID)

    def test_03_deterministic_tools_calls(self):
        prof_res = mcp_server.handle_request(
            {"jsonrpc": "2.0", "id": 10, "method": "tools/call", "params": {"name": "get_athlete_profile", "arguments": {}}}
        )
        self.assertFalse(prof_res["result"]["isError"])
        prof_data = prof_res["result"]["structuredContent"]
        self.assertEqual(prof_data["user_id"], sandbox_store.OWNER_USER_ID)
        self.assertIn("karvonen_hr_zones", prof_data)

        vdot_res = mcp_server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 11,
                "method": "tools/call",
                "params": {"name": "calculate_vdot_and_zones", "arguments": {"distance_km": 10.0, "duration_minutes": 50.0}},
            }
        )
        vdot_data = vdot_res["result"]["structuredContent"]
        self.assertGreater(vdot_data["vdot_paces"]["vdot"], 35.0)
        self.assertIn("zone2", vdot_data["karvonen_zones"])

        wx_res = mcp_server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 12,
                "method": "tools/call",
                "params": {
                    "name": "calculate_weather_pace",
                    "arguments": {"base_pace_sec_per_km": 360, "temp_c": 31.0, "rh_percent": 82.0},
                },
            }
        )
        wx_data = wx_res["result"]["structuredContent"]
        self.assertEqual(wx_data["adjusted_pace_sec"], 386)

        plan_res = mcp_server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 13,
                "method": "tools/call",
                "params": {"name": "get_marathon_plan", "arguments": {"phase": "Taper"}},
            }
        )
        plan_data = plan_res["result"]["structuredContent"]
        self.assertEqual(len(plan_data["weeks"]), 3)

        readiness_res = mcp_server.handle_request(
            {"jsonrpc": "2.0", "id": 14, "method": "tools/call", "params": {"name": "get_health_readiness", "arguments": {}}}
        )
        self.assertIn("acwr", readiness_res["result"]["structuredContent"])

        shoes_res = mcp_server.handle_request(
            {"jsonrpc": "2.0", "id": 15, "method": "tools/call", "params": {"name": "get_running_shoes", "arguments": {}}}
        )
        self.assertIn("shoes", shoes_res["result"]["structuredContent"])

    def test_04_log_workout_and_list(self):
        log_res = mcp_server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 20,
                "method": "tools/call",
                "params": {
                    "name": "log_workout_session",
                    "arguments": {
                        "user_id": "mcp-test-athlete@goalie.fit",
                        "title": "MCP Tempo Run",
                        "distance_km": 8.0,
                        "duration_minutes": 44.0,
                        "avg_hr": 162,
                        "rpe": 7,
                    },
                },
            }
        )
        self.assertFalse(log_res["result"]["isError"])
        logged = log_res["result"]["structuredContent"]
        self.assertEqual(logged["status"], "logged")
        self.assertEqual(logged["workout"]["title"], "MCP Tempo Run")
        self.assertGreater(logged["metrics"]["training_load"], 0)

        list_res = mcp_server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 21,
                "method": "tools/call",
                "params": {"name": "list_recent_workouts", "arguments": {"user_id": "mcp-test-athlete@goalie.fit", "limit": 5}},
            }
        )
        workouts = list_res["result"]["structuredContent"]["workouts"]
        self.assertTrue(any(w["title"] == "MCP Tempo Run" for w in workouts))

    def test_05_stdio_subprocess_roundtrip(self):
        repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        script_path = os.path.join(repo_root, "app", "mcp_server.py")
        requests_payload = "\n".join([
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}}),
            json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
            json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}),
            json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "get_athlete_profile", "arguments": {}}}),
        ]) + "\n"

        env = dict(os.environ)
        env["GOALIE_TESTING"] = "1"
        proc = subprocess.run(
            [sys.executable, script_path],
            input=requests_payload,
            capture_output=True,
            text=True,
            cwd=os.path.join(repo_root, ".agents", "plugins", "goalie-athlete-data"),
            env=env,
            timeout=15,
            check=True,
        )
        lines = [json.loads(line) for line in proc.stdout.strip().splitlines() if line.strip()]
        self.assertEqual(len(lines), 3)
        self.assertEqual(lines[0]["result"]["serverInfo"]["name"], "goalie-athlete-data")
        self.assertGreaterEqual(len(lines[1]["result"]["tools"]), 8)
        self.assertFalse(lines[2]["result"]["isError"])

    def test_06_plugin_bundle_validity_and_no_em_dash(self):
        plugin_dir = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", ".agents", "plugins", "goalie-athlete-data")
        )
        manifest_path = os.path.join(plugin_dir, "plugin.json")
        mcp_cfg_path = os.path.join(plugin_dir, "mcp_config.json")
        skill_path = os.path.join(plugin_dir, "skills", "goalie-athlete-coach", "SKILL.md")
        rules_path = os.path.join(plugin_dir, "rules", "AGENTS.md")
        logo_path = os.path.join(plugin_dir, "assets", "logo.svg")

        for p in (manifest_path, mcp_cfg_path, skill_path, rules_path, logo_path):
            self.assertTrue(os.path.exists(p), f"Missing plugin file: {p}")

        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)
        allowed_keys = {
            "name",
            "description",
            "logo",
            "suggestedPrompts",
            "displayName",
            "version",
            "author",
            "homepage",
            "repository",
            "disabled",
        }
        self.assertTrue(set(manifest.keys()).issubset(allowed_keys))
        self.assertEqual(manifest["name"], "goalie-athlete-data")
        self.assertEqual(len(manifest["suggestedPrompts"]), 3)

        for prompt in manifest["suggestedPrompts"]:
            self.assertNotIn("\u2014", prompt)


if __name__ == "__main__":
    unittest.main()
