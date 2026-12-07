---
name: goalie-athlete-coach
description: >-
  Query and analyze real Goalie athlete telemetry (Garmin, Strava, workout history,
  HRV/readiness, running shoes, and 31-week marathon periodization) and run
  deterministic VDOT, Karvonen HRR, ACWR, and weather-adjusted pace math through
  the goalie-athlete-data MCP tools. Use whenever the user asks about their
  running data, readiness, pace targets, shoe wear, marathon schedule, or wants
  to log a workout into Goalie.
---

# Goalie Athlete Data Coach Workflow

When the `goalie-athlete-data` MCP server is active, use its tools as the single source of truth for athlete telemetry and physiological math instead of estimating numbers in prose.

## Core Tools

1. **Atlet & Readiness Overview**:
   - Call `get_athlete_profile` for resting HR, max HR, LTHR, race target, Karvonen HR zones, and Garmin/Strava connection status.
   - Call `get_health_readiness` for 7-day vs 28-day ACWR (`sweet spot` 0.8-1.3) and deterministic Readiness Score.
2. **Riwayat Latihan & Sepatu**:
   - Call `list_recent_workouts` before reviewing pace, heart rate, GAP, aerobic efficiency, or training load trends.
   - Call `get_running_shoes` when checking rotation wear (`wear_pct`) or recommending footwear.
   - Call `log_workout_session` when the athlete asks to record a completed run (updates both athlete workouts and default shoe mileage).
3. **Kalkulasi Deterministik & Periodisasi**:
   - Call `calculate_vdot_and_zones` for VDOT and Jack Daniels training paces (`Easy`, `Marathon`, `Threshold`, `Interval`, `Repetition`).
   - Call `calculate_weather_pace` before giving pace targets in hot or humid conditions.
   - Call `get_marathon_plan` to inspect phases (`Base`, `Build`, `Taper`) and cutback weeks aligned with the athlete profile.

## Output Rules

- Communicate findings concisely in natural Indonesian backed by exact numbers returned by the MCP tools.
- Never compute VDOT, ACWR, Karvonen HR zones, or Magnus-Tetens dew point penalties mentally when a deterministic tool can calculate them.
- Never use the em-dash character in Indonesian text; use commas, parentheses, or standard hyphens (`-`).
