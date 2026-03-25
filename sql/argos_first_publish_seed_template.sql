-- ARGOS first real publish template
-- Substitua os valores marcados antes de executar.

-- 1. Conta social
INSERT INTO social_accounts (
  platform,
  name,
  ig_user_id,
  access_token,
  followers_count
) VALUES (
  'instagram',
  'NOME_DA_CONTA',
  'IG_USER_ID_AQUI',
  'ACCESS_TOKEN_AQUI',
  0
)
RETURNING id;

-- 2. Post de teste
-- Troque SOCIAL_ACCOUNT_UUID_AQUI pelo id retornado acima.
INSERT INTO posts (
  account_id,
  caption,
  media_url,
  media_type,
  format,
  status,
  metadata
) VALUES (
  'SOCIAL_ACCOUNT_UUID_AQUI',
  'Post de teste controlado do ARGOS',
  'https://URL_PUBLICA_DA_IMAGEM_OU_VIDEO',
  'IMAGE',
  'single',
  'scheduled',
  '{"source":"argos-first-test"}'::jsonb
)
RETURNING id;
