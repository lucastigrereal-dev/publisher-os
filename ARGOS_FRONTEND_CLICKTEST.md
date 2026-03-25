# ARGOS Frontend Click Test

## Roteiro visual ponta a ponta

### 1. Social Accounts

- abrir `Social Accounts`
- confirmar se existe `ARGOS Test Account`
- verificar:
  - plataforma
  - followers
  - IG User ID

### 2. Posts

- abrir `Posts`
- confirmar se o post de teste aparece na lista
- para criar outro:
  - selecionar a conta
  - preencher `Caption`
  - opcionalmente `Media URL`
  - clicar `Criar post`

### 3. Approval Queue

- abrir `Approval Queue`
- se houver post em `draft`, ele deve aparecer
- testar:
  - escolher data/hora
  - clicar `Aprovar e agendar`
- resultado esperado:
  - o item sai da approval queue
  - vai para o fluxo de fila/publicacao

### 4. Fila Publicacao

- abrir `Fila Publicacao`
- confirmar:
  - titulo `Fila ARGOS`
  - conta social visivel
  - status do post
  - origem `argos`
- se o post estiver `scheduled`:
  - clicar `Enfileirar agora`
- se houver varios:
  - clicar `Publicar tudo`

### 5. Fila Publicacao apos enqueue

- verificar se aparece status operacional do job:
  - `waiting`
  - `processing`
  - `completed`
  - ou erro
- no teste fake atual, o esperado e erro de token invalido

### 6. Analytics

- abrir `Analytics`
- verificar se a primeira faixa carrega:
  - KPIs
  - grafico semanal
  - ranking
- se nao houver metricas reais, a pagina usa fallback visual

### 7. Mission Control

- voltar para `/`
- confirmar se o cockpit continua navegavel com o dominio ARGOS sem quebrar o resto

## Fluxo ideal de teste

- `Social Accounts`
- `Posts`
- `Approval Queue`
- `Fila Publicacao`
- `Analytics`

## O que conta como sucesso agora

- navegacao funciona
- conta aparece
- post aparece
- aprovacao funciona
- enqueue funciona
- fila mostra job/erro
- analytics abre sem quebrar

## O que e esperado falhar no teste fake

- publicacao real no Instagram
- motivo: token fake
