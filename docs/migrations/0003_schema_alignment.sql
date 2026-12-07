-- ==========================================================
-- GOALIE SCHEMA ALIGNMENT MIGRATION (0003_schema_alignment.sql)
-- Aligns Supabase DDL with Python routers, Strava/Intervals integrations, and GAP telemetry
-- ==========================================================

-- 1. User Integrations table (Strava & Intervals OAuth/Token storage)
CREATE TABLE IF NOT EXISTS public.user_integrations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    provider TEXT NOT NULL CHECK (provider IN ('strava', 'garmin', 'intervals')),
    external_user_id TEXT,
    access_token TEXT NOT NULL,
    refresh_token TEXT,
    raw_data JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, provider)
);

-- 2. Planned Workouts table matching TrainingEngine / Intervals sync queries
CREATE TABLE IF NOT EXISTS public.planned_workouts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    training_plan_id UUID NOT NULL REFERENCES public.training_plans(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    description TEXT,
    workout_type TEXT DEFAULT 'run',
    sport_type TEXT DEFAULT 'run',
    scheduled_date DATE NOT NULL,
    target_distance_km NUMERIC(6, 2),
    target_pace_min_per_km NUMERIC(5, 2),
    completed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 3. Align training_plans, actual_workouts, and activity_metrics columns
ALTER TABLE IF EXISTS public.training_plans
    ADD COLUMN IF NOT EXISTS total_weeks INTEGER;

ALTER TABLE IF EXISTS public.actual_workouts
    ADD COLUMN IF NOT EXISTS external_activity_id TEXT,
    ADD COLUMN IF NOT EXISTS notes TEXT;

ALTER TABLE IF EXISTS public.actual_workouts
    DROP CONSTRAINT IF EXISTS actual_workouts_source_check;
ALTER TABLE IF EXISTS public.actual_workouts
    ADD CONSTRAINT actual_workouts_source_check
    CHECK (source IN ('manual', 'fit', 'gpx', 'tcx', 'garmin', 'garmin_connect', 'garmin_connect_direct', 'strava', 'intervals'));

ALTER TABLE IF EXISTS public.subscriptions
    DROP CONSTRAINT IF EXISTS subscriptions_plan_check;
ALTER TABLE IF EXISTS public.subscriptions
    ADD CONSTRAINT subscriptions_plan_check
    CHECK (plan IN ('free', 'monthly', 'annual', 'full', 'byok'));

CREATE UNIQUE INDEX IF NOT EXISTS idx_actual_workouts_user_ext_id
    ON public.actual_workouts(user_id, external_id) WHERE external_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_planned_workouts_user_date
    ON public.planned_workouts(user_id, scheduled_date);

-- 4. RLS Policies for new tables
ALTER TABLE public.user_integrations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.planned_workouts ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "Users can manage own integrations" ON public.user_integrations;
CREATE POLICY "Users can manage own integrations" ON public.user_integrations FOR ALL USING (auth.uid() = user_id);

DROP POLICY IF EXISTS "Users can manage own planned workouts" ON public.planned_workouts;
CREATE POLICY "Users can manage own planned workouts" ON public.planned_workouts FOR ALL USING (auth.uid() = user_id);
