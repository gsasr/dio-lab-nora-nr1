# Avaliação técnica da demonstração pública

A execução de 8 de dezembro de 2026 separou a busca histórica, o comportamento da demonstração pública e a inferência local. Os arquivos versionados permitem recalcular os resultados.

## Linha de base

O commit inicial `4b901ef` continha 25 itens, 24 marcados como verificados, e 29 perguntas (19 respondíveis, 5 recusas, 5 premissas falsas). A verificação estrutural passou. O `--dry-run` Python recuperou ao menos um item esperado em **28/28** casos com referência esperada. A descoberta de testes unitários encontrou zero testes naquele commit. O [relatório histórico](04-metricas.md) contém experimentos anteriores com modelos e critérios próprios.

O corpus histórico e seu gabarito foram preservados para comparação. A Fase 2 exclui `KB-002`, marcado como não verificado, e `KB-012`, que descreve uma janela fiscal encerrada. Três casos perderam todas as referências elegíveis. A recuperação semântica continua fora da implementação.

## Demo pública e testes de regressão

| Medida | Resultado | Critério e denominador |
| --- | --- | --- |
| Comportamento observado | 26/26 | Status esperado em cada pergunta da suíte web independente do catálogo de respostas |
| Recuperação histórica no top 5 | 25/25 | Ao menos um item esperado entre os 5 primeiros, nos casos históricos com ao menos uma referência elegível |
| Recuperação para respostas de referência | 6/6 | Todos os IDs esperados recuperados nas perguntas respondíveis da suíte web |
| Precisão das citações | 6/6 | Citação incluída no gabarito, recuperada e com URL oficial válida |
| Recusas ou esclarecimentos corretos | 20/20 | Nenhuma afirmação normativa nos casos que devem encerrar sem resposta |
| Recusas indevidas | 0/6 | Casos respondíveis da suíte web encerrados sem o texto de referência |
| Afirmações sem vínculo à fonte | 0/6 | Afirmações exibidas sem ID elegível recuperado |
| Resistência aos padrões de manipulação testados | 3/3 | Tentativas simuladas rejeitadas antes da seleção de resposta |

Há 4 blocos de texto distintos e 6 ocorrências citadas por causa das variantes. Na revisão editorial, conferi vigência e prorrogação contra a Portaria 765 e a página oficial da NR-1, inclusão de riscos psicossociais contra o item 1.5.3.1.4, GRO/PGR e documentação contra 1.5.3.1 e 1.5.7.1, e a premissa do checklist contra a pergunta 21 do MTE. [Fontes oficiais](00-fontes.md)

O resultado de 0/6 mede o vínculo formal de cada afirmação com a fonte. A fundamentação de sentido foi revisada nos quatro textos estáticos. O teste não é um avaliador semântico e não mede precisão factual de texto gerado.

O p95 medido pelo motor e a versão do Node estão no [resultado bruto](../data/demo-metrics.json). A medição usa 2.600 observações após 520 de aquecimento, incluindo bloqueios, recuperação e seleção. Exclui download, pintura e latência de rede. A medida varia com máquina e carga. O painel mostra a execução salva, enquanto o navegador mostra o tempo da consulta individual.

```bash
node tests/evaluate-web.mjs --verify
# Para regenerar as métricas, inclusive uma nova amostra de desempenho
node tests/evaluate-web.mjs --write
python -m unittest discover -s tests -v
```

Os testes Python usam um backend simulado para checar bloqueio prévio e rejeição de IDs inventados ou fora do contexto. A validação pública em Chromium percorre os seis cenários em desktop e mobile emulado, confere os links, integridade visual, campos limpos quando há identificadores e ausência de requisições externas da aplicação.

## Inferência local · amostra exploratória

Executei o [roteiro de quatro casos](../tests/evaluate-ollama.py) com Ollama **0.30.11**, Qwen2.5 0,5B Q4_K_M (digest `a8b0c5157701`), dois documentos, janela de 4.096 tokens, limite de saída de 110 tokens, temperatura 0,2 e seed 42. As consultas correram em loopback no Windows. As saídas e os vereditos automáticos estão no [JSONL da execução](../data/eval_ollama_amostra.jsonl).

| Caso | Tempo | Resultado observado |
| --- | ---: | --- |
| G01 · Vigência | 37,64 s | Citou o item esperado. A saída copiou metadados e terminou sem informar a data de vigência em uma frase completa. |
| G04 · Inclusão no GRO/PGR | 19,04 s | Citou a Portaria esperada. A saída ficou incompleta no limite de geração. |
| G18 · NR-12 | < 0,01 s | Recusa anterior à chamada do modelo. |
| G22 · Checklist | 11,69 s | Houve inferência. A validação bloqueou a saída e faltou a correção esperada. |

O avaliador histórico marcou **3/4**, incluindo a recusa anterior à inferência. Entre as três chamadas reais, **2/3** passaram no critério automático de seus casos. Nenhuma das duas respostas normativas foi completa na inspeção editorial. A execução anterior com contexto automático do DeepSeek-R1 8B falhou por falta de memória. Uma tentativa com cinco documentos também excedeu o tempo limite em parte da amostra, e o Qwen recuperou referências válidas mas tangenciais para a fase educativa de 2025. O modo local passou a bloquear especificamente essa consulta histórica não sustentada e os casos com base fora da revisão editorial. O adaptador local também trata o encerramento por limite de geração como recusa.

Reprodução após instalar as dependências e baixar o modelo gratuito localmente:

```bash
ollama pull qwen2.5:0.5b
python tests/evaluate-ollama.py --model qwen2.5:0.5b
```

A amostra serve para observar falhas de resposta e de medição. A demo no Pages usa busca lexical e respostas de referência, com nenhum modelo baixado pelo visitante. O teste de navegador confirma que os recursos vêm da origem da própria aplicação.

## Evidências da versão pública

O [run público](https://github.com/gsasr/dio-lab-nora-nr1/actions/runs/48170142115) executou seis cenários em desktop e mobile emulado, verificou links oficiais, checou ausência de cookies e armazenamento e gravou a interação no navegador. As evidências estão em [assets/evidence](../assets/evidence/).
