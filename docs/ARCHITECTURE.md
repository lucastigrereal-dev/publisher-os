# Arquitetura do Publisher OS — v2.0

O Publisher OS é um sistema operacional de conteúdo projetado para ser um **sistema modular, escalável e autônomo**. Ele é estruturado em 8 camadas principais, cada uma com responsabilidades bem definidas, garantindo flexibilidade, robustez e a capacidade de integrar novas funcionalidades (skills) sob demanda.

## Visão Geral da Arquitetura de 8 Camadas

O diagrama abaixo ilustra a interação entre as camadas e os serviços de infraestrutura que suportam o sistema.

```mermaid
graph TD
    A[Usuário] --> B(Camada 1: Interface & Comando);
    B --> C(Camada 2: LLM Gateway & Roteamento);
    C --> D(Camada 3: Orquestração & Agentes);
    D --> E(Camada 4: Memória & Contexto);
    D --> F(Camada 5: Coleta & Ingestão);
    D --> G(Camada 6: Vídeo & Edição);
    D --> H(Camada 7: Geração & Design);
    D --> I(Camada 8: Publicação & Feedback);

    subgraph Infraestrutura (Serviços Docker)
        J[Open WebUI] --> B;
        K[LiteLLM] --> C;
        L[Ollama] --> C;
        M[n8n] --> D;
        N[Supabase] --> E;
        O[Redis] --> E;
        P[Qdrant] --> E;
        Q[MinIO] --> E;
        R[ComfyUI] --> H;
        S[Langfuse] --> I;
        T[Metabase] --> I;
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
```

## Detalhamento das Camadas

| Camada | Função Principal | Tecnologias e Skills Chave |
| :--- | :--- | :--- |
| **1. Interface & Comando** | Ponto de entrada para o usuário | `Open WebUI` (cockpit), `API FastAPI` (`publisher-core`), CLI, `Postiz` (publisher multi-plataforma) |
| **2. LLM Gateway & Roteamento** | Gerencia e roteia chamadas para LLMs | `LiteLLM`, `Ollama` (local), `RouteLLM` (futuro) |
| **3. Orquestração & Agentes** | Decompõe missões e coordena a execução | `LangGraph`, `PipelineBuilder`, `CrewAI` (futuro), `n8n` |
| **4. Memória & Contexto** | Armazena e recupera dados e estado | `Supabase` (Postgres), `Redis` (cache/filas), `Qdrant` (vetorial), `MinIO` (objetos) |
| **5. Coleta & Ingestão** | Adquire dados e mídias de fontes externas | `download` (`yt-dlp`), `trends` (`PyTrends`), `footage` (`Pexels API`) |
| **6. Vídeo & Edição** | Processa e manipula vídeo e áudio | `transcribe` (`faster-whisper`), `video` (`FFmpeg`), `tts` (`Kokoro`), `coqui_tts`, `voicecraft` |
| **7. Geração & Design** | Cria conteúdo textual e visual | `content` (`Instructor`), `image` (`html2image`), `ComfyUI`, `Stable Video Diffusion` |
| **8. Publicação & Feedback** | Distribui conteúdo e analisa performance | `publishing` (`Postiz`), `Langfuse` (observabilidade), `Metabase` (BI) |

## Fluxo de uma Missão

1.  O **Usuário** envia uma missão (ex: "cria 3 reels sobre X") via `Open WebUI` ou `API`.
2.  A **Camada 1** recebe a requisição e a envia para o orquestrador.
3.  A **Camada 3** (`Orquestrador`) usa o `PipelineBuilder` para construir um plano de execução (um grafo `LangGraph`).
4.  O grafo é executado, invocando **Skills** das camadas 5, 6 e 7 em sequência.
5.  Durante a execução, as skills usam a **Camada 2** para acessar LLMs e a **Camada 4** para ler/gravar dados.
6.  Ao final, a **Camada 8** é acionada para publicar o conteúdo e registrar métricas.
7.  O **Usuário** acompanha o progresso e os resultados via `Langfuse`, `Metabase` e o cockpit `Open WebUI`.
