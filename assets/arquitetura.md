# Arquitetura da Nora

## Demonstração pública

```mermaid
flowchart LR
    A[Pergunta ou cenário] --> B{Limites da consulta}
    B -->|Consulta restrita| X[Recusa ou esclarecimento]
    B -->|Consulta elegível| C[Recuperação lexical no navegador]
    D[(Base pública versionada)] --> C
    C --> E[Seleção de resposta de referência]
    F[Catálogo editorial] --> E
    E --> G{Data e citações válidas?}
    G -->|Sim| H[Resposta e fontes oficiais]
    G -->|Não| I[Abstenção e referências recuperadas]
    H --> J[Revisão profissional]
```

A interface estática é servida pelo GitHub Pages. Recuperação, seleção e validação rodam no navegador. A trilha abaixo é o modo generativo opcional, que roda localmente e tem avaliação própria.


## Fluxo principal

```mermaid
flowchart TD
    A[Usuário] -->|pergunta| B[app.py, interface Streamlit]
    B --> C[agente.responder]
    C --> D[base.buscar<br/>busca lexical, sem embeddings]
    D --> E[(data/base_normativa.json<br/>25 itens KB-XXX)]
    E --> D
    D -->|top k itens| F[agente.montar_contexto]
    F --> G[backends.LLMBackend.generate]
    G --> H{NORA_BACKEND}
    H -->|ollama| I[OllamaBackend<br/>modelo local]
    H -->|api| J[APIBackend<br/>OpenAI-compatible]
    I --> K[Resposta do modelo]
    J --> K
    K --> L[limpar_resposta<br/>remove bloco de raciocínio]
    L --> M{começa com REC:?}
    M -->|sim| N[Recusa marcada<br/>recusou = True]
    M -->|não| O[Resposta com citações KB-XXX]
    N --> B
    O --> B
```

## Trilha de avaliação

```mermaid
flowchart LR
    A[(data/golden_set.jsonl<br/>25 casos)] --> B[eval.py]
    B --> C[agente.responder]
    C --> B
    B --> D[taxa_citacao_valida]
    B --> E[taxa_recusa_correta]
    B --> F[taxa_correcao_premissa]
    D --> G[out/eval_report.md]
    E --> G
    F --> G
    H[(data/base_normativa.json)] --> I[check_fontes.py]
    A --> I
    I --> J{integridade OK?}
    J -->|não| K[exit 1, lista de problemas]
    J -->|sim| L[exit 0, base publicável]
```

## Componentes

| Componente | Arquivo | Responsabilidade |
|---|---|---|
| Interface | `src/app.py` | Chat, histórico de sessão, exibição dos ids recuperados, painel de estado da base |
| Orquestração | `src/agente.py` | System prompt, montagem de contexto, detecção de recusa |
| Recuperação | `src/base.py` | Carga da base e busca lexical com pesos por campo |
| Modelo | `src/backends.py` | Abstração sobre Ollama local e API compatível com OpenAI |
| Avaliação | `src/eval.py` | Execução do golden set e cálculo das três métricas |
| Integridade | `src/check_fontes.py` | Validação estrutural da base antes de publicar |
