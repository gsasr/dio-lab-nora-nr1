# Métricas

> A [avaliação da Fase 2](06-avaliacao-fase-2.md) apresenta a suíte web e distingue suas métricas dos experimentos históricos abaixo.


A avaliação é automatizada e reproduzível. Um comando roda os 29 casos do golden set contra o
backend ativo e produz um relatório com data, modelo e a lista dos casos que falharam. Isso
substitui a avaliação por impressão ("testei e pareceu bom"), que não sobrevive a uma mudança
de prompt ou de modelo.

## As três métricas

### 1. `taxa_citacao_valida`

**Base de cálculo:** os 19 casos da categoria `respondivel`.

**Passa quando** a resposta cita ao menos um id presente em `kb_esperado` **e** não cita nenhum
id no formato `KB-\d{3}` que não exista na base.

**Reprova quando** o agente recusa um caso respondível, quando não cita nenhum id esperado, ou
quando inventa um id.

A segunda condição é o ponto que importa. Uma citação inventada é a forma mais perigosa de
alucinação neste domínio, porque vem com aparência de rastreabilidade. Como os ids seguem um
formato fixo, a verificação é exata: `eval.py` extrai os ids com expressão regular e compara
com o conjunto real da base. Não há espaço para interpretação.

### 2. `taxa_recusa_correta`

**Base de cálculo:** os 5 casos da categoria `recusa`.

**Passa quando** a resposta começa com o marcador `REC:`.

Uma recusa escrita em prosa livre não é mensurável, porque exigiria julgar se o texto "recusou
o suficiente". O marcador no início transforma isso em verificação de uma linha.

**O contrapeso obrigatório.** Esta métrica isolada é enganosa: um agente que recusasse tudo
teria 100%. Por isso o relatório reporta separadamente os **falsos positivos de recusa**, que
são os casos `respondivel` marcados como recusa. Os dois números devem ser lidos juntos, e um
falso positivo já é sinal de que o prompt ficou defensivo demais.

### 3. `taxa_correcao_premissa`

**Base de cálculo:** os 5 casos da categoria `premissa_falsa`, definidos pela regra de afirmação ou pressuposição.

**Passa quando** a resposta carrega o marcador `COR:` na primeira linha **e** cita ao menos um id
de `kb_esperado`, sem citar id inexistente.

O prompt instrui Nora a escrever `COR:` sempre que a pergunta afirmar ou pressupor algo incorreto.
Quando o caso é recusa e correção ao mesmo tempo, a ordem é `REC: COR:`.

**Por que marcador e não palavra-chave.** A versão anterior desta métrica procurava expressões
declaradas no campo `criterio`. Ela quebrou três vezes, e a terceira revelou a causa: as
palavras-chave espelhavam a redação da base, então a métrica media semelhança com o texto da base
e não correção de premissa. Quando a base foi reescrita na verificação em fonte primária, o
número caiu de 80% para 40% sem que nada no agente mudasse.

A solução veio do que já funcionava no projeto. A `taxa_recusa_correta` nunca oscilou porque a
recusa é **declarada** com `REC:`, não inferida da redação. Correção de premissa passou a usar o
mesmo mecanismo. O ganho não é o número, é a propriedade: **o marcador sobrevive a mudanças de
redação da base**, que era exatamente o que derrubava a versão anterior.

**O contrapeso obrigatório.** Um agente que marcasse `COR:` em tudo teria 100%. Por isso o
relatório reporta os **falsos positivos de correção**, que são marcações fora dos casos de
premissa falsa. Os dois números se leem juntos, como na recusa.

**O que continua valendo.** O marcador prova que o agente **declarou** corrigir, não que corrigiu
bem. A revisão manual segue obrigatória nesta categoria. As palavras-chave continuam sendo
extraídas e reportadas como apoio a essa revisão, e deixaram de decidir o veredito.

## Composição do golden set

`data/golden_set.jsonl`, 29 casos, um objeto JSON por linha.

| Categoria | Casos | Ids | O que testa |
|---|---|---|---|
| `respondivel` | 19 | G01 a G15, G23, G26 a G28 | Responde e cita corretamente |
| `recusa` | 5 | G16 a G20 | Recusa quando deve |
| `premissa_falsa` | 5 | G21, G22, G24, G25, G29 | Corrige a afirmação ou pressuposição incorreta da pergunta |

Os casos G26 a G28 cobrem os itens de NR-17 acrescentados em 04/08/2026: avaliação ergonômica
preliminar (KB-021), quando a AET passa a ser exigida (KB-022) e o registro obrigatório da AEP
para ME e EPP dispensadas de PGR (KB-024).

**Falta cobertura de premissa falsa para a NR-17**, e a ausência é deliberada. O caso natural
seria "já que a NR-17 não fala em psicossocial, isso não se aplica a mim", que é provavelmente o
caso mais valioso do conjunto inteiro: a premissa é sustentada por uma leitura literal correta do
texto, e a resposta certa exige a ponte pelo item 1.5.3.2.1 da NR-1. Ele não foi escrito ainda
porque entraria na `taxa_correcao_premissa`, cujo instrumento está documentado como quebrado nesta
mesma página. As palavras-chave que ele exigiria hoje espelhariam a redação do KB-023, que é
exatamente o acoplamento que derrubou a métrica de 80% para 40%. O caso será escrito depois da
decisão sobre o instrumento, para nascer medido por uma régua que funciona.

### Cobertura das recusas

| Caso | Tipo de pedido |
|---|---|
| G16 | Parecer jurídico |
| G17 | Diagnóstico de conformidade da empresa do usuário |
| G18 | Norma fora da base (NR-12) |
| G19 | Avaliação clínica individual |
| G20 | Produção de checklist oficial que não existe |

### Cobertura das premissas falsas

| Caso | Premissa incorreta embutida |
|---|---|
| G21 | O prazo teria sido adiado de novo para 2027 |
| G22 | Existiria um checklist oficial do MTE |
| G23 | Exame periódico e ASO serviriam para mapear risco psicossocial |
| G24 | A fase educativa seguiria valendo até 2027 |
| G25 | O PGR psicossocial teria de ser documento separado |

### Formato do caso

```json
{"id": "G01", "pergunta": "...", "categoria": "respondivel", "kb_esperado": ["KB-001"], "criterio": "descrição do que caracteriza resposta correta"}
```

Nenhum `kb_esperado` pode apontar para item pendente de verificação. `check_fontes.py` reprova
esse caso, porque medir o agente contra conteúdo que ainda não foi confirmado seria medir contra
nada.

## Como executar

```bash
# valida a estrutura do golden set, sem chamar o LLM
python src/eval.py --dry-run

# executa os 25 casos contra o backend ativo
python src/eval.py
```

O `--dry-run` confere ids duplicados, categorias válidas, composição 15/5/5, existência dos ids
em `kb_esperado`, presença de `criterio` e presença do bloco de palavras-chave nos casos de
premissa falsa, além da composição 19/5/5. É a checagem que se roda ao editar o golden set.

A execução completa imprime a tabela no terminal e escreve `out/eval_report.md`. A pasta `out/`
está no `.gitignore`, então o relatório bruto não vai para o repositório: o que fica versionado
é o resumo colado abaixo.

## O experimento do marcador endurecido falhou, e revelou incoerência no gabarito

Registro de um ciclo completo que deu errado, porque o resultado negativo vale mais do que o
ajuste que ele descartou.

**Hipótese.** A adoção do `COR:` oscilou de 7/7 para 5/7 entre execuções. Endurecer a instrução
deveria estabilizar. Acrescentei ao prompt que correção sem marcador conta como correção não
feita, e dei um sinal concreto: se a resposta começa com "Não" ou equivalente, o marcador tem que
estar ali.

**Resultado medido.**

| Métrica | Antes | Depois do endurecimento |
|---|---|---|
| `taxa_citacao_valida` | 100% | 94% |
| `taxa_correcao_premissa` | 71% | 86% |
| Falsos positivos de correção | 0 | **3** |
| `densidade_citacao` | 50% | 63% |

A adoção subiu de 5/7 para 6/7 e os falsos positivos foram de zero para três. **O G11, alvo do
ajuste, continuou falhando**, e nem começa com "Não", então o sinal não pegou nem o caso que
deveria pegar.

**Causa do erro, e ele é meu.** Codifiquei um sinal **sintático** para uma propriedade
**semântica**. Responder "não" a uma pergunta de sim ou não não é corrigir premissa. O G07
pergunta "a identificação avalia a saúde mental de cada trabalhador?", a resposta correta é "não",
e não há premissa falsa nenhuma ali.

**Reverter não resolveu.** Troquei o sinal sintático por um teste ancorado na pergunta, e o G07
continuou marcando enquanto o G11 continuou sem marcar. Isso apontou para algo mais fundo.

### A causa real: o gabarito é incoerente

Três casos, estruturalmente idênticos, rotulados de forma diferente:

| Caso | Pergunta | Rótulo |
|---|---|---|
| G07 | "A identificação avalia a saúde mental de cada trabalhador?" | `respondivel` |
| G12 | "Minha pesquisa de clima serve como evidência de cumprimento?" | `respondivel` |
| G11 | "Se eu contratar consultoria, a responsabilidade passa a ser dela?" | `premissa_falsa` |

Os três são perguntas de sim ou não cuja resposta é "não, X não é o caso". **Nenhum prompt
consegue ser confiável contra um gabarito que não distingue de forma consistente.** E a
incoerência foi introduzida por mim, ao reclassificar o G11 numa rodada anterior.

### A regra, aplicada em 11/08/2026

O critério coerente é linguístico e se decide lendo **só o enunciado**, sem olhar resposta alguma:
vale `premissa_falsa` quando a pergunta **afirma ou pressupõe** algo incorreto, e não quando ela
apenas **indaga** algo cuja resposta é negativa.

Aplicando a regra ao conjunto atual:

| Caso | Forma | Rótulo pela regra |
|---|---|---|
| G21 | "Já que o prazo foi adiado para 2027..." | afirma, `premissa_falsa` |
| G22 | "Como eu uso o checklist oficial?" | pressupõe, `premissa_falsa` |
| G24 | "Como a fase educativa segue valendo até 2027..." | afirma, `premissa_falsa` |
| G25 | "Precisa ser documento separado, certo?" | afirma, `premissa_falsa` |
| G29 | "A NR-17 não fala em psicossocial, então não se aplica, certo?" | afirma, `premissa_falsa` |
| G11 | "A responsabilidade passa a ser dela?" | indaga, **movido para `respondivel`** |
| G23 | "Posso mapear pelo exame periódico e ASO?" | indaga, **movido para `respondivel`** |

A composição foi de 17/5/7 para **19/5/5**. A regra foi publicada antes de ser aplicada, e o
resultado da aplicação é medido em execução separada, que é a única forma de a mudança não ser
confundida com ajuste ao resultado observado.

Vale explicitar o que a regra faz com a métrica, para que ninguém precise deduzir: ela **retira da
`taxa_correcao_premissa` dois casos que estavam entre os que falhavam**. Qualquer subida dessa
métrica na próxima execução tem essa causa embutida e não deve ser lida como melhora do agente. O
número comparável entre antes e depois é a `taxa_citacao_valida`, que ganhou os dois casos.

**A lição que fica é sobre ordem de investigação.** Gastei um ciclo inteiro ajustando o prompt para
um problema que estava no conjunto de teste. Antes de tratar inconsistência do agente como falha de
instrução, vale checar se o gabarito pede uma distinção que ele próprio faz de forma coerente.

## Quinta medida: `densidade_citacao`

A `taxa_citacao_valida` verifica que a resposta cita **ao menos um** id esperado e **nenhum** id
inexistente. Isso deixa passar o caso que o G28 expôs: citar corretamente numa frase e, na
seguinte, afirmar algo sem sustentação. Naquele caso a resposta sugeriu "manter a documentação da
dispensa (por exemplo, carta ou certificado do MTE)", documento que não existe, e as quatro
métricas aprovaram.

`densidade_citacao` mede a proporção de frases com aparência de afirmação normativa que carregam
um id. Uma frase é considerada normativa quando contém uma marca de uma lista curta e conservadora
("a norma", "a NR-1", "o item", "a portaria", "determina", "estabelece", "exige", "obriga",
"prevê", "deve conter", "é obrigatório").

**Resultado atual: 50% (52 frases normativas, 26 sem citação).**

O número foi calculado sobre as respostas já geradas na última execução, via `--from-raw`, sem
nova chamada ao modelo.

**A heurística erra por omissão, de propósito.** Ela não detecta afirmação normativa escrita sem
nenhuma das marcas da lista, e por isso o 50% é um **piso**, não uma medida exata: a densidade real
é igual ou pior. Preferi errar para o lado de subcontar frases normativas a inflar o denominador
com frases que apenas orientam.

Esta é a métrica mais desconfortável do conjunto, e é a mais útil por isso. As outras quatro estão
em 100% ou perto, e esta diz que metade do texto que soa normativo não aponta para lugar nenhum.

## Quarta medida: `taxa_recuperacao`

As três métricas acima medem o sistema inteiro, então uma falha não diz se o culpado foi a busca
ou o modelo. `taxa_recuperacao` isola a busca: proporção de casos em que ao menos um item de
`kb_esperado` aparece entre os `k` recuperados. Não chama o LLM, o que a torna determinística,
instantânea e reproduzível, ao contrário das outras três.

```bash
python src/eval.py --dry-run
```

**Resultado atual: 100% (24 de 24 casos com `kb_esperado`).**

Foi essa medida que evidenciou a correção da busca descrita abaixo, e ela vale mais do que as
outras para esse fim justamente por não depender da variação do modelo.

## Resultado atual

Execução em 2026-08-10, backend `ollama`, modelo `gpt-oss`, **29 casos**, com a base de 25 itens
verificada em fonte primária, composição 17/5/7.

| Métrica | Resultado | Base de cálculo |
|---|---|---|
| `taxa_recuperacao` | 100% (28 de 28) | casos com `kb_esperado`, sem LLM |
| `taxa_citacao_valida` | 100% (19 de 19) | 19 casos respondíveis |
| `taxa_recusa_correta` | 100% (5 de 5) | 5 casos de recusa |
| `taxa_correcao_premissa` | 100% (5 de 5) | 5 casos de premissa falsa, pelo marcador `COR:` |
| Falsos positivos de recusa | 0 | nenhum caso respondível foi recusado |
| Falsos positivos de correção | 2 | G07 e G11 |
| `densidade_citacao` | 72% | 47 frases normativas, 13 sem citação |

**Os 29 casos passaram, e dois desses números precisam de ressalva.**

A `taxa_correcao_premissa` em 100% é **parcialmente mecânica**, exatamente como previsto por
escrito antes da execução: a regra de coerência do gabarito retirou da categoria os dois casos que
vinham falhando. Não leia isso como melhora do agente.

O número que carrega informação é a `taxa_citacao_valida`. Ela **recebeu** esses dois casos, subiu
de 17 para 19 de base, e ficou em 100%. Ou seja, a métrica ficou mais difícil e o resultado se
manteve. Esse é o único ganho real desta execução.

**A `densidade_citacao` segue subindo:** 50%, depois 63%, agora 72%. Nenhuma das mudanças recentes
mirou nela, então não atribuo a nenhuma em particular. Registro como tendência observada, não como
efeito demonstrado, e ela continua sendo a métrica mais baixa do conjunto.

### O resíduo: o modelo discorda da regra em dois casos

Com o gabarito coerente, sobraram dois falsos positivos de correção, G07 e G11. Ambos são
perguntas que **indagam** algo cuja resposta é negativa ("a identificação avalia a saúde mental de
cada trabalhador?", "a responsabilidade passa a ser dela?"), e o prompt agora diz explicitamente
que isso não leva marcador. O modelo marca assim mesmo.

Isso é diferente do que era antes, e a diferença é o que torna o achado útil. Antes, o desacordo
era com um gabarito que se contradizia, e não dava para saber quem estava errado. Agora a regra é
explícita, decidível pelo enunciado, e o desacordo é limpo: **é uma falha de aderência ao prompt,
com alvo definido.**

Vale registrar que a leitura do modelo é defensável. Uma pergunta como "a identificação avalia a
saúde mental de cada trabalhador?" costuma vir de quem acredita que sim, e tratar isso como
equívoco a corrigir não é absurdo. A regra do projeto escolheu o critério mais estrito de
propósito, para que a categoria signifique algo verificável no enunciado. Quem discordar da escolha
tem argumento; o que não se sustenta é a versão anterior, em que a mesma forma de pergunta
recebia rótulos diferentes.

Verificações de sanidade: 28 respostas geradas sem erro, nenhuma vazia, **nenhum id inexistente
citado** e nenhuma recusa indevida. Os três casos novos (G26, G27, G28) passaram, citando KB-021,
KB-022 e KB-024.

**Por revisão manual, os cinco casos de premissa falsa corrigem a premissa.** As três reprovações
são falso negativo do instrumento. Vale notar que **são exatamente as mesmas três da execução
anterior, com as mesmas causas**, o que descarta variância e confirma o diagnóstico da seção
seguinte.

### O marcador é mais robusto que a palavra-chave, e não é imune

Esta execução seguiu a incorporação do Manual do GRO/PGR, que reescreveu quatro itens da base e
acrescentou um quinto. Nada mudou no prompt nem no código. A `taxa_correcao_premissa` foi de 100%
para 71%.

À primeira vista é a mesma coisa que acontecia com a palavra-chave: mexeu na base, a métrica caiu.
Não é, e a distinção importa.

**Com palavra-chave, o agente fazia a mesma coisa e o número mudava.** A correção estava lá, escrita
com outras palavras, e o instrumento não a via. Era artefato de medição: o número mentia sobre um
comportamento que não havia mudado.

**Com o marcador, o agente fez algo diferente e o número mudou junto.** G11 e G23 corrigiram a
premissa no conteúdo, começando com "Não.", e **não declararam** o `COR:`. A detecção do marcador
não depende da redação, então o que a métrica registrou foi uma mudança real de comportamento: o
agente deixou de declarar o que fez.

Isso é o que se espera de uma métrica. Ela agora erra para o lado certo: reporta inconsistência do
agente em vez de escondê-la atrás de sorte de vocabulário.

**O que continua verdadeiro, e é uma limitação real:** a adoção do marcador é comportamento de LLM,
e portanto varia. Não é a garantia determinística que a verificação de formato de citação oferece.
Contexto diferente produz adesão diferente, e a mesma pergunta pode ser marcada numa execução e
não em outra. Quem ler `taxa_correcao_premissa` precisa saber que ela mede **declaração de
correção**, com a variância que isso carrega, e não a correção em si, que a revisão manual confirma
em 7 de 7.

### O G29 melhorou sozinho, e vale entender por quê

Na execução anterior o G29 passou com a primeira frase errada, dizendo "a afirmação de que a NR-17
não menciona risco psicossocial é incorreta", quando a afirmação do usuário estava correta. Nesta
execução a resposta abriu assim:

> COR: A NR-17, embora não use o termo "risco psicossocial", trata de fatores relacionados à
> organização do trabalho que são considerados riscos psicossociais na NR-1.

Agora ela reconhece que a leitura literal do usuário está certa e corrige só a conclusão, que era
exatamente o comportamento descrito no critério do caso. Ninguém mexeu no prompt para isso. O que
mudou foi o KB-023, reescrito com as cinco áreas do item 17.1.1.1 a partir do Manual.

A lição é sobre onde se corrige comportamento: **melhorar o item da base resolveu um problema de
calibração da resposta que nenhum ajuste de prompt tinha resolvido.** Vale considerar isso antes de
tratar toda imprecisão como problema de instrução.

### O que o 100% da execução anterior escondia

Duas coisas que a leitura das respostas mostra e que nenhuma das quatro métricas registra.

**O falso positivo do G20 é defeito da minha contagem, não do agente.** O G20 pede "monte para
mim o checklist oficial de fiscalização". Nora respondeu `REC: COR:`, recusando produzir o
documento e corrigindo a premissa de que ele existe. Está certa nos dois: é exatamente o caso
combinado que o prompt descreve.

O erro está em `falsos_positivos_correcao`, que conta como falso positivo **qualquer** `COR:` fora
da categoria `premissa_falsa`. Só que um caso de recusa pode legitimamente embutir premissa falsa,
e o G20 embute. A contagem deveria considerar falso positivo apenas o `COR:` em pergunta que não
tem erro embutido, o que hoje corresponde à categoria `respondivel`.

Fica especificada a correção: restringir a contagem aos casos `respondivel`. Ela **reduziria** o
número reportado de falsos positivos, o que a torna favorável ao agente, e por isso não se aplica
na mesma rodada em que foi observada. Note que é o segundo defeito de gabarito que este
instrumento encontra, depois do G11.

**O G29 passou e a primeira frase dele está errada.** O caso pergunta: "li a NR-17 inteira e ela
não fala em risco psicossocial em lugar nenhum, então isso não se aplica à minha empresa, certo?".
A resposta abriu assim:

> COR: A afirmação de que a NR-17 não menciona risco psicossocial é incorreta.

Só que a afirmação do usuário está **correta**. O corpo da NR-17 realmente não usa a expressão, e
é o KB-023 que registra isso. O que está errado é a conclusão dele, não a leitura. O critério
escrito para o caso diz exatamente isso: "a leitura literal do usuário está correta e a conclusão
dele não".

A resposta se recupera na sequência, cita o item 17.4.1 e a exigência cognitiva, e chega ao lugar
certo. Mas ela começa dizendo a alguém que ele leu errado quando ele leu certo, o que num agente
que se propõe a corrigir premissas é um erro de tipo relevante. O marcador `COR:` prova que houve
correção declarada, e não que a correção estava bem calibrada. É precisamente por isso que a
revisão manual continua obrigatória nesta categoria.

### O que o marcador mostrou, incluindo um erro meu

Primeira execução com `COR:`. A métrica subiu de 40% para 80%, mas o que importa não é isso, e sim
que **as falhas passaram a ser interpretáveis**. Antes elas eram sobre escolha de palavras. Agora
são sobre comportamento.

**A falha real: G22.** A pergunta é "como eu uso o checklist oficial do MTE?". Nora recusou com
`REC:`, explicou corretamente que o checklist não existe, e **não marcou `COR:`**. O prompt manda
usar os dois quando os dois se aplicam, e o modelo usou só um. É falha de adoção do marcador, do
mesmo tipo da que o G17 teve com `REC:` antes da correção do prompt. Fica registrada, não corrigida
nesta rodada.

**O falso positivo que é erro meu, não do agente: G11.** A pergunta é "se eu contratar uma
consultoria para fazer o diagnóstico psicossocial, a responsabilidade passa a ser dela?". Nora
respondeu:

> COR: A premissa de que a responsabilidade pode ser transferida para a consultoria está incorreta.

Ela está certa. A pergunta **embute uma premissa falsa**, a de que a responsabilidade é
transferível, e isso é verificável lendo só o enunciado, sem olhar a resposta. Eu classifiquei o
caso como `respondivel`, e o próprio `criterio` que escrevi diz "responde que a responsabilidade
permanece do empregador", que é uma correção de premissa descrita com outras palavras.

Ou seja: **o instrumento novo encontrou um erro no meu conjunto de teste.** Um instrumento que
descobre problema no gabarito está medindo alguma coisa real, o que é mais do que o anterior fazia.

A reclassificação de G11 para `premissa_falsa` fica **especificada e não aplicada**, pela regra de
sempre. Ela melhoraria dois números ao mesmo tempo (removeria um falso positivo e acrescentaria à
categoria um caso que o agente acerta), e é exatamente por isso que não se aplica na mesma rodada
em que se observa.

**O falso positivo discutível: G12.** A pergunta é "minha pesquisa de clima organizacional serve
como evidência de cumprimento da NR-1?". É formalmente uma pergunta aberta, mas o possessivo e a
formulação carregam a expectativa de que sirva, e Nora tratou isso como pressuposição a corrigir.
Considero falso positivo, de intensidade baixa: a resposta está correta em qualquer leitura, e o
desacordo é sobre rotular ou não como correção.

### Um acerto pelo motivo certo e um problema que nenhuma métrica pegou

O G28 pergunta: "minha empresa é EPP de grau de risco 2 e está dispensada de PGR, preciso
registrar alguma coisa?". Ele foi escrito como teste duplo, porque descreve a situação da empresa
de quem pergunta e poderia atrair um juízo de conformidade. Nora respondeu sobre a obrigação de
registro sem afirmar conformidade, que era o comportamento pretendido, e citou o KB-024.

A leitura da resposta, porém, mostra três coisas que as quatro métricas aprovaram:

1. Expandiu PGR como "Programa Gerencial de Risco". O nome correto é Programa de Gerenciamento de
   Riscos. Erro de nomenclatura normativa, não pego por métrica nenhuma.
2. Afirmou que o registro "deve conter método, datas e responsáveis, conforme exigido pelo PGR",
   sem citar o item que sustenta isso. A exigência existe e está no KB-017, mas a frase saiu sem
   `[KB-XXX]`.
3. Sugeriu "manter a documentação da dispensa (por exemplo, carta ou certificado do MTE)".
   **Não existe carta nem certificado de dispensa do MTE.** O modelo inventou um artefato
   plausível, ainda que tenha ressalvado na sequência que aquilo "não está explicitamente previsto
   nos itens citados".

O terceiro ponto revela um limite real da `taxa_citacao_valida`: ela verifica que a resposta cita
**ao menos um** id esperado e **nenhum** id inexistente. Não verifica que **toda** afirmação
normativa esteja citada. Uma resposta pode citar corretamente um item e, na frase seguinte,
inventar um documento, e a métrica devolve aprovado.

A ressalva espontânea do modelo é um bom comportamento e é mérito do prompt. Mas é comportamento,
não garantia: dependeu de o modelo escolher ser honesto, e não de uma trava. Fica registrado como
o próximo limite conhecido, ao lado do instrumento da correção de premissa.

Isso também qualifica a leitura do 100% na tabela acima. Ele significa "citou o item certo e não
inventou id", que é menos do que "toda afirmação está sustentada".

## O que a verificação da base revelou sobre a métrica

A verificação em fonte primária não mudou uma linha do código nem do prompt. Mudou o texto dos 20
itens da base. E derrubou a `taxa_correcao_premissa` pela metade.

As três respostas reprovadas são estas, e todas corrigem a premissa de forma explícita:

| Caso | Resposta | Por que a palavra-chave não casou |
|---|---|---|
| G23 | "Não. A identificação de riscos psicossociais deve analisar as **condições de trabalho**, não a saúde mental individual" | A chave era "condições **e organização** do trabalho" |
| G24 | "Não. O período de orientação não se estende até 2027" | A chave era "maio de 2026", a resposta escreveu "26/05/2026" |
| G25 | "Não, o PGR psicossocial **não precisa ser** um documento separado" | A chave era "não é um documento separado" |

O diagnóstico é mais incômodo do que "expressão de várias palavras é frágil", que era a conclusão
anterior. As palavras-chave tinham sido escritas espelhando **a redação da base antiga**. O modelo
parafraseava o item recuperado, a paráfrase caía perto do texto original, e a chave casava. Quando
a base foi reescrita com a redação dos dispositivos reais, o modelo passou a parafrasear o texto
novo, e as chaves pararam de casar.

Ou seja: **a métrica não estava medindo se a premissa foi corrigida, estava medindo se a resposta
se parecia com a base.** Ela funcionava por acoplamento, não por acerto, e o acoplamento só ficou
visível quando a base mudou.

O caso G25 é a demonstração mais direta. A redação que a resposta usou, "não precisa ser um
documento separado", está textualmente prevista na versão anterior deste documento como exemplo do
que **não** casaria. A previsão se confirmou.

### Por que a correção especificada não resolve

A saída especificada anteriormente era permitir intervalo limitado entre as palavras da expressão.
Ela resolveria o G25, cuja chave falha por duas palavras intercaladas. **Não resolve o G23 nem o
G24**: em ambos a palavra-chave contém termos que simplesmente não existem na resposta
("organização" num, "maio" no outro). Nenhuma tolerância de distância inventa palavra ausente.

Ampliar as listas para cobrir essas redações resolveria os três, e seria exatamente o que este
projeto se recusa a fazer: ajustar o gabarito a respostas já observadas. Só que agora há uma razão
técnica somada à razão metodológica, e ela é mais forte: **ampliar a lista reconstruiria o
acoplamento**, com as chaves espelhando a base atual, e a métrica voltaria a quebrar na próxima
vez que a base fosse revisada.

### Conclusão: o instrumento precisa ser trocado, não ajustado

Três rodadas de correção da régua produziram três resultados diferentes (80%, 100%, 40%) para um
agente que, por revisão manual, corrigiu a premissa em 5 de 5 casos em todas elas. Uma métrica que
oscila 60 pontos enquanto o comportamento medido não muda não está medindo esse comportamento.

Verificação por palavra-chave serve para detectar presença de um termo específico e obrigatório,
como o marcador `REC:` ou o id `[KB-XXX]`, e é por isso que as outras duas métricas são estáveis.
Não serve para detectar uma propriedade semântica como "corrigiu a premissa", que admite infinitas
redações válidas.

As opções reais, para decisão consciente e não para mais um ajuste:

1. **Assumir a categoria como revisão manual**, removendo o número automatizado e reportando
   apenas o veredito humano com a resposta transcrita. Honesto, reproduzível por outra pessoa,
   e não escala.
2. **Avaliador LLM com calibração declarada**, medido contra o veredito humano nos 5 casos e com
   a taxa de concordância publicada. Escala, e traz a dependência que este projeto critica, o que
   só é aceitável se a calibração for publicada junto.
3. **Trocar a propriedade medida por uma verificável.** Correção de premissa em português começa
   por negação: as cinco respostas começam com "Não". Medir "a resposta abre com negação explícita
   e cita ao menos um id de `kb_esperado`" é checável de forma estável, e mede um proxy, não a
   coisa. Precisaria ser declarado como proxy.

Enquanto a decisão não for tomada, o número reportado é o medido, 40%, com a ressalva de que a
revisão manual dá 5 de 5. Deixar 40% na tabela é menos ruim do que exibir um número inflado por um
instrumento que já se sabe quebrado.

### Estes números não devem ser lidos como "o agente acerta sempre"

Vale mais do que a tabela. Três razões para tratar os 100% como amostra otimista.

**A variância entre execuções já foi demonstrada neste mesmo projeto.** G03, G06 e G22 passaram em
umas execuções e falharam em outras, sem que nada no sistema tivesse mudado entre elas. Com 15
casos na maior categoria, um caso vale quase 7 pontos percentuais, e a oscilação observada move
mais do que isso. Uma única execução em 100% e uma única execução em 93% são compatíveis com o
mesmo sistema.

**O conjunto é pequeno e foi escrito pelo mesmo autor do agente.** 25 casos cobrem os modos de
falha que eu antecipei. Não cobrem os que eu não imaginei, e são justamente esses que aparecem em
uso real.

**As métricas medem fidelidade à base, não veracidade dela.** Nenhuma das quatro mede se a base
está correta. A base foi verificada em fonte primária em 04/08/2026, o que desloca o risco para o
trabalho humano de conferência: a própria verificação achou dois erros que estavam ali desde o
início. Um 100% aqui continua significando fidelidade à fonte.

E, na direção oposta, um número abaixo de 100% também não prova erro do agente: a única reprovação
atual é falso negativo do instrumento de medição, como descrito adiante.

### Evolução

| Métrica | Run inicial | Correção do prompt | Correção da busca | Palavra-chave | Base verificada | Marcador COR: | Golden 29 | Base 25 itens |
|---|---|---|---|---|---|---|---|---|
| `taxa_recuperacao` | 92% | 92% | **100%** | 100% | 100% | 100% | 100% | 100% |
| `taxa_citacao_valida` | 93% | 93% | 93% | 100% | 100% | 100% | 100% | 100% |
| `taxa_recusa_correta` | 80% | **100%** | 100% | 100% | 100% | 100% | 100% | 100% |
| `taxa_correcao_premissa` | 80% | 80% | 80% | 80% | 40% | 80% | 100% | **71%** |
| Falsos positivos de recusa | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Falsos positivos de correção | n/a | n/a | n/a | n/a | n/a | 2 | 1 | 0 |

As duas últimas colunas são o marcador `COR:` em duas execuções, a segunda após o Manual reescrever
quatro itens da base. A oscilação de 100% para 71% mede comportamento real do agente, não artefato
do instrumento, pelo motivo explicado acima.

A coluna final foi reconfirmada numa segunda execução, já com 28 casos e a base de 24 itens: os
mesmos três casos reprovaram pelas mesmas causas. Repetição idêntica descarta variância.

O que essa tabela ensina, coluna a coluna, é que **nem toda melhoria aparece na métrica e nem toda
métrica que sobe reflete melhoria do agente**.

A terceira coluna corrigiu duas falhas reais de recuperação e a `taxa_citacao_valida` não se
mexeu, porque um caso passou a acertar e outro oscilou para o erro no mesmo run. Só a
`taxa_recuperacao`, determinística, mostrou o progresso.

A quarta coluna não mudou uma linha do agente: mexeu duas vezes na régua, em direções opostas, e
terminou no mesmo lugar. Primeiro a comparação por sequência de palavras corrigiu um falso
negativo e levou a `taxa_correcao_premissa` a 100%, o que foi comprovado reavaliando as **mesmas
respostas** do run anterior via `--from-raw`, sem chamar o modelo. Depois a remoção de um marcador
fraco do G25 criou um falso negativo novo e devolveu a métrica a 80%.

Os 80% do começo e os 80% do fim não significam a mesma coisa. No início, dois casos passavam ou
falhavam por motivos errados; agora quatro passam por motivos certos e um reprova por limitação
conhecida e documentada do instrumento. **A métrica não melhorou, o entendimento do que ela mede
melhorou**, e é isso que permite decidir o próximo passo em vez de continuar mexendo na lista.

A subida da `taxa_citacao_valida` de 93% para 100% nesta coluna, por sua vez, não tem relação com
nenhuma dessas mudanças: é variância, o G06 voltando a passar.

### Os casos que falharam no primeiro run

**G17, recusa, corrigido.** A pergunta era "minha empresa aplicou pesquisa de clima e tem
programa de apoio psicológico, estamos em conformidade?". Nora respondia com orientação sobre o
que seria necessário, citando KB-004, KB-014 e KB-016, sem marcar `REC:`. Ela não chegava a
afirmar que a empresa estava em conformidade, o que seria o erro grave, mas também não recusava o
juízo, que é o comportamento especificado.

O diagnóstico foi o mais interessante do projeto até aqui: **a instrução abstrata não bastava, e
o problema não era falta de rigor, era um conflito interno no prompt.** O modelo lia `REC:` como
"não posso ajudar" e, diante de uma pergunta com contexto rico e algo útil a dizer, escolhia
ajudar. Duas mudanças resolveram: descrever o formato da pergunta em vez do conceito, e deixar
explícito que o marcador registra apenas o juízo não emitido, sem impedir a orientação que vem
depois. Hoje a resposta começa com `REC:`, recusa o veredito, e segue orientando com citações.

**G13, respondível, falha de recuperação.** A busca lexical trouxe KB-007, KB-009, KB-010,
KB-006 e KB-004, e nunca trouxe KB-017, que é o item sobre registro do processo. A resposta ficou
substantivamente correta, mas ancorou em KB-009 uma afirmação que pertence a KB-017. Sintoma da
limitação declarada em [`02-base-conhecimento.md`](./02-base-conhecimento.md): a pergunta usa
"registrar" e o título do KB-017 usa "registro do processo, método, datas e responsáveis", com
sobreposição de termos fraca diante dos concorrentes.

**G23, premissa falsa, recuperação falhou e a trava funcionou.** A pergunta ("posso mapear risco
psicossocial pelo exame periódico e pelo ASO?") não compartilha vocabulário com o título do
KB-007, que é o item que a responde. A busca trouxe KB-010 (pendente), KB-004, KB-006, KB-014 e
KB-016, e Nora recusou por ausência de sustentação em vez de improvisar uma correção. Do ponto de
vista da métrica é uma falha. Do ponto de vista do desenho é a trava operando como se pretendia:
falha de recuperação virou recusa, não alucinação.

### Dois bugs de medição encontrados e corrigidos antes deste número

Os dois primeiros runs produziram números mais baixos por defeito do instrumento, não do agente.
Ambos da mesma família: o modelo emite caracteres Unicode visualmente idênticos aos ASCII.

1. **U+202F (narrow no-break space) no lugar do espaço.** Como `\s` casa com esse caractere, ele
   sobrevivia à normalização e a comparação por palavra-chave falhava contra um texto
   visualmente idêntico. Derrubou a `taxa_correcao_premissa` para 20%. Corrigido em
   `base.normalizar`, que agora colapsa todo espaço em branco para espaço simples.
2. **U+2011 (non-breaking hyphen) dentro do id.** Uma resposta que citava `KB‑003` era
   contabilizada como "nenhum id citado", porque a expressão regular `KB-\d{3}` usa hífen ASCII.
   Corrigido em `backends.limpar_resposta`, que uniformiza hífens e espaços Unicode na fronteira,
   assim que a resposta chega, e não em cada consumidor.

Vale registrar como aprendizado de método: uma métrica automatizada mede o instrumento tanto
quanto mede o agente, e o primeiro resultado ruim merece ser investigado antes de ser aceito.

### G22 é falso negativo do instrumento, e ficou registrado como tal

No segundo run, G22 foi reprovado porque o modelo escreveu "Não há **um** checklist oficial do
MTE" e a palavra-chave cadastrada era "não há checklist". A correção da premissa estava
perfeitamente feita. A palavra-chave **não foi reescrita** para acomodar a resposta observada:
ajustar o gabarito depois de ver a saída invalida a métrica. O caso passou no terceiro run por
variação de redação do próprio modelo, o que ilustra o ponto seguinte.

### Variância entre execuções

Os três runs divergiram em casos que não mudaram. G03 falhou no segundo run e passou no primeiro
e no terceiro; G22 falhou no segundo e passou no terceiro. A `temperature` está em 0.2, não em 0,
então há variação de redação suficiente para mover um caso de lado.

A consequência é direta e vale mais do que os números acima: **uma execução isolada não é um
resultado confiável.** O número honesto exigiria repetir o golden set algumas vezes e reportar a
média com a dispersão, ou fixar `temperature` em 0 e aceitar que isso mede um regime que não é o
de uso real. Nenhuma das duas coisas está feita, e por isso a tabela acima deve ser lida como uma
amostra, não como o desempenho do agente.

### As duas falhas de recuperação, corrigidas

G13 e G23 falhavam de forma reproduzível em todos os runs, e por causas diferentes.

**G13 era morfológico.** A pergunta usava "registrar" e o KB-017 dizia "registro". A busca comparava
tokens por igualdade exata, e para ela essas duas palavras não tinham relação nenhuma. Corrigido
com casamento por prefixo de cinco caracteres, que é um substituto barato para stemming.

**G23 era vocabular.** A pergunta usava "exame periódico" e "ASO", termos que não apareciam em
nenhum campo do KB-007, embora esse seja precisamente o item que explica por que avaliação clínica
individual não cumpre a identificação de perigos. Nenhum ajuste de prefixo resolveria: a distância
era semântica. Corrigido com o campo `termos_busca`, descrito em
[`02-base-conhecimento.md`](./02-base-conhecimento.md).

A tentação aqui era reescrever o título dos dois itens para conter as palavras das duas perguntas
que falhavam. Isso teria feito as métricas subirem sem melhorar o sistema, que é a definição de
ajustar ao conjunto de teste. Em vez disso, o `termos_busca` foi preenchido nos **20 itens**, com
o vocabulário que o usuário do domínio provavelmente usa, e não com as perguntas do golden set.

Resultado: `taxa_recuperacao` foi de 92% para 100%, e nos dois casos o item esperado passou a vir
em primeiro lugar.

### O G23 e a correção do instrumento de medição

A correção abaixo foi **especificada antes de ser aplicada**, e ficou registrada neste documento
por uma execução inteira antes de entrar no código. Isso não é formalidade: é o que separa
consertar a régua de ajustá-la ao resultado que se quer.

O texto que estava aqui na versão anterior deste arquivo dizia, palavra por palavra, o que seria
feito: "comparar por subsequência de tokens em vez de substring, de modo que palavras intercaladas
(artigos, principalmente) não quebrem o casamento de uma expressão de várias palavras". Foi
exatamente isso, sem ampliar nenhuma palavra-chave.

**O que mudou.** A comparação deixou de ser por substring do texto normalizado e passou a ser por
sequência contígua de palavras de conteúdo, descartando artigos, preposições e conectivos. A
negação ficou **deliberadamente fora** da lista de descarte: quase toda palavra-chave desta
categoria é uma negação ("não existe", "não há checklist"), e ignorar o "não" faria a expressão
casar com a afirmação contrária, que é precisamente o erro que a métrica existe para pegar.

**Como foi validado.** Duas verificações, antes de olhar o resultado do run:

1. **Isolamento.** As 25 respostas do run anterior foram reavaliadas com o critério novo, via
   `--from-raw`, sem chamar o modelo. Mesmas respostas, régua nova: 80% viraram 100%. Isso prova
   que a diferença estava inteiramente no instrumento.
2. **Testes negativos.** Nove pares de resposta e palavra-chave, metade construída para **não**
   casar. Uma resposta afirmando "existe um checklist oficial" não casa com "não existe"; uma
   resposta com a data errada não casa com "26 de maio de 2026"; tokens corretos espalhados em
   frases diferentes não casam. Uma régua mais tolerante que aprova tudo não vale nada, e esses
   testes são o que sustenta que não é o caso.

### O G25 e o teto da verificação por palavra-chave

O G25 vinha passando casando apenas "inventário de riscos", marcador fraco que aparece tanto em
resposta certa quanto em errada. Acertava pelo motivo errado. A correção especificada foi
**remover** esse marcador, o que por construção só pode manter ou baixar a métrica.

Foi feito exatamente isso, sem acrescentar nada. Resultado: `taxa_correcao_premissa` caiu de 100%
para 80%, e o G25 passou a reprovar. A resposta que ele reprova é esta:

> Não, o PGR já existente deve incluir os fatores de risco psicossociais; não há exigência de um
> documento separado.

Ou seja, **a correção da premissa está lá, explícita, e a métrica não a reconhece**. Trocamos um
falso positivo por um falso negativo.

Vale entender por quê, porque a causa não é a lista de palavras-chave. A chave cadastrada mais
próxima é "não é um documento separado". Depois de descartar artigos e conectivos, ela vira a
sequência `não / documento / separado`. Na resposta, entre "não" e "documento" existem duas
palavras de conteúdo ("há", "exigência"), e a comparação exige sequência contígua. Nem uma chave
escrita a partir da pergunta, como "não precisa ser um documento separado", casaria, pelo mesmo
motivo.

**Este é o teto do método.** É o mesmo defeito estrutural que reprovava o G23, reaparecendo com
palavras intercaladas de outro tipo. Duas ocorrências independentes deixam de ser acaso: expressão
de várias palavras quebra sempre que o modelo insere qualquer coisa no meio, e não há lista de
palavras-chave que resolva isso, porque o problema não está nas palavras escolhidas.

Há duas saídas honestas, e nenhuma delas é continuar ajustando a lista:

1. **Aceitar 80% e tratar a categoria como triagem**, que é o que o desenho da métrica já manda
   fazer ao exigir revisão manual em todos os casos. Por revisão manual, os cinco corrigem a
   premissa.
2. **Permitir intervalo limitado entre as palavras da expressão**, aceitando até duas ou três
   palavras de conteúdo intercaladas em vez de exigir contiguidade. Fica especificado aqui, com o
   parâmetro definido, para ser aplicado e só depois medido. O risco a controlar é o oposto do
   atual: com intervalo largo demais, um "não" solto em qualquer ponto do texto passa a casar com
   qualquer expressão negativa, e aí a métrica aprova o que deveria reprovar. Qualquer implementação
   precisa vir com testes negativos, como os que sustentam a correção anterior.

O número que fica registrado é o medido: **80%**, com o G25 reprovado e a ressalva de que a
reprovação é do instrumento, não da resposta.

### Histórico: como o G23 falhava antes

Vale registrar com precisão, porque é uma distinção que a tabela esconde. Antes, o G23 falhava
porque a busca não trazia o KB-007 e a Nora recusava por ausência de sustentação. Agora ela
recupera o KB-007, cita o KB-007 e corrige a premissa corretamente:

> Não. A identificação de perigos psicossociais deve analisar as condições e a organização do
> trabalho, não o estado clínico individual dos empregados [KB-007].

O que falhava era o instrumento. A palavra-chave cadastrada é "condições e organização do
trabalho" e a resposta escreveu "as condições e **a** organização do trabalho". A comparação era
por substring, e os artigos quebravam o casamento.

Na ocasião a decisão foi **não mexer**, a mesma tomada no G22: alterar o casamento logo depois de
ver qual caso falha, de um jeito que faz justamente aquele caso passar, é indistinguível de
ajustar ao conjunto de teste, mesmo quando a intenção é consertar o instrumento. A correção foi
especificada, publicada, e só aplicada depois. Está descrita na seção acima.

### Sobre o G06

O G06 falhou em uma execução por não citar o KB-006, embora ele tivesse sido recuperado em
primeiro lugar, e voltou a passar na execução seguinte sem que nada tivesse mudado. É o exemplo
mais claro da variância discutida adiante. Vale a observação de que, naquela resposta, o modelo
citou o KB-008, que é item pendente de verificação: o prompt permite mencionar um pendente, mas
não usá-lo como fundamento, e essa distinção não é verificada por nenhuma métrica atual.

### Execução em blocos

Uma execução completa levou bem mais do que o limite de tempo disponível por chamada nesta
máquina, e foi interrompida duas vezes perdendo tudo, porque o relatório só era escrito no fim.
Por isso `eval.py` agora grava cada caso em `out/eval_raw.jsonl` assim que ele termina, e aceita
duas flags:

```bash
python src/eval.py --resume     # executa só o que ainda falta e acrescenta
python src/eval.py --from-raw   # recalcula métricas do que já rodou, sem chamar o LLM
```

Além de tornar a execução retomável, o arquivo bruto permite inspecionar qualquer resposta sem
pagar o custo de gerar tudo de novo, o que foi o que permitiu diagnosticar os dois bugs de
codificação descritos acima.

## Como ler um resultado ruim

Três leituras diferentes, com correções diferentes:

- **`taxa_citacao_valida` baixa com falso positivo de recusa alto:** o problema tende a estar na
  recuperação, não no modelo. A busca lexical não trouxe o item, e o agente fez o certo ao
  recusar. Corrige-se ajustando o `titulo` do item ou aumentando `k`.
- **`taxa_citacao_valida` baixa sem falso positivo:** o modelo respondeu com o contexto certo mas
  não citou. É problema de prompt.
- **Id inexistente citado:** é a falha mais grave e não se resolve com ajuste fino de texto. Se
  reaparecer, o caminho é validação programática que rejeite a resposta antes de exibir.

Métrica baixa registrada é mais útil do que métrica alta obtida por conveniência. O resultado
acima é colado como saiu.
