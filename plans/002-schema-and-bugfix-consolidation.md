# Plan 002: Full Schema Alignment, Bug Fixes, and Architecture Consolidation

> **Executor instructions**: Follow this plan step by step. Run verification tests before and after fixes, and confirm 100% pass rate and clean frontend build before completion.

## Status
- **Priority**: P0
- **Effort**: L
- **Risk**: MED
- **Depends on**: plans/001-high-leverage-improvements.md
- **Category**: bug | security | schema | tech-debt
- **Planned at**: commit `893eff1`, 2026-12-07
- **Completed at**: 2026-12-07 (132/132 Python unit tests passing, `npm run build` passing)

## Context & Problem
Cross-layer audit (Frontend -> FastAPI -> Pydantic -> Sandbox/SQLite -> Supabase SQL) confirmed:
1. `UserProfileUpdate` defaults `subscription_tier` to `"free"`, silently downgrading paying Pro users on `PUT /api/v1/profile`.
2. `POST /api/v1/auth/biometric` accepts `{}` without `credential_id` or `email` and mints an owner JWT; `POST /api/v1/strava/configure` lacks admin authentication.
3. Frontend calls 404 routes (`/workouts/upload-fit`, `/strava/disconnect`), misreads nested Strava response keys, and sends `force_regenerate` instead of `force` on `GET /api/v1/training/weekly-calendar`.
4. `/golie/manifest.json`, `/golie/sw.js`, `/golie/favicon.ico`, and `/golie/apple-touch-icon.png` are missing from `app/main.py`.
5. Supabase SQL schema (`supabase_schema.sql`) mismatches router/service queries (`planned_workouts` vs `scheduled_workouts`, missing `user_integrations` table, `duration_weeks` vs `total_weeks`, `gap_min_per_km` vs `grade_adjusted_pace`, `actual_workouts` `started_at` NOT NULL).
6. 14 mutating functions in `sandbox_store.py` skip `_persist_store()`, and SQLite `workouts` table in `db_storage.py` is unused.
7. `enterprise.py` retains 4 phantom dummy IDs in `_MEMBER_DIVISIONS`/`_MEMBER_ROLES` and static hardcoded metrics/invoices/notifications.
8. `app/services/sports/weather.py` diverges from `SportsEngine.adjust_pace_for_weather`, and `generate_31_week_marathon_plan` hardcodes static race dates.

## Step-by-step implementation plan
1. **API, Auth, Profile, Strava & Subpath Fixes**:
   - `app/schemas/models.py`, `app/routers/auth.py`, `app/services/strava_service.py`, `app/routers/training.py`, `app/main.py`, `index.html`.
2. **Database Schema & Persistence Alignment**:
   - `supabase_schema.sql`, `docs/migrations/0003_schema_alignment.sql`, `app/services/db_storage.py`, `app/services/sandbox_store.py`, `app/routers/telemetry.py`, `app/routers/training.py`, `app/services/intervals_service.py`.
3. **Clean Enterprise Dummy State & Unify Sports Math**:
   - `app/routers/enterprise.py` (real athlete data, dynamic notifications from telemetry/HRV/ACWR, dynamic billing status, remove phantom dummy IDs).
   - `app/services/sports/weather.py` & `app/services/sports_engine.py` (single canonical formula).
   - `app/services/weekly_calendar_service.py` (dynamic race date formatting & athlete race profile awareness).
4. **Regression Tests & Full Verification**:
   - Write targeted regression tests in `tests/test_schema_and_bugfix_consolidation.py`.
   - Run full `unittest discover` and `npm run build`.
