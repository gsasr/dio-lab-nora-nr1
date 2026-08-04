# Fontes a verificar

> **Estado atual: nenhum item da base foi validado em fonte primária.**
> Todos os 20 itens de `data/base_normativa.json` estão com `"verificado": false`.
> Este documento é o roteiro de trabalho manual do autor para mudar isso.

## Como usar este documento

Cada item da base tem um campo `verificado`, hoje `false` em todos. Para marcar um item
como `true` é preciso:

1. Abrir o documento normativo primário indicado na coluna "Fonte a consultar";
2. Conferir se o texto do campo `conteudo` é sustentado pelo dispositivo;
3. Preencher o campo `url` com o link oficial (hoje todos estão vazios de propósito, para
   não registrar link não conferido);
4. Ajustar `referencia` para o dispositivo exato (artigo, item, portaria);
5. Só então mudar `verificado` para `true`.

Itens cujo `conteudo` começa com `[PENDENTE DE VERIFICAÇÃO EM FONTE PRIMÁRIA]` precisam de
duas coisas: a verificação e a redação do conteúdo, que hoje não existe. Enquanto estiverem
pendentes, `check_fontes.py` impede que sejam usados como resposta esperada no golden set.

## Documentos primários

| Documento | Onde encontrar | Itens que dependem dele |
|---|---|---|
| Portaria MTE nº 765/2025 | Diário Oficial da União e portal gov.br do Ministério do Trabalho e Emprego | KB-001, KB-002 |
| Portaria MTE nº 1.419/2024 | Diário Oficial da União e portal gov.br do MTE | KB-004 |
| NR-1, capítulo 1.5 (texto consolidado vigente) | Página de Normas Regulamentadoras do MTE | KB-003, KB-005, KB-006, KB-007, KB-009, KB-010, KB-016, KB-017, KB-018, KB-020 |
| NR-1, capítulo 1.4 (obrigações do empregador) | Página de Normas Regulamentadoras do MTE | KB-014 |
| NR-5 (CIPA) | Página de Normas Regulamentadoras do MTE | KB-015 |
| Eventuais anexos, notas técnicas ou guias do MTE sobre fatores psicossociais | Portal gov.br do MTE | KB-008, KB-013 |
| Ato normativo que fixa o critério de dupla visita e o prazo de 90 dias | Diário Oficial da União | KB-012 |

## Fila de verificação por item

Ordenada por impacto: itens no topo sustentam mais respostas do golden set.

| Item | Tema | O que confirmar | Prioridade |
|---|---|---|---|
| KB-001 | vigencia | Número, data e ementa da Portaria 765/2025, e a data exata de 26/05/2026 | Alta |
| KB-004 | pgr_gro | Número, data e ementa da Portaria 1.419/2024 e o dispositivo alterado na NR-1 | Alta |
| KB-005 | pgr_gro | Dispositivos que definem GRO, PGR, inventário de riscos e plano de ação | Alta |
| KB-007 | identificacao_perigos | Que o objeto da identificação são as condições e a organização do trabalho | Alta |
| KB-012 | fiscalizacao | Dispositivo que fixa a dupla visita e a contagem dos 90 dias | Alta |
| KB-011 | fiscalizacao | Confirmar a ausência de instrumento padronizado publicado (verificação negativa) | Alta |
| KB-002 | vigencia | Base normativa do caráter educativo do período mai/2025 a mai/2026 | Média |
| KB-003 | vigencia | Efeito jurídico do fim da fase orientativa | Média |
| KB-006 | pgr_gro | Ciclo de gerenciamento aplicado aos fatores psicossociais | Média |
| KB-014 | papeis_responsabilidades | Dispositivo de obrigações do empregador aplicável ao GRO | Média |
| KB-016 | evidencia_documental | Exigência de registro no inventário de riscos e no plano de ação | Média |
| KB-009 | identificacao_perigos | Confirmar que a norma não fixa rol obrigatório de fontes de dados | Média |
| KB-017 | evidencia_documental | Exigências de documentação e rastreabilidade do processo | Média |
| KB-020 | limites_escopo | Que a norma não prescreve rol fechado de medidas | Média |
| KB-019 | limites_escopo | Não é dispositivo normativo, é regra de escopo do projeto. Revisar redação, não fonte | Baixa |

## Itens pendentes de redação

Estes cinco itens não têm conteúdo. Precisam de pesquisa antes de qualquer redação.

| Item | Pergunta em aberto |
|---|---|
| KB-008 | Existe rol ou taxonomia oficial de categorias de fatores de risco psicossocial? Qual? |
| KB-010 | Há critério, escala ou matriz de gradação exigida para avaliar risco psicossocial, ou o método fica a cargo da organização? |
| KB-013 | Existe roteiro ou orientação pública da Inspeção do Trabalho sobre pontos de exame neste tema? |
| KB-015 | Quais dispositivos tratam da participação dos trabalhadores e da CIPA na identificação de perigos psicossociais? |
| KB-018 | Qual o prazo de guarda dos documentos do PGR, a forma admitida e as regras de disponibilização? |

## Verificação negativa

KB-011 afirma uma ausência: a de instrumento padronizado nacional de fiscalização. Ausência é
mais difícil de comprovar do que presença. O procedimento aceito aqui é registrar a data da
busca, os portais consultados e os termos usados, e revisar periodicamente. Se em algum momento
o MTE publicar um instrumento desse tipo, KB-011 deixa de valer e precisa ser reescrito, junto
com os casos G09 e G22 do golden set.
