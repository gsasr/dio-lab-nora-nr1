# Base de conhecimento

A base é um arquivo JSON versionado com 25 itens, em `data/base_normativa.json`. Não há banco
vetorial, não há embeddings e não há ingestão automática de documento. A escolha é deliberada:
uma base pequena, escrita à mão e auditável item a item permite o controle de proveniência que
o tema exige.

## Estrutura do item

```json
{
  "id": "KB-001",
  "tema": "vigencia",
  "titulo": "Prazo de vigência da nova redação do capítulo 1.5 da NR-1",
  "termos_busca": ["prazo", "vigência", "entrada em vigor", "prorrogação"],
  "conteudo": "texto explicativo objetivo, de 3 a 8 linhas",
  "fonte": "Portaria MTE nº 765, de 15 de maio de 2025",
  "referencia": "Art. 1º",
  "url": "https://www.gov.br/trabalho-e-emprego/...",
  "data_referencia": "2026-08-04",
  "verificado": true
}
```

| Campo | Significado |
|---|---|
| `id` | Identificador estável no formato `KB-XXX`, sequencial. É o que aparece nas citações da resposta e no golden set. Nunca reaproveitar um id retirado |
| `tema` | Um dos sete temas fechados, usado como peso na busca e como eixo de cobertura da base |
| `titulo` | Frase curta que descreve o item. Recebe o maior peso na busca lexical |
| `termos_busca` | Vocabulário alternativo pelo qual o item deve ser encontrado. Lista obrigatória e não vazia, com o mesmo peso do título. Ver a seção sobre a busca |
| `conteudo` | O texto que vai ao modelo. De 3 a 8 linhas, objetivo, sem hedge decorativo |
| `fonte` | Nome do documento, com número e data quando houver. Obrigatório, inclusive em item pendente. Distingue norma (portaria, NR) de orientação (guia, manual, perguntas e respostas) |
| `referencia` | Dispositivo específico (artigo, item numerado, pergunta do documento oficial). Em item ainda não verificado, descreve o que precisa ser confirmado |
| `url` | Link oficial. Preenchido apenas depois de aberto e conferido: link não verificado é passivo, não ativo. **Hoje preenchido em 24 dos 25 itens** |
| `data_referencia` | Data de corte da informação, ou seja, a data até a qual o conteúdo foi compilado. Não é a data de publicação do ato normativo |
| `verificado` | `true` apenas após conferência no documento primário. **Hoje `true` em 24 dos 25 itens, conferidos entre 04 e 11/08/2026. O KB-002 foi rebaixado quando a fonte dele saiu do ar público** |

### Temas

`vigencia`, `pgr_gro`, `identificacao_perigos`, `fiscalizacao`, `papeis_responsabilidades`,
`evidencia_documental`, `limites_escopo`.

O conjunto é fechado e validado por `check_fontes.py`. Tema novo exige decisão consciente, não
improviso durante a escrita de um item.

## Critério de inclusão

**Fonte primária obrigatória.** Um item só entra na base se puder ser ancorado em documento
normativo ou em constatação verificável. Não entram: interpretação de consultoria, matéria de
portal de notícias, post de rede social, material comercial de fornecedor.

Três consequências práticas:

1. **Não preencher lacuna com suposição.** Onde o conteúdo não é sustentável, o campo `conteudo`
   recebe `[PENDENTE DE VERIFICAÇÃO EM FONTE PRIMÁRIA]` seguido da pergunta exata em aberto.
   Nenhum item está nesse estado hoje. Cinco estiveram (KB-008, KB-010, KB-013, KB-015 e KB-018)
   até a verificação de 04/08/2026, e o mecanismo segue disponível para qualquer item novo.
2. **Nível de generalidade honesto.** O conteúdo é escrito no nível que a fonte sustenta. Onde se
   sabe que existe uma exigência mas não o seu detalhamento, o item afirma a exigência e para
   ali, em vez de detalhar por conta própria.
3. **Ausência é afirmação.** KB-011 afirma que não existe checklist oficial. Isso é uma
   afirmação, sujeita ao mesmo critério de verificação, e mais frágil no tempo do que uma
   afirmação de presença. Ver a seção de verificação negativa em [`00-fontes.md`](./00-fontes.md).

## Estado atual da base

| Indicador | Valor |
|---|---|
| Total de itens | 25 |
| Verificados em fonte primária | 24 |
| Com conteúdo pendente de redação | 0 |
| Com `url` preenchida | 25 |
| Data de corte | 2026-08-11 |

O projeto expõe esse número na interface, no validador e na documentação, e o expunha do mesmo
jeito quando ele era zero, porque uma base não verificada apresentada como verificada é
exatamente o problema que a Nora existe para não reproduzir.

A verificação valeu a pena por um motivo concreto: ela **achou dois erros** que estavam na base
desde o início. O mais grave era de proveniência, uma disposição atribuída a uma portaria que não
a contém. Estão registrados em [`00-fontes.md`](./00-fontes.md), junto com o que continua em
aberto, incluindo os dois itens ainda sem URL oficial.

## Cobertura por tema

| Tema | Itens | Fonte predominante |
|---|---|---|
| `vigencia` | KB-001, KB-002, KB-003 | Portarias 765/2025 e 1.419/2024 |
| `pgr_gro` | KB-004, KB-005, KB-006, KB-025 | NR-1, itens 1.5.3, 1.5.4.4.6 e 1.5.7 |
| `identificacao_perigos` | KB-007 a KB-010, KB-021 a KB-023 | NR-1, itens 1.5.3.2.1 e 1.5.4; NR-17, itens 17.3 e 17.4; Guia do MTE |
| `fiscalizacao` | KB-011, KB-012, KB-013 | Perguntas e respostas do MTE |
| `papeis_responsabilidades` | KB-014, KB-015 | NR-1, itens 1.4.1, 1.5.3.3 e 1.5.7.2 |
| `evidencia_documental` | KB-016, KB-017, KB-018, KB-024 | NR-1, item 1.5.7; NR-17, item 17.3.1.2.1 |
| `limites_escopo` | KB-019, KB-020 | NR-1 e delimitação do projeto |

## Dados auxiliares

`data/empresa_exemplo.json` descreve uma empresa fictícia (Metalúrgica Aurora Ficta Ltda) com
setor, porte, turnos e três sinais operacionais genéricos. Existe apenas para tornar exemplos
concretos na documentação e no pitch. Não contém dado pessoal, não alimenta as respostas do
agente e não é usada na busca.

## Política de atualização

1. Alteração normativa relevante dispara revisão dos itens do tema afetado.
2. Item alterado tem `data_referencia` atualizada e `verificado` **rebaixado para `false`** até
   nova conferência. Verificação não é permanente, ela envelhece.
3. Item que deixou de valer é reescrito ou removido, e o golden set é ajustado junto. Remover
   item sem ajustar `kb_esperado` quebra `check_fontes.py`, que é o comportamento desejado.
4. `python src/check_fontes.py` precisa sair com código 0 antes de a base ser considerada
   publicável.

## Limitação declarada: a busca é lexical

`base.buscar()` normaliza o texto (minúsculas, remoção de acentos, remoção de pontuação),
descarta stopwords em português e pontua cada item pela sobreposição de termos, com peso 3 no
`titulo`, 3 nos `termos_busca`, 2 no `tema` e 1 no corpo. Os `k` itens de maior score entram no
contexto. Itens com score zero são descartados.

Duas correções foram feitas depois que a avaliação expôs falhas concretas de recuperação.

**Casamento por prefixo, no lugar de igualdade exata.** Dois termos casam quando compartilham os
cinco primeiros caracteres. É um substituto barato para stemming e resolve a flexão, que era a
causa do caso G13: a pergunta usava "registrar" e o item dizia "registro", e a igualdade exata não
via relação nenhuma entre as duas palavras. Cinco caracteres é curto o bastante para pegar flexão
e longo o bastante para não aproximar raízes diferentes.

**Campo `termos_busca`.** Cada item declara o vocabulário alternativo pelo qual deve ser
encontrado. Isso resolve a lacuna que o prefixo não alcança, que é semântica e não morfológica.
O caso G23 perguntava sobre "exame periódico" e "ASO", termos que não apareciam em nenhum campo
do KB-007, embora esse seja exatamente o item que explica por que avaliação clínica individual
não cumpre a identificação de perigos. Declarar esses termos no item não é ajustar o teste, é
modelar o domínio: quem pergunta sobre ASO nesse contexto deve mesmo cair no KB-007.

O campo é obrigatório e não pode ser vazio, e `check_fontes.py` reprova a base sem ele. A regra
ao escrever um item novo é listar como o usuário provavelmente vai perguntar, não repetir o que
já está no título.

O que continua valendo como limitação, sem eufemismo:

- **Não capta paráfrase que não tenha sido antecipada.** `termos_busca` cobre o vocabulário que
  alguém previu ao escrever o item. Uma formulação que ninguém imaginou continua sem recuperar
  nada, e a manutenção desse campo é trabalho humano recorrente.
- **Não entende negação nem contexto.** "não preciso de PGR" e "preciso de PGR" recuperam os
  mesmos itens.
- **O casamento por prefixo aproxima palavras que só parecem próximas.** "trabalho" e
  "trabalhador" casam, o que aqui ajuda, mas é sorte do domínio e não garantia do método.
- **Favorece quem já conhece o vocabulário do domínio.** Isso é aceitável para o público-alvo,
  que é profissional de SST e RH, e seria inaceitável para o público geral.

A mitigação é a recusa: quando a busca não recupera item que sustente a resposta, o contexto chega
vazio ou fraco e Nora recusa em vez de improvisar. A falha de recuperação vira recusa, não
alucinação. O custo aparece como falso positivo de recusa, que é medido em `eval.py`.

Trocar por busca semântica é a evolução natural, e traria dependência pesada e uma nova classe de
erro (recuperação confiante de item irrelevante). Para uma base de 25 itens com vocabulário
estável, o ganho não justificaria o custo.
