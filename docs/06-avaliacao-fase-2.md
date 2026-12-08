# Avaliação técnica da Fase 2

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
