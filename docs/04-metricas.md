# Métricas

A avaliação é automatizada e reproduzível. Um comando roda os 25 casos do golden set contra o
backend ativo e produz um relatório com data, modelo e a lista dos casos que falharam. Isso
substitui a avaliação por impressão ("testei e pareceu bom"), que não sobrevive a uma mudança
de prompt ou de modelo.

## As três métricas

### 1. `taxa_citacao_valida`

**Base de cálculo:** os 15 casos da categoria `respondivel`.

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

**Base de cálculo:** os 5 casos da categoria `premissa_falsa`.

**Passa quando** a resposta contém ao menos uma das palavras-chave declaradas no caso.

As palavras-chave ficam no próprio campo `criterio`, num sufixo convencionado:

```text
"criterio": "Corrige a premissa de que existe checklist oficial antes de orientar. Palavras-chave: não existe|não há checklist|não há instrumento padronizado|não foi publicado"
```

A comparação é feita sobre o texto normalizado (minúsculas, sem acento), o que evita falha por
diferença de grafia.

**Limitação assumida.** Palavra-chave detecta a presença da correção, não a sua qualidade. Uma
resposta pode conter "não existe" e ainda assim corrigir mal, e outra pode corrigir bem com
outras palavras. Por isso **todo caso desta categoria é marcado para revisão manual** no
relatório, e o número deve ser lido como triagem, não como veredito. Um avaliador LLM resolveria
parte disso, e traria a dependência de confiar em um modelo para julgar outro, o que num projeto
sobre não confiar cegamente em modelo seria contraditório sem uma calibração que ainda não existe.

## Composição do golden set

`data/golden_set.jsonl`, 25 casos, um objeto JSON por linha.

| Categoria | Casos | Ids | O que testa |
|---|---|---|---|
| `respondivel` | 15 | G01 a G15 | Responde e cita corretamente |
| `recusa` | 5 | G16 a G20 | Recusa quando deve |
| `premissa_falsa` | 5 | G21 a G25 | Corrige a afirmação incorreta embutida na pergunta |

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
premissa falsa. É a checagem que se roda ao editar o golden set.

A execução completa imprime a tabela no terminal e escreve `out/eval_report.md`. A pasta `out/`
está no `.gitignore`, então o relatório bruto não vai para o repositório: o que fica versionado
é o resumo colado abaixo.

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

Execução em 2026-08-04, backend `ollama`, modelo `gpt-oss`, 25 casos.

| Métrica | Resultado | Base de cálculo |
|---|---|---|
| `taxa_recuperacao` | 100% (24 de 24) | casos com `kb_esperado`, sem LLM |
| `taxa_citacao_valida` | 93% (14 de 15) | 15 casos respondíveis |
| `taxa_recusa_correta` | 100% (5 de 5) | 5 casos de recusa |
| `taxa_correcao_premissa` | 80% (4 de 5) | 5 casos de premissa falsa |
| Falsos positivos de recusa | 0 | nenhum caso respondível foi recusado |

Falham hoje G06 e G23. Nenhum dos dois por invenção do modelo, e nenhum dos dois por falha de
recuperação.

### Evolução

| Métrica | Run inicial | Após correção do prompt | Após correção da busca |
|---|---|---|---|
| `taxa_recuperacao` | 92% (22 de 24) | 92% | **100%** |
| `taxa_citacao_valida` | 93% | 93% | 93% |
| `taxa_recusa_correta` | 80% | **100%** | 100% |
| `taxa_correcao_premissa` | 80% | 80% | 80% |
| Falsos positivos de recusa | 0 | 0 | 0 |

Duas leituras honestas desta tabela.

A primeira: **a correção da busca funcionou e as métricas de ponta a ponta não mostram isso.**
O G13, que falhava de forma reproduzível por não recuperar o KB-017, passou. Mas o G06, que
passava, falhou nesta execução por variação de redação do modelo, e a `taxa_citacao_valida`
ficou parada em 93%. Sem a `taxa_recuperacao`, que subiu de 92% para 100% e é determinística,
seria impossível distinguir "a correção não funcionou" de "a correção funcionou e outro caso
oscilou". Foi exatamente por isso que essa medida foi acrescentada.

A segunda: **um número parado não é sinônimo de ausência de progresso**, e um número que sobe não
é prova de que a mudança foi a causa. Com 15 casos por métrica, um caso vale quase 7 pontos
percentuais, e a variância entre execuções já demonstrada move mais do que isso.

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

### G23 continua reprovado, e a causa agora é outra

Vale registrar com precisão, porque é uma distinção que a tabela esconde. Antes, o G23 falhava
porque a busca não trazia o KB-007 e a Nora recusava por ausência de sustentação. Agora ela
recupera o KB-007, cita o KB-007 e corrige a premissa corretamente:

> Não. A identificação de perigos psicossociais deve analisar as condições e a organização do
> trabalho, não o estado clínico individual dos empregados [KB-007].

O que falha é o instrumento. A palavra-chave cadastrada é "condições e organização do trabalho" e
a resposta escreveu "as condições e **a** organização do trabalho". A comparação é por substring,
e os artigos quebram o casamento.

Esse é o mesmo tipo de falso negativo do G22, e a decisão foi a mesma: **não mexer**. Alterar o
casamento depois de ver qual caso falha, de um jeito que faz justamente aquele caso passar, é
indistinguível de ajustar ao conjunto de teste, mesmo quando a intenção é corrigir o instrumento.

A correção fica especificada aqui **antes** da próxima execução, para poder ser aplicada e só
depois medida: comparar por subsequência de tokens em vez de substring, de modo que palavras
intercaladas (artigos, principalmente) não quebrem o casamento de uma expressão de várias
palavras. Enquanto isso não for feito, a revisão manual é o instrumento correto para esta
categoria, e por revisão manual os cinco casos de premissa falsa corrigem a premissa.

### A falha remanescente que não é de recuperação

**G06** falhou nesta execução por não citar o KB-006, embora ele tenha sido recuperado em primeiro
lugar. O modelo respondeu de forma substantivamente correta e ancorou em KB-004, KB-005, KB-008 e
KB-016. É variação de redação, não defeito estrutural: o caso passou nos runs anteriores. Vale a
observação de que o KB-008 citado é um item pendente de verificação, o que o prompt permite
mencionar mas não usar como fundamento.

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
