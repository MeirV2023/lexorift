-- ============================================================================
-- LEXORIFT · Supabase (EU Region, e.g. Frankfurt eu-central-1) Schema
-- Stores voluntary Google (Gmail) user profiles, GDPR newsletter opt-in flag,
-- synced FSRS-5 memory states, gameplay progress, and personal Anki decks.
-- ============================================================================

CREATE TABLE IF NOT EXISTS public.lexorift_users (
  google_sub TEXT PRIMARY KEY,
  email TEXT NOT NULL UNIQUE,
  display_name TEXT DEFAULT '',
  avatar_url TEXT DEFAULT '',

  -- Separate explicit GDPR Art. 6(1)(a) consent for email updates/newsletters
  marketing_opt_in BOOLEAN NOT NULL DEFAULT FALSE,
  marketing_opt_in_at TIMESTAMPTZ,

  -- First-touch marketing attribution (Reddit, TikTok, YouTube Shorts, Telegram, etc.)
  utm_source TEXT DEFAULT 'direct',
  utm_medium TEXT DEFAULT 'none',
  utm_campaign TEXT DEFAULT '',
  referrer_host TEXT DEFAULT '',

  -- Pilot summary metrics
  native_lang TEXT DEFAULT 'ru',
  target_lang TEXT DEFAULT 'de',
  high_score INTEGER NOT NULL DEFAULT 0,
  learned_count INTEGER NOT NULL DEFAULT 0,
  streak_days INTEGER NOT NULL DEFAULT 1,

  -- Cloud backups (JSONB)
  fsrs_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  progress_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  anki_decks_json JSONB NOT NULL DEFAULT '[]'::jsonb,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  last_login_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Enable Row Level Security with no public anon policy:
-- Only Vercel Serverless Functions using SUPABASE_SERVICE_ROLE_KEY (`sb_secret_...`) can read/write.
ALTER TABLE public.lexorift_users ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON TABLE public.lexorift_users FROM anon, authenticated;
GRANT USAGE ON SCHEMA public TO service_role;
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE public.lexorift_users TO service_role;

-- Idempotent migration for existing deployments (adds UTM attribution columns safely):
ALTER TABLE public.lexorift_users ADD COLUMN IF NOT EXISTS utm_source TEXT DEFAULT 'direct';
ALTER TABLE public.lexorift_users ADD COLUMN IF NOT EXISTS utm_medium TEXT DEFAULT 'none';
ALTER TABLE public.lexorift_users ADD COLUMN IF NOT EXISTS utm_campaign TEXT DEFAULT '';
ALTER TABLE public.lexorift_users ADD COLUMN IF NOT EXISTS referrer_host TEXT DEFAULT '';

CREATE INDEX IF NOT EXISTS idx_lexorift_users_email ON public.lexorift_users (email);
CREATE INDEX IF NOT EXISTS idx_lexorift_users_marketing ON public.lexorift_users (marketing_opt_in)
  WHERE marketing_opt_in = TRUE;
CREATE INDEX IF NOT EXISTS idx_lexorift_users_utm ON public.lexorift_users (utm_source, utm_campaign);

-- Quick GDPR export query for users who explicitly opted into newsletters:
-- SELECT email, display_name, native_lang, target_lang, utm_source, utm_campaign, marketing_opt_in_at
-- FROM public.lexorift_users
-- WHERE marketing_opt_in = TRUE
-- ORDER BY marketing_opt_in_at DESC;

-- Quick Funnel Attribution query (signups & opt-ins by channel / campaign):
-- SELECT COALESCE(utm_source, 'direct') AS source,
--        COALESCE(utm_campaign, '') AS campaign,
--        COUNT(*) AS signups,
--        COUNT(*) FILTER (WHERE marketing_opt_in) AS newsletter_optins,
--        ROUND(AVG(learned_count), 1) AS avg_learned_words
-- FROM public.lexorift_users
-- GROUP BY 1, 2
-- ORDER BY signups DESC;

-- ============================================================================
-- Permanent TTS Audio Storage Bucket (auto-created by api/_lib/tts-storage.js,
-- also safe to pre-create idempotently via SQL)
-- ============================================================================
INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES (
  'tts-audio',
  'tts-audio',
  FALSE,
  2097152,
  ARRAY['audio/wav', 'audio/x-wav', 'audio/mpeg', 'audio/ogg']
)
ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- Player Survey & Feedback Responses (POST /api/survey)
-- ============================================================================
CREATE TABLE IF NOT EXISTS public.lexorift_survey_responses (
  id BIGSERIAL PRIMARY KEY,
  rating SMALLINT CHECK (rating IS NULL OR (rating >= 1 AND rating <= 5)),
  liked_tags TEXT[] NOT NULL DEFAULT '{}',
  liked_text TEXT NOT NULL DEFAULT '',
  disliked_tags TEXT[] NOT NULL DEFAULT '{}',
  disliked_text TEXT NOT NULL DEFAULT '',
  wish_tags TEXT[] NOT NULL DEFAULT '{}',
  wish_text TEXT NOT NULL DEFAULT '',
  contact TEXT NOT NULL DEFAULT '',
  google_sub TEXT,
  ui_lang TEXT NOT NULL DEFAULT 'ru',
  target_lang TEXT NOT NULL DEFAULT 'de',
  device_type TEXT NOT NULL DEFAULT 'desktop',
  learned_count INTEGER NOT NULL DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER TABLE public.lexorift_survey_responses ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON TABLE public.lexorift_survey_responses FROM anon, authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE public.lexorift_survey_responses TO service_role;
GRANT USAGE, SELECT ON SEQUENCE public.lexorift_survey_responses_id_seq TO service_role;

CREATE INDEX IF NOT EXISTS idx_lexorift_survey_created_at
  ON public.lexorift_survey_responses (created_at DESC);

INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES (
  'survey-responses',
  'survey-responses',
  FALSE,
  262144,
  ARRAY['application/json']
)
ON CONFLICT (id) DO NOTHING;
