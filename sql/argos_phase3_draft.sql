-- ARGOS Phase 3 Draft
-- Draft aditivo: nao substitui o schema atual.
-- Objetivo: preparar o dominio de publicacao real do ARGOS sem quebrar o Publisher OS atual.

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'post_status') THEN
    CREATE TYPE post_status AS ENUM ('draft', 'scheduled', 'publishing', 'published', 'failed');
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'post_format') THEN
    CREATE TYPE post_format AS ENUM ('single', 'carousel', 'reel', 'story');
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'account_platform') THEN
    CREATE TYPE account_platform AS ENUM ('instagram', 'tiktok', 'youtube', 'threads');
  END IF;
END $$;

CREATE TABLE IF NOT EXISTS social_accounts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  platform account_platform NOT NULL,
  name VARCHAR(100) NOT NULL,
  ig_user_id VARCHAR(50) UNIQUE,
  access_token TEXT,
  token_expires_at TIMESTAMPTZ,
  followers_count INTEGER DEFAULT 0,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS posts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  account_id UUID NOT NULL REFERENCES social_accounts(id),
  job_id UUID REFERENCES jobs(id),
  output_id UUID REFERENCES outputs(id),
  caption TEXT,
  media_url TEXT,
  media_type VARCHAR(20),
  format post_format DEFAULT 'single',
  status post_status DEFAULT 'draft',
  scheduled_at TIMESTAMPTZ,
  published_at TIMESTAMPTZ,
  worker_job_id VARCHAR(64),
  ig_post_id VARCHAR(50),
  ig_container_id VARCHAR(50),
  brand_guard_score FLOAT,
  hook_type VARCHAR(50),
  metadata JSONB DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS post_metrics (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  post_id UUID NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
  account_id UUID NOT NULL REFERENCES social_accounts(id),
  reach INTEGER DEFAULT 0,
  impressions INTEGER DEFAULT 0,
  likes INTEGER DEFAULT 0,
  comments INTEGER DEFAULT 0,
  shares INTEGER DEFAULT 0,
  saves INTEGER DEFAULT 0,
  engagement_rate FLOAT GENERATED ALWAYS AS (
    CASE WHEN reach > 0 THEN ((likes + comments + shares + saves)::FLOAT / reach * 100)
    ELSE 0 END
  ) STORED,
  collected_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_posts_account_status ON posts(account_id, status);
CREATE INDEX IF NOT EXISTS idx_posts_scheduled ON posts(scheduled_at) WHERE status = 'scheduled';
CREATE INDEX IF NOT EXISTS idx_posts_published ON posts(published_at DESC) WHERE status = 'published';
CREATE INDEX IF NOT EXISTS idx_post_metrics_post ON post_metrics(post_id);
CREATE INDEX IF NOT EXISTS idx_post_metrics_account ON post_metrics(account_id);
CREATE INDEX IF NOT EXISTS idx_post_metrics_collected ON post_metrics(collected_at DESC);
