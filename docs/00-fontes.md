# Fontes

> **Estado atual: os 24 itens foram verificados em fonte primária em 04/08/2026.**
> Todos estão com `"verificado": true`. Nenhum item permanece com conteúdo pendente de redação.

Este documento registra contra o que cada item foi conferido, o que a verificação corrigiu, e o
que continua em aberto.

## Documentos primários consultados

| Documento | Natureza | Link |
|---|---|---|
| Portaria MTE nº 765, de 15 de maio de 2025 (DOU 16/05/2025) | Ato normativo | [PDF oficial](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/seguranca-e-saude-no-trabalho/sst-portarias/2025/portaria-mte-no-765-prorroga-inicio-de-vigencia-cap-1-5-da-nr-01.pdf) |
| Portaria MTE nº 1.419, de 27 de agosto de 2024 | Ato normativo | [PDF oficial](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/seguranca-e-saude-no-trabalho/sst-portarias/2024/portaria-mte-no-1-419-nr-01-gro-nova-redacao.pdf) |
| NR-1, texto consolidado 2025 | Norma regulamentadora | [PDF oficial](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes/nr-01-atualizada-2025-i-1.pdf) |
| MTE, Perguntas e Respostas sobre o capítulo 1.5 da NR-1 (GRO/PGR), maio de 2026 | Documento orientativo oficial | [Página oficial](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/manuais-e-publicacoes/2026/perguntas-e-respostas-gro-pgr-maio-2026) |
| MTE, Guia de informações sobre os Fatores de Riscos Psicossociais Relacionados ao Trabalho, Brasília, 2025 | Documento orientativo oficial | Sem URL oficial estável registrada, ver pendência abaixo |
| MTE, Manual do GRO/PGR da NR-1, 2026 | Documento orientativo oficial | [PDF oficial](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/manuais-e-publicacoes/2026/manual_gro_pgr_da_nr_1.pdf) |
| NR-17, Ergonomia (texto atualizado 2022) | Norma regulamentadora | [PDF oficial](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/arquivos/normas-regulamentadoras/nr-17-atualizada-2022.pdf) |

Distinção que importa e está refletida no campo `fonte` de cada item: **portaria e NR-1 são norma,
perguntas e respostas, guias e manuais são orientação**. O próprio MTE diz que materiais
orientativos "não substituem o exame concreto da conformidade da organização com as obrigações
normativas aplicáveis, nem necessariamente configuram protocolo normativo autônomo".

## O que a verificação corrigiu

Três correções de mérito, além do preenchimento dos cinco itens que estavam vazios.

### 1. A data estava imprecisa (KB-001)

O item afirmava que a Portaria 765/2025 "prorrogou a entrada em vigor para 26 de maio de 2026".
O texto literal do Art. 1º diz outra coisa:

> Prorrogar **até 25 de maio de 2026**, o início da vigência da nova redação do capítulo "1.5
> Gerenciamento de riscos ocupacionais" da Norma Regulamentadora nº 1 (NR-1) [...], aprovada pela
> Portaria MTE nº 1.419, de 27 de agosto de 2024.

A portaria fixa o **fim do prazo prorrogado** em 25/05/2026, de modo que a nova redação passa a
vigorar em 26/05/2026. O efeito prático coincide, mas a redação não, e essa é exatamente a
diferença que gera a confusão vista em várias fontes secundárias, que ora dizem 25 ora dizem 26.
O item passou a registrar as duas coisas. A data de 26/05/2026 está confirmada de forma expressa
pelo MTE no documento de perguntas e respostas.

### 2. A fonte da fase educativa estava errada (KB-002)

O item atribuía o caráter educativo e orientativo à Portaria MTE nº 765/2025. **A Portaria 765/2025
não contém nenhuma disposição sobre fase educativa.** Ela tem dois artigos: um prorroga o prazo, o
outro trata da própria vigência. A atribuição estava incorreta e foi trocada pela comunicação
oficial do MTE de abril de 2025, com ressalva expressa no campo `referencia`.

Esse foi o achado mais relevante da verificação, e é o tipo de erro que sobrevive indefinidamente
quando ninguém abre o documento primário.

### 3. Faltava a ligação com a NR-17 (KB-007, KB-009, KB-016)

A base tratava a identificação de perigos psicossociais como processo isolado dentro da NR-1. O
item 1.5.3.2.1 determina que a organização considere as condições de trabalho **nos termos da
NR-17**, e o MTE detalha que a identificação se dá pela metodologia da Avaliação Ergonômica
Preliminar. Sem isso, a base descrevia corretamente a obrigação e omitia o instrumento.

A NR-17 foi conferida em seguida e gerou quatro itens novos, KB-021 a KB-024.

### 4. O vocabulário da NR-17 não é o mesmo da NR-1 (KB-023)

Descoberta da conferência da NR-17, e é uma armadilha de leitura. **O corpo da NR-17 não usa a
expressão "fatores de risco psicossociais".** O item 17.4.1 fala em "aspectos cognitivos que
possam comprometer a segurança e a saúde do trabalhador", e o 17.4.3 em "exigência cognitiva". A
expressão "aspectos psicossociais do trabalho" aparece apenas no Anexo I, sobre operadores de
checkout, que é setorial.

Quem procurar "psicossocial" no texto da NR-17 e não encontrar pode concluir, erradamente, que a
norma não trata do tema. Ela trata, com outro vocabulário, e é a NR-1 que faz a ponte no item
1.5.3.2.1. O KB-023 registra essa diferença de forma explícita.

Note também que o item 17.3.1.2 é **permissivo** quanto à integração: a AEP "pode ser
contemplada" nas etapas do item 1.5.4 da NR-1. Já o registro da AEP é obrigatório, pelo item
17.3.1.2.1.

## Itens que estavam pendentes e foram resolvidos

| Item | O que estava em aberto | Dispositivo que resolveu |
|---|---|---|
| KB-008 | Existe rol oficial de categorias? | Não há rol taxativo. O Guia do MTE traz "listagem exemplificativa", expressamente não exaustiva, com 13 fatores |
| KB-010 | Há matriz de gradação obrigatória? | Itens 1.5.4.4.2, 1.5.4.4.2.1 e 1.5.4.4.2.2. Não há matriz única, há obrigação de **detalhar em documento** os critérios adotados. Para psicossociais, item 1.5.4.4.5.3 |
| KB-013 | O que a fiscalização examina? | Resposta 21 do MTE: consistência técnica do processo, adequação às condições reais, implementação das medidas e conformidade documental |
| KB-015 | Participação dos trabalhadores e CIPA | Item 1.5.3.3, alíneas a, b e c. A CIPA é via admitida de consulta, não a única exigida |
| KB-018 | Prazo de guarda | Item 1.5.7.3.3.1: histórico das atualizações por **no mínimo 20 anos**. Item 1.5.7.2.1: disponibilidade a trabalhadores, sindicatos e Inspeção do Trabalho |

## A verificação negativa do KB-011

O KB-011 afirma uma ausência, que é mais difícil de comprovar do que uma presença. A verificação
encontrou confirmação **expressa** e não apenas silêncio, na resposta 21 do documento do MTE:

> Até o momento, não há previsão de protocolo operacional único, checklist nacional específico ou
> instrumento padronizado exclusivo para fiscalização de fatores de riscos psicossociais
> relacionados ao trabalho no âmbito da NR-1 e da NR-17 [...]

Atenção à expressão "até o momento": esta é a afirmação mais perecível da base. Se o MTE publicar
um instrumento, KB-011 deixa de valer e os casos G09, G20 e G22 do golden set precisam ser
revistos junto.

## O que continua em aberto

1. **Dois itens sem URL oficial.** KB-002 e KB-008. O primeiro depende de localizar o endereço
   estável da comunicação do MTE de abril de 2025 sobre o caráter educativo; o segundo, do
   endereço oficial do Guia de fatores psicossociais, que foi consultado em cópia espelhada. O
   conteúdo está verificado, o link não.
2. **O Manual do GRO/PGR não foi lido integralmente.** Foi identificado e citado, mas a base não
   extraiu conteúdo dele. É a próxima fonte a explorar, em especial a seção sobre revisão do
   processo de avaliação de riscos, referida pelo próprio MTE.
3. **Os quatro itens de NR-17 não têm cobertura no golden set.** KB-021 a KB-024 foram
   adicionados depois da última execução completa da avaliação, e nenhum caso do conjunto de 25
   os exercita. A `taxa_recuperacao` continua em 100% para os casos existentes, mas os itens
   novos não estão sendo medidos de ponta a ponta.
4. **As métricas publicadas são anteriores a esses quatro itens.** A execução registrada em
   [`04-metricas.md`](./04-metricas.md) rodou com a base de 20 itens. Acrescentar itens muda o
   contexto recuperado e pode mudar respostas.

## Política de revalidação

`verificado: true` não é permanente. Vale a regra de
[`02-base-conhecimento.md`](./02-base-conhecimento.md): alteração normativa relevante rebaixa o
item para `false` até nova conferência. A data desta verificação, 04/08/2026, está em
`data_referencia` em todos os itens.

Vale reforçar um ponto que a verificação não muda: a base agora reflete fielmente as fontes
consultadas, e isso não a torna assessoria. Nora continua orientando sobre o que a norma exige,
sem afirmar conformidade de organização alguma.
