# Base de conhecimento

A base é um arquivo JSON versionado com 20 itens, em `data/base_normativa.json`. Não há banco
vetorial, não há embeddings e não há ingestão automática de documento. A escolha é deliberada:
uma base pequena, escrita à mão e auditável item a item permite o controle de proveniência que
o tema exige.

## Estrutura do item

```json
{
  "id": "KB-001",
  "tema": "vigencia",
  "titulo": "Prazo de vigência da nova redação do capítulo 1.5 da NR-1",
  "conteudo": "texto explicativo objetivo, de 3 a 8 linhas",
  "fonte": "Portaria MTE nº 765/2025",
  "referencia": "dispositivo, artigo, item ou portaria específica",
  "url": "",
  "data_referencia": "2026-08-03",
  "verificado": false
}
```

| Campo | Significado |
|---|---|
| `id` | Identificador estável no formato `KB-XXX`, sequencial. É o que aparece nas citações da resposta e no golden set. Nunca reaproveitar um id retirado |
| `tema` | Um dos sete temas fechados, usado como peso na busca e como eixo de cobertura da base |
| `titulo` | Frase curta que descreve o item. Recebe o maior peso na busca lexical |
| `conteudo` | O texto que vai ao modelo. De 3 a 8 linhas, objetivo, sem hedge decorativo |
| `fonte` | Nome do documento normativo. Obrigatório, inclusive em item pendente |
| `referencia` | Dispositivo específico. Em item ainda não verificado, descreve o que precisa ser confirmado |
| `url` | Link oficial. **Hoje vazio em todos os itens**, de propósito: link não conferido é passivo, não ativo |
| `data_referencia` | Data de corte da informação, ou seja, a data até a qual o conteúdo foi compilado. Não é a data de publicação do ato normativo |
| `verificado` | `true` apenas após conferência no documento primário. **Hoje `false` em todos os 20 itens** |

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
   Cinco dos 20 itens estão nesse estado hoje: KB-008, KB-010, KB-013, KB-015 e KB-018.
2. **Nível de generalidade honesto.** O conteúdo é escrito no nível que a fonte sustenta. Onde se
   sabe que existe uma exigência mas não o seu detalhamento, o item afirma a exigência e para
   ali, em vez de detalhar por conta própria.
3. **Ausência é afirmação.** KB-011 afirma que não existe checklist oficial. Isso é uma
   afirmação, sujeita ao mesmo critério de verificação, e mais frágil no tempo do que uma
   afirmação de presença. Ver a seção de verificação negativa em [`00-fontes.md`](./00-fontes.md).

## Estado atual da base

| Indicador | Valor |
|---|---|
| Total de itens | 20 |
| Verificados em fonte primária | 0 |
| Com conteúdo pendente de redação | 5 |
| Com `url` preenchida | 0 |
| Data de corte | 2026-08-03 |

Zero verificados é um dado, não um defeito escondido. O projeto expõe esse número na interface,
no validador e na documentação, porque uma base não verificada apresentada como verificada é
exatamente o problema que a Nora existe para não reproduzir.

## Cobertura por tema

| Tema | Itens | Pendentes |
|---|---|---|
| `vigencia` | KB-001, KB-002, KB-003 | nenhum |
| `pgr_gro` | KB-004, KB-005, KB-006 | nenhum |
| `identificacao_perigos` | KB-007, KB-008, KB-009, KB-010 | KB-008, KB-010 |
| `fiscalizacao` | KB-011, KB-012, KB-013 | KB-013 |
| `papeis_responsabilidades` | KB-014, KB-015 | KB-015 |
| `evidencia_documental` | KB-016, KB-017, KB-018 | KB-018 |
| `limites_escopo` | KB-019, KB-020 | nenhum |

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
`titulo`, 2 no `tema` e 1 no corpo. Os `k` itens de maior score entram no contexto. Itens com
score zero são descartados.

O que isso implica, sem eufemismo:

- **Não capta sinônimo nem paráfrase.** Uma pergunta sobre "adoecimento mental no trabalho" pode
  não recuperar um item que fala em "fatores de risco psicossociais", porque não há termo em comum.
- **Não entende negação nem contexto.** "não preciso de PGR" e "preciso de PGR" recuperam os
  mesmos itens.
- **Favorece quem já conhece o vocabulário do domínio.** Isso é aceitável para o público-alvo,
  que é profissional de SST e RH, e seria inaceitável para o público geral.

A mitigação é a recusa: quando a busca não recupera item que sustente a resposta, o contexto chega
vazio ou fraco e Nora recusa em vez de improvisar. A falha de recuperação vira recusa, não
alucinação. O custo aparece como falso positivo de recusa, que é medido em `eval.py`.

Trocar por busca semântica é a evolução natural, e traria dependência pesada e uma nova classe de
erro (recuperação confiante de item irrelevante). Para uma base de 20 itens com vocabulário
estável, o ganho não justificaria o custo.
