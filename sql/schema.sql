CREATE TABLE IF NOT EXISTS jobs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  type TEXT NOT NULL,
  topic TEXT,
  status TEXT DEFAULT 'pending',
  quality_mode TEXT DEFAULT 'BALANCED',
  client_id TEXT DEFAULT 'familia_tigre',
  platforms JSONB DEFAULT '[]',
  result JSONB,
  error TEXT,
  estimated_cost DECIMAL(10,4) DEFAULT 0,
  actual_cost DECIMAL(10,4) DEFAULT 0,
  created_at TIMESTAMPTZ DEFAULT now(),
  started_at TIMESTAMPTZ,
  finished_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS job_steps (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  job_id UUID REFERENCES jobs(id),
  step_name TEXT NOT NULL,
  status TEXT DEFAULT 'pending',
  started_at TIMESTAMPTZ,
  finished_at TIMESTAMPTZ,
  duration_ms INT,
  output JSONB,
  error TEXT
);

CREATE TABLE IF NOT EXISTS outputs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  job_id UUID REFERENCES jobs(id),
  type TEXT NOT NULL,
  platform TEXT,
  file_path TEXT NOT NULL,
  file_size INT,
  thumbnail_path TEXT,
  metadata JSONB,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS content_metrics (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  platform TEXT NOT NULL,
  post_id TEXT,
  post_url TEXT,
  post_type TEXT,
  page_name TEXT,
  views INT DEFAULT 0,
  likes INT DEFAULT 0,
  comments INT DEFAULT 0,
  shares INT DEFAULT 0,
  saves INT DEFAULT 0,
  reach INT DEFAULT 0,
  impressions INT DEFAULT 0,
  engagement_rate DECIMAL(5,2),
  published_at TIMESTAMPTZ,
  measured_at TIMESTAMPTZ DEFAULT now(),
  metadata JSONB
);

CREATE TABLE IF NOT EXISTS instagram_pages (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  page_name TEXT NOT NULL,
  username TEXT NOT NULL,
  ig_user_id TEXT,
  followers INT DEFAULT 0,
  posts_count INT DEFAULT 0,
  bio TEXT,
  is_active BOOLEAN DEFAULT true,
  access_token TEXT,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS editorial_calendar (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  date DATE NOT NULL,
  platform TEXT NOT NULL,
  page_name TEXT,
  post_type TEXT,
  topic TEXT,
  status TEXT DEFAULT 'draft',
  job_id UUID REFERENCES jobs(id),
  output_id UUID REFERENCES outputs(id),
  scheduled_time TIMESTAMPTZ,
  published_at TIMESTAMPTZ,
  notes TEXT,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS llm_costs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  model TEXT NOT NULL,
  provider TEXT,
  input_tokens INT DEFAULT 0,
  output_tokens INT DEFAULT 0,
  cost_usd DECIMAL(10,6) DEFAULT 0,
  job_id UUID REFERENCES jobs(id),
  skill_name TEXT,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS skills_db (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT UNIQUE NOT NULL,
  category TEXT,
  tier TEXT DEFAULT 'core',
  lifecycle TEXT DEFAULT 'experimental',
  enabled BOOLEAN DEFAULT true,
  health TEXT DEFAULT 'green',
  avg_cost DECIMAL(10,4) DEFAULT 0,
  avg_latency_ms INT DEFAULT 0,
  total_runs INT DEFAULT 0,
  success_rate DECIMAL(5,2) DEFAULT 100,
  description TEXT,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS viral_hooks (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  text TEXT NOT NULL,
  type TEXT,
  platform TEXT,
  performance_score DECIMAL(5,2),
  used_count INT DEFAULT 0,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS repost_candidates (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  original_url TEXT NOT NULL,
  platform TEXT NOT NULL,
  original_author TEXT,
  viral_score DECIMAL(5,2),
  views INT,
  engagement_rate DECIMAL(5,2),
  topic TEXT,
  status TEXT DEFAULT 'pending',
  adapted_content JSONB,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS newsletters (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  edition_number INT,
  subject TEXT,
  html_content TEXT,
  status TEXT DEFAULT 'draft',
  recipients INT DEFAULT 0,
  opens INT DEFAULT 0,
  clicks INT DEFAULT 0,
  open_rate DECIMAL(5,2),
  sent_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS newsletter_subscribers (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email TEXT UNIQUE NOT NULL,
  nome TEXT,
  lista TEXT DEFAULT 'principal',
  status TEXT DEFAULT 'active',
  source TEXT,
  subscribed_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS trends (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  termo TEXT NOT NULL,
  volume INT,
  plataforma TEXT,
  nicho TEXT,
  relevancia DECIMAL(5,2),
  detected_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS competitors (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  username TEXT NOT NULL,
  platform TEXT NOT NULL,
  followers INT,
  avg_engagement DECIMAL(5,2),
  top_content JSONB,
  last_scanned TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS prompt_versions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  skill_name TEXT NOT NULL,
  version INT DEFAULT 1,
  prompt_text TEXT NOT NULL,
  performance_score DECIMAL(5,2),
  is_active BOOLEAN DEFAULT true,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS system_config (
  key TEXT PRIMARY KEY,
  value TEXT,
  description TEXT,
  updated_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS trend_signals (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  trend_name TEXT NOT NULL,
  score DECIMAL(10,4) DEFAULT 0,
  platform TEXT,
  source TEXT,
  metadata JSONB,
  detected_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);
CREATE INDEX IF NOT EXISTS idx_jobs_created ON jobs(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_metrics_platform ON content_metrics(platform, measured_at DESC);
CREATE INDEX IF NOT EXISTS idx_calendar_date ON editorial_calendar(date, platform);
CREATE INDEX IF NOT EXISTS idx_costs_created ON llm_costs(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_repost_status ON repost_candidates(status);
CREATE INDEX IF NOT EXISTS idx_trends_detected ON trends(detected_at DESC);
CREATE INDEX IF NOT EXISTS idx_trend_signals_detected ON trend_signals(detected_at DESC);
