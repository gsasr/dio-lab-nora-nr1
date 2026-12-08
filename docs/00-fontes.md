# Fontes

## Revisão da Fase 2 · 8 de dezembro de 2026

A base preserva 25 itens e as datas de referência originais. O catálogo editorial
[`2026.12.08`](../data/demo.json) define as respostas de referência e as exclusões.
A revisão é válida na interface até 8 de março de 2027, inclusive. Depois disso,
a busca ainda retorna referências e o aplicativo suspende as respostas de referência.
Esse prazo é editorial. A vigência de cada ato vem da respectiva fonte oficial.

| Itens | Conferência e tratamento |
| --- | --- |
| KB-001 a KB-004 | Portarias 765/2025 e 1.419/2024, redação consolidada e orientação do MTE. A vigência em 26/05/2026 foi confirmada na página oficial. KB-002 permanece fora da seleção. A notícia de abril de 2025 voltou a aparecer publicamente, mas o registro histórico não é usado para generalizar o tratamento fiscal. |
| KB-005 a KB-007, KB-009, KB-010 | Texto consolidado da NR-1, capítulos sobre responsabilidades, levantamento, avaliação e documentação. A relação com a organização do trabalho usa a NR-17 e os documentos orientativos quando pertinente. |
| KB-008 | Guia do MTE de abril de 2025, seção de fatores de risco psicossociais. A lista é exemplificativa. |
| KB-011 a KB-013, KB-019 | Perguntas e Respostas do MTE, edição de maio de 2026, especialmente perguntas 19–21. A afirmação sobre checklist é datada e não constitui garantia de disponibilidade futura. KB-012 fica fora do contexto corrente por descrever a janela transitória de 90 dias após 26/05/2026. |
| KB-014 a KB-018, KB-020, KB-025 | NR-1 consolidada. Os localizadores cobrem responsabilidade, participação, documentação, controles e revisão. A numeração retificada foi confrontada com o PDF da Portaria 1.419 disponibilizado pelo MTE, que registra a correção do DOU de 30/07/2025. |
| KB-021 a KB-024 | NR-17, edição consolidada de 2022, com foco nos itens 17.3 e 17.4. Algumas sínteses incluem remissão ao Manual GRO/PGR de 2026. |

Foram reabertos os seis endereços oficiais associados aos itens do JSON e
conferidos os dispositivos das quatro respostas de referência. O Manual GRO/PGR,
usado como fonte complementar no registro histórico, está indexado pelo MTE
na página da NR-1. O conteúdo é consultado como orientação, separado do texto normativo.
[Página oficial da NR-1](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes/nr-1) ·
[Página oficial da NR-17](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes/norma-regulamentadora-no-17-nr-17)

## Registro histórico anterior à Fase 2

> **Estado atual: 24 dos 25 itens verificados em fonte primária, entre 04 e 11/08/2026.**
> O KB-002 foi **rebaixado para `verificado: false`** em 11/08/2026, quando se descobriu que a
> fonte dele saiu do ar público. Ver a seção sobre isso.

Este documento registra contra o que cada item foi conferido, o que a verificação corrigiu, e o
que continua em aberto.

## Documentos primários consultados

| Documento | Natureza | Link |
|---|---|---|
| Portaria MTE nº 765, de 15 de maio de 2025 (DOU 16/05/2025) | Ato normativo | [PDF oficial](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/seguranca-e-saude-no-trabalho/sst-portarias/2025/portaria-mte-no-765-prorroga-inicio-de-vigencia-cap-1-5-da-nr-01.pdf) |
| Portaria MTE nº 1.419, de 27 de agosto de 2024 | Ato normativo | [PDF oficial](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/seguranca-e-saude-no-trabalho/sst-portarias/2024/portaria-mte-no-1-419-nr-01-gro-nova-redacao.pdf) |
| NR-1, texto consolidado 2025 | Norma regulamentadora | [PDF oficial](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes/nr-01-atualizada-2025-i-1.pdf) |
| MTE, Perguntas e Respostas sobre o capítulo 1.5 da NR-1 (GRO/PGR), maio de 2026 | Documento orientativo oficial | [Página oficial](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/manuais-e-publicacoes/2026/perguntas-e-respostas-gro-pgr-maio-2026) |
| MTE, Guia de informações sobre os Fatores de Riscos Psicossociais Relacionados ao Trabalho, 24 de abril de 2025 | Documento orientativo oficial | [PDF oficial](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes/guia-nr-01-revisado.pdf) |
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

## O que o Manual do GRO/PGR acrescentou

O Manual de Interpretação e Aplicação do capítulo 1.5 da NR-1, de 2026, foi lido em 07/08/2026.
São 140 páginas de documento orientativo, e ele mesmo declara o próprio limite:

> Este Manual não substitui o texto legal da NR-1. Em caso de dúvida ou divergência
> interpretativa, prevalece sempre o texto oficial publicado no Diário Oficial da União.

Isso reforça a distinção já registrada acima entre norma e orientação, e é o motivo de o campo
`fonte` dos itens afetados citar a NR-17 ou a NR-1 primeiro, e o Manual em seguida.

**A URL oficial do Guia estava dentro dele.** O Manual cita o endereço do Guia de fatores
psicossociais e informa a data exata de publicação, 24 de abril de 2025. Isso fechou a pendência
de URL do KB-008, que vinha sendo consultado em cópia espelhada. Vale como método: quando falta o
link oficial de um documento, o caminho mais confiável é procurá-lo citado em outro documento
oficial, e não em busca aberta.

**Quatro itens ganharam precisão:**

| Item | O que o Manual acrescentou |
|---|---|
| KB-021 | A AEP pode ser registrada diretamente no PGR (inventário e plano de ação) **ou** em documento específico, conforme o contexto da organização |
| KB-022 | A AET tem etapas obrigatórias no item 17.3.3 e exige relatório específico, pelo item 17.3.7 |
| KB-023 | O item 17.1.1.1 estrutura as condições de trabalho em **cinco áreas**, e os fatores psicossociais entram pela primeira, organização do trabalho |
| KB-008 | URL oficial e data exata de publicação do Guia |

**Um item novo, KB-025**, sobre quando a avaliação de riscos precisa ser revista: a cada dois anos
ou nas seis situações do item 1.5.4.4.6 da NR-1, com prazo de até três anos para organizações
certificadas em sistema de gestão de SST. Era a seção que o próprio MTE indicava como leitura
recomendada nas perguntas e respostas, e a base não tinha nada sobre periodicidade de revisão.

Nada no Manual contradisse item algum da base. As mudanças foram de detalhamento, não de correção.

## O KB-002 perdeu a fonte, e por isso foi rebaixado

Tentativa de fechar a última pendência de URL, em 11/08/2026. O endereço da comunicação do MTE de
abril de 2025 sobre o caráter educativo responde HTTP 200, mas abrir a página no navegador devolve:

> Conteúdo Restrito. É necessário autenticar para visualizar essa página.

A notícia saiu do ar público. Isso não é detalhe de link quebrado: o KB-002 afirmava que o período
entre maio de 2025 e maio de 2026 teve caráter educativo e orientativo, e essa afirmação **não tem
fonte oficial acessível**. Os documentos que continuam públicos, perguntas e respostas e Manual,
tratam do caráter orientativo apenas do período de 90 dias posterior a 26/05/2026, que é o KB-012.

O que foi feito, em vez de manter o item como estava:

- `verificado` rebaixado para `false`, e a contagem na interface passou a mostrar 24 de 25;
- o conteúdo foi reescrito para separar o que continua verificável do que não é. A data original
  de 26/05/2025 é verificável: o Art. 4º da Portaria 1.419/2024 fixa vigência em 270 dias após a
  publicação de 28/08/2024. A caracterização como fase educativa recebeu o marcador
  `[NÃO CONFIRMADO EM FONTE ACESSÍVEL]` e a instrução de tratá-la como contexto histórico, não
  como fundamento;
- a `fonte` passou a apontar para as duas portarias, que são o que de fato sustenta o item.

Vale como caso: a política de atualização deste projeto previa rebaixar item por **alteração
normativa**. Este foi rebaixado por outro motivo, o desaparecimento da fonte, que não estava
previsto e agora está registrado.

## A retificação da Portaria 1.419 corrige a numeração de dois itens

Descoberta ao reler a Portaria 1.419/2024 completa. Há uma retificação publicada no DOU de
30/07/2025 que corrige dois números de subitem:

| Onde se lia | Leia-se |
|---|---|
| 1.5.4.2.1.3 (levantamento preliminar na identificação) | 1.5.4.2.1.4 |
| 1.5.4.4.5.1 (prazo de 3 anos para certificadas) | **1.5.4.4.6.1** |

O segundo importa diretamente: é o dispositivo citado pelo KB-025. **O texto consolidado da NR-1
publicado no portal ainda traz a numeração antiga**, com dois subitens numerados 1.5.4.2.1.3 e com
o prazo de certificação em 1.5.4.4.5.1. O KB-025 passou a citar 1.5.4.4.6.1, com nota explicando a
divergência.

Isso reforça um ponto do projeto: consultar o texto consolidado não basta, porque ele pode estar
atrás da última retificação publicada. Retificação em DOU é fonte primária e precisa ser conferida
junto com o ato original.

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

1. **O KB-002 perdeu a fonte.** Rebaixado para `verificado: false`. A caracterização do período
   entre maio de 2025 e maio de 2026 como fase educativa dependia de comunicação do MTE que hoje
   está atrás de autenticação. Ver a seção abaixo.
2. **Os quatro itens de NR-17 não têm cobertura no golden set.** KB-021 a KB-024 foram
   adicionados depois da última execução completa da avaliação, e nenhum caso do conjunto de 25
   os exercita. A `taxa_recuperacao` continua em 100% para os casos existentes, mas os itens
   novos não estão sendo medidos de ponta a ponta.
3. **As métricas publicadas são anteriores a esses quatro itens.** A execução registrada em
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
