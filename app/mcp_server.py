"""
Goalie Athlete Data MCP Server (Model Context Protocol - stdio JSON-RPC 2.0).

Exposes real athlete telemetry, deterministic sports-science calculations (VDOT,
Karvonen HRR, ACWR, Magnus-Tetens weather normalization), marathon plans, and
running shoe rotation stored in Goalie to AI agents via Antigravity or Claude Code.
"""
from datetime import datetime, timedelta, timezone
import json
import os
import sys
from typing import Any, Dict, List, Optional

_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from app.services import sandbox_store  # noqa: E402
from app.services.sports_engine import SportsEngine  # noqa: E402
from app.services.weekly_calendar_service import WeeklyCalendarService  # noqa: E402


SERVER_INFO = {
    "name": "goalie-athlete-data",
    "version": "1.0.0",
}

SUPPORTED_PROTOCOL_VERSION = "2024-11-05"


def _resolve_uid(user_id: Optional[str] = None) -> str:
    clean = (user_id or "").strip()
    return clean if clean else sandbox_store.OWNER_USER_ID


def _parse_iso_dt(raw: Any) -> Optional[datetime]:
    if not raw:
        return None
    text = str(raw).strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except ValueError:
        if len(text) >= 10:
            try:
                return datetime.strptime(text[:10], "%Y-%m-%d").replace(tzinfo=timezone.utc)
            except ValueError:
                return None
    return None


def tool_get_athlete_profile(args: Dict[str, Any]) -> Dict[str, Any]:
    uid = _resolve_uid(args.get("user_id"))
    profile = dict(sandbox_store.get_profile(uid) or {})
    subscription = dict(sandbox_store.get_subscription(uid) or {})
    garmin_session = sandbox_store.get_garmin_session(uid)
    strava_integ = sandbox_store.get_strava_integration(uid)

    rhr = int(profile.get("resting_hr") or 48)
    mhr = int(profile.get("max_hr") or 192)
    zones = SportsEngine.calculate_karvonen_zones(resting_hr=rhr, max_hr=mhr)
    countdown = SportsEngine.calculate_macrocycle_countdown(profile.get("target_race_date") or "")

    return {
        "user_id": uid,
        "profile": profile,
        "subscription": subscription,
        "karvonen_hr_zones": zones,
        "race_countdown": countdown,
        "integrations": {
            "garmin_connected": bool(garmin_session and garmin_session.get("is_active")),
            "garmin_email": (garmin_session or {}).get("email"),
            "strava_connected": bool(strava_integ and strava_integ.get("access_token")),
            "strava_athlete_name": ((strava_integ or {}).get("raw_data") or {}).get("athlete_name"),
        },
    }


def tool_list_recent_workouts(args: Dict[str, Any]) -> Dict[str, Any]:
    uid = _resolve_uid(args.get("user_id"))
    limit = max(1, min(50, int(args.get("limit") or 10)))
    workouts = sandbox_store.get_recent_workouts(uid, limit=limit) or []
    items: List[Dict[str, Any]] = []
    for w in workouts:
        metrics_list = w.get("activity_metrics") or []
        metrics = metrics_list[0] if metrics_list else {}
        items.append({
            "id": w.get("id") or w.get("external_id"),
            "title": w.get("title") or "Running Session",
            "source": w.get("source") or "manual",
            "workout_type": w.get("workout_type") or "run",
            "started_at": w.get("started_at") or w.get("start_time"),
            "distance_km": w.get("distance_km"),
            "duration_seconds": w.get("duration_seconds"),
            "avg_pace_min_per_km": w.get("avg_pace_min_per_km"),
            "elevation_gain_m": w.get("elevation_gain_m"),
            "avg_hr": w.get("avg_hr") or metrics.get("avg_hr"),
            "training_load": metrics.get("training_load"),
            "aerobic_efficiency": metrics.get("aerobic_efficiency"),
            "notes": w.get("notes"),
        })
    return {
        "user_id": uid,
        "count": len(items),
        "workouts": items,
    }


def tool_get_health_readiness(args: Dict[str, Any]) -> Dict[str, Any]:
    uid = _resolve_uid(args.get("user_id"))
    limit = max(1, min(30, int(args.get("limit") or 7)))
    health_metrics = sandbox_store.get_garmin_health_metrics(uid, limit=limit) or []
    workouts = sandbox_store.get_recent_workouts(uid, limit=100) or []

    now = datetime.now(timezone.utc)
    cutoff_7d = now - timedelta(days=7)
    cutoff_28d = now - timedelta(days=28)
    acute_7d = 0.0
    chronic_28d = 0.0

    for w in workouts:
        dt = _parse_iso_dt(w.get("started_at") or w.get("start_time") or w.get("created_at"))
        if dt is None:
            continue
        metrics_list = w.get("activity_metrics") or []
        metrics = metrics_list[0] if metrics_list else {}
        load = metrics.get("training_load")
        if load is None:
            dur = int(w.get("duration_seconds") or 0)
            load = SportsEngine.calculate_training_load(dur, rpe=6) if dur > 0 else 0.0
        load_val = float(load or 0.0)
        if dt >= cutoff_28d:
            chronic_28d += load_val
        if dt >= cutoff_7d:
            acute_7d += load_val

    acwr = SportsEngine.calculate_acwr(round(acute_7d, 1), round(chronic_28d, 1))
    latest_health = health_metrics[0] if health_metrics else {}
    sleep_hrs = float(latest_health.get("sleep_hours") or 7.5)
    rhr_delta = float(latest_health.get("resting_hr_delta") or 0.0)
    readiness = SportsEngine.calculate_readiness_score(
        sleep_hours=sleep_hrs,
        soreness_1_5=int(latest_health.get("soreness") or 2),
        stress_1_5=int(latest_health.get("stress") or 2),
        resting_hr_delta=rhr_delta,
    )

    return {
        "user_id": uid,
        "acute_load_7d": round(acute_7d, 1),
        "chronic_load_28d": round(chronic_28d, 1),
        "acwr": acwr,
        "readiness": readiness,
        "recent_health_metrics": health_metrics,
    }


def tool_get_marathon_plan(args: Dict[str, Any]) -> Dict[str, Any]:
    uid = _resolve_uid(args.get("user_id"))
    prof = sandbox_store.get_profile(uid) or {}
    plan = WeeklyCalendarService.generate_31_week_marathon_plan(
        race_name=prof.get("target_race_name") or "Full Marathon",
        goal_finish_time=prof.get("target_time") or "05:30:00",
        goal_pace=(prof.get("target_pace") or "07:49/km").replace(" /km", "/km"),
    )
    phase_filter = (args.get("phase") or "").strip().lower()
    if phase_filter:
        plan["weeks"] = [w for w in plan["weeks"] if w.get("phase", "").lower() == phase_filter]
    return plan


def tool_calculate_vdot_and_zones(args: Dict[str, Any]) -> Dict[str, Any]:
    distance_km = float(args["distance_km"])
    duration_minutes = float(args["duration_minutes"])
    if distance_km <= 0 or duration_minutes <= 0:
        raise ValueError("distance_km dan duration_minutes harus lebih besar dari 0.")

    uid = _resolve_uid(args.get("user_id"))
    prof = sandbox_store.get_profile(uid) or {}
    resting_hr = int(args.get("resting_hr") or prof.get("resting_hr") or 48)
    max_hr = int(args.get("max_hr") or prof.get("max_hr") or 192)

    duration_s = int(round(duration_minutes * 60.0))
    vdot = SportsEngine.calculate_vdot(distance_km * 1000.0, duration_s)
    paces = SportsEngine.get_vdot_training_paces(vdot)
    zones = SportsEngine.calculate_karvonen_zones(resting_hr=resting_hr, max_hr=max_hr)

    return {
        "input": {
            "distance_km": distance_km,
            "duration_minutes": duration_minutes,
            "resting_hr": resting_hr,
            "max_hr": max_hr,
        },
        "vdot_paces": paces,
        "karvonen_zones": zones,
    }


def tool_calculate_weather_pace(args: Dict[str, Any]) -> Dict[str, Any]:
    base_pace = float(args["base_pace_sec_per_km"])
    temp_c = float(args["temp_c"])
    rh_percent = float(args["rh_percent"])
    workout_type = str(args.get("workout_type") or "long_run")
    direct_sunlight = bool(args.get("direct_sunlight", False))
    is_accl = bool(args.get("is_heat_acclimatized", True))
    return SportsEngine.adjust_pace_for_weather(
        base_pace_sec_per_km=int(round(base_pace)),
        temp_c=temp_c,
        rh_percent=rh_percent,
        workout_type=workout_type,
        is_heat_acclimatized=is_accl,
        direct_sunlight=direct_sunlight,
    )


def tool_get_running_shoes(args: Dict[str, Any]) -> Dict[str, Any]:
    uid = _resolve_uid(args.get("user_id"))
    shoes = sandbox_store.get_running_shoes(uid) or []
    return {
        "user_id": uid,
        "count": len(shoes),
        "shoes": shoes,
    }


def tool_log_workout_session(args: Dict[str, Any]) -> Dict[str, Any]:
    uid = _resolve_uid(args.get("user_id"))
    distance_km = float(args["distance_km"])
    duration_minutes = float(args["duration_minutes"])
    if distance_km <= 0 or duration_minutes <= 0:
        raise ValueError("distance_km dan duration_minutes harus lebih besar dari 0.")

    duration_s = int(round(duration_minutes * 60.0))
    avg_hr = args.get("avg_hr")
    avg_hr_int = int(avg_hr) if avg_hr is not None else 0
    rpe = max(1, min(10, int(args.get("rpe") or 6)))
    elev = float(args.get("elevation_gain_m") or 0.0)
    title = str(args.get("title") or "Running Session (MCP Log)").strip()
    notes = str(args.get("notes") or "").strip() or None

    pace = SportsEngine.calculate_pace(distance_km, duration_s)
    load = SportsEngine.calculate_training_load(duration_s, rpe=rpe)
    eff = SportsEngine.calculate_aerobic_efficiency(distance_km, duration_s, avg_hr_int) if avg_hr_int > 0 else 0.0
    gap = SportsEngine.calculate_gap(pace, elev, distance_km)

    workout_data: Dict[str, Any] = {
        "title": title,
        "source": "manual",
        "workout_type": "run",
        "distance_km": round(distance_km, 2),
        "duration_seconds": duration_s,
        "elevation_gain_m": elev,
        "avg_pace_min_per_km": pace,
        "avg_hr": avg_hr_int if avg_hr_int > 0 else None,
        "notes": notes,
    }
    metrics_data: Dict[str, Any] = {
        "avg_hr": avg_hr_int if avg_hr_int > 0 else None,
        "training_load": load,
        "aerobic_efficiency": eff,
        "grade_adjusted_pace": gap,
    }
    w_rec, m_rec = sandbox_store.add_actual_workout(uid, workout_data, metrics_data)

    updated_shoe = None
    shoes = sandbox_store.get_running_shoes(uid) or []
    default_shoe = next((s for s in shoes if s.get("is_default") and not s.get("is_retired")), None)
    if default_shoe:
        updated_shoe = sandbox_store.add_shoe_mileage(uid, default_shoe["id"], round(distance_km, 2))

    return {
        "status": "logged",
        "workout": w_rec,
        "metrics": m_rec,
        "updated_default_shoe": updated_shoe,
    }


TOOLS_REGISTRY: List[Dict[str, Any]] = [
    {
        "name": "get_athlete_profile",
        "description": "Ambil profil atlet Goalie (RHR, Max HR, LTHR, target lomba, countdown, Karvonen zones, serta status koneksi Garmin dan Strava).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "user_id": {"type": "string", "description": "Opsional. ID atlet; kosongkan untuk memakai akun pemilik utama."}
            },
        },
        "handler": tool_get_athlete_profile,
    },
    {
        "name": "list_recent_workouts",
        "description": "Ambil riwayat sesi latihan lari terbaru dari store Goalie beserta pace, HR, GAP, training load, dan aerobic efficiency.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "user_id": {"type": "string", "description": "Opsional. ID atlet."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 50, "default": 10},
            },
        },
        "handler": tool_list_recent_workouts,
    },
    {
        "name": "get_health_readiness",
        "description": "Ambil data pemulihan Garmin/HRV dan hitung rasio beban latihan ACWR (7d vs 28d) serta Readiness Score secara deterministik.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "user_id": {"type": "string", "description": "Opsional. ID atlet."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 30, "default": 7},
            },
        },
        "handler": tool_get_health_readiness,
    },
    {
        "name": "get_marathon_plan",
        "description": "Ambil jadwal periodisasi maraton 31 minggu (Base, Build, Taper, cutback, dan sesi strength) sesuai target lomba atlet.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "user_id": {"type": "string", "description": "Opsional. ID atlet."},
                "phase": {"type": "string", "enum": ["Base", "Build", "Taper"], "description": "Opsional filter fase."},
            },
        },
        "handler": tool_get_marathon_plan,
    },
    {
        "name": "calculate_vdot_and_zones",
        "description": "Hitung nilai Jack Daniels VDOT, pace latihan (Easy, Marathon, Threshold, Interval, Rep), dan 5 zona detak jantung Karvonen.",
        "inputSchema": {
            "type": "object",
            "required": ["distance_km", "duration_minutes"],
            "properties": {
                "distance_km": {"type": "number", "description": "Jarak lari dalam kilometer."},
                "duration_minutes": {"type": "number", "description": "Durasi total dalam menit."},
                "resting_hr": {"type": "integer", "description": "Resting HR (bpm)."},
                "max_hr": {"type": "integer", "description": "Max HR (bpm)."},
                "user_id": {"type": "string", "description": "Opsional. ID atlet."},
            },
        },
        "handler": tool_calculate_vdot_and_zones,
    },
    {
        "name": "calculate_weather_pace",
        "description": "Sesuaikan target pace lari terhadap suhu udara (C) dan kelembapan (%) memakai Magnus-Tetens Dew Point dan penalti termal.",
        "inputSchema": {
            "type": "object",
            "required": ["base_pace_sec_per_km", "temp_c", "rh_percent"],
            "properties": {
                "base_pace_sec_per_km": {"type": "number", "description": "Target pace dasar dalam detik per km (contoh: 360 untuk 06:00/km)."},
                "temp_c": {"type": "number", "description": "Suhu udara dalam derajat Celsius."},
                "rh_percent": {"type": "number", "description": "Kelembapan relatif (%) antara 1 sampai 100."},
                "workout_type": {"type": "string", "enum": ["easy", "tempo", "interval", "long_run"], "default": "long_run"},
                "is_heat_acclimatized": {"type": "boolean", "default": True},
                "direct_sunlight": {"type": "boolean", "default": False},
            },
        },
        "handler": tool_calculate_weather_pace,
    },
    {
        "name": "get_running_shoes",
        "description": "Ambil daftar sepatu lari atlet beserta jarak tempuh kumulatif, persentase keausan, dan status pensiun.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "user_id": {"type": "string", "description": "Opsional. ID atlet."},
            },
        },
        "handler": tool_get_running_shoes,
    },
    {
        "name": "log_workout_session",
        "description": "Catat sesi lari baru ke database Goalie beserta kalkulasi pace, GAP, training load, dan penambahan kilometer sepatu default.",
        "inputSchema": {
            "type": "object",
            "required": ["distance_km", "duration_minutes"],
            "properties": {
                "title": {"type": "string", "default": "Running Session (MCP Log)"},
                "distance_km": {"type": "number", "description": "Jarak tempuh lari dalam km."},
                "duration_minutes": {"type": "number", "description": "Durasi lari dalam menit."},
                "avg_hr": {"type": "integer", "description": "Rata-rata detak jantung (bpm)."},
                "rpe": {"type": "integer", "minimum": 1, "maximum": 10, "default": 6},
                "elevation_gain_m": {"type": "number", "default": 0},
                "notes": {"type": "string", "description": "Catatan sesi lari."},
                "user_id": {"type": "string", "description": "Opsional. ID atlet."},
            },
        },
        "handler": tool_log_workout_session,
    },
]

_TOOL_MAP = {t["name"]: t["handler"] for t in TOOLS_REGISTRY}


def handle_request(req: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Process a single MCP JSON-RPC 2.0 request and return the response dict (or None for notifications)."""
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params") or {}

    if method == "notifications/initialized" or req_id is None and str(method or "").startswith("notifications/"):
        return None

    if req_id is None:
        return None

    if method == "initialize":
        client_proto = str(params.get("protocolVersion") or SUPPORTED_PROTOCOL_VERSION)
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": client_proto,
                "capabilities": {
                    "tools": {"listChanged": False},
                    "resources": {"subscribe": False, "listChanged": False},
                },
                "serverInfo": SERVER_INFO,
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        public_tools = [
            {
                "name": t["name"],
                "description": t["description"],
                "inputSchema": t["inputSchema"],
            }
            for t in TOOLS_REGISTRY
        ]
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": public_tools}}

    if method == "tools/call":
        tool_name = params.get("name")
        arguments = params.get("arguments") or {}
        handler = _TOOL_MAP.get(tool_name)
        if not handler:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": f"Unknown tool: {tool_name}"},
            }
        try:
            payload = handler(arguments)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False, indent=2, default=str)}],
                    "structuredContent": payload,
                    "isError": False,
                },
            }
        except Exception as exc:
            err_payload = {"error": str(exc)}
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(err_payload, ensure_ascii=False)}],
                    "isError": True,
                },
            }

    if method == "resources/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "resources": [
                    {
                        "uri": "goalie://athlete/profile",
                        "name": "Goalie Athlete Profile",
                        "description": "Profil fisiologis, HR zones, target lomba, dan status koneksi Garmin/Strava atlet.",
                        "mimeType": "application/json",
                    },
                    {
                        "uri": "goalie://athlete/workouts/recent",
                        "name": "Goalie Recent Workouts",
                        "description": "10 sesi lari terbaru beserta metrik performa.",
                        "mimeType": "application/json",
                    },
                ]
            },
        }

    if method == "resources/read":
        uri = str(params.get("uri") or "")
        if uri == "goalie://athlete/profile":
            data = tool_get_athlete_profile({})
        elif uri == "goalie://athlete/workouts/recent":
            data = tool_list_recent_workouts({"limit": 10})
        else:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": f"Resource not found: {uri}"},
            }
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "contents": [
                    {
                        "uri": uri,
                        "mimeType": "application/json",
                        "text": json.dumps(data, ensure_ascii=False, indent=2, default=str),
                    }
                ]
            },
        }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio() -> None:
    """Run blocking line-delimited JSON-RPC 2.0 MCP loop over stdin/stdout."""
    stdin_stream = sys.stdin.buffer
    stdout_stream = sys.stdout.buffer

    while True:
        raw_line = stdin_stream.readline()
        if not raw_line:
            break
        line = raw_line.decode("utf-8", errors="replace").strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError as exc:
            err_resp = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
            stdout_stream.write((json.dumps(err_resp, ensure_ascii=False) + "\n").encode("utf-8"))
            stdout_stream.flush()
            continue

        if isinstance(req, dict):
            resp = handle_request(req)
            if resp is not None:
                stdout_stream.write((json.dumps(resp, ensure_ascii=False, default=str) + "\n").encode("utf-8"))
                stdout_stream.flush()


if __name__ == "__main__":
    serve_stdio()
