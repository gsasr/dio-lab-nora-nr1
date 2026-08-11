# Pitch, 3 minutos

Roteiro para gravação. São 468 palavras faladas, o que dá cerca de 3 minutos e 7 segundos
a 150 palavras por minuto. Se você fala mais rápido, sobra tempo para a demonstração.

## Bloco 1: o problema (35 segundos)

> Desde 26 de maio de 2026, gerenciar fatores de risco psicossociais deixou de ser boa prática e
> virou obrigação exigível dentro do PGR.
>
> Só que não existe checklist oficial. Não existe instrumento padronizado de fiscalização para esse
> tema, e quem diz isso, com essas palavras, é o próprio Ministério do Trabalho.
>
> Esse vácuo é ocupado por quem promete conformidade rápida, e por ferramenta de IA que responde
> tudo com a mesma confiança, inclusive o que não sabe. A pessoa age com base naquilo e descobre o
> erro na ação fiscal.

## Bloco 2: a solução (30 segundos)

> Nora orienta sobre a NR-1 e riscos psicossociais: o que a norma exige, que evidência a
> fiscalização espera encontrar, qual o próximo passo razoável.
>
> O que ela não faz é o ponto central, e é regra de sistema, não aviso de rodapé. Não emite parecer
> jurídico. Não diz se a sua empresa está em conformidade. Não substitui SESMT nem medicina do
> trabalho. E não inventa checklist oficial, porque ele não existe.

## Bloco 3: como funciona (35 segundos)

> Por trás dela existe uma base fechada de 25 itens, cada um com fonte, dispositivo específico,
> link oficial e status de verificação.
>
> A pergunta chega, o sistema recupera os itens relevantes, e o modelo responde só com o que veio
> nesse contexto, citando o identificador que sustenta cada afirmação.
>
> E o comportamento dela é declarado, não deduzido. Sem base para responder, ela recusa e marca com
> REC. Se a pergunta embute uma afirmação falsa, ela corrige e marca com COR. Parece detalhe de
> implementação, e é o que torna esses comportamentos mensuráveis por programa.

## Bloco 4: o diferencial (55 segundos)

> São 29 casos de avaliação: 19 que ela deve responder, 5 que deve recusar, 5 que deve corrigir.
> Cinco métricas, e duas existem só para desconfiar das outras: quantas vezes ela recusa o que
> deveria responder, e quantas marca correção onde não havia erro. Sem esse contrapeso, um agente
> que recusasse tudo teria cem por cento.
>
> Mas o que eu mais defendo não é número nenhum. É que a base declara o próprio estado, e foi isso
> que permitiu descobrir que ela estava errada.
>
> Conferindo em fonte primária, achei uma disposição que eu atribuía a uma portaria que não continha
> nada daquilo. Achei uma retificação no Diário Oficial que o texto consolidado do portal ainda não
> incorporou. E achei uma notícia oficial que saiu do ar, o que derrubou um item para não verificado.

## Bloco 5: escopo e fechamento (30 segundos)

> Nenhum desses erros apareceu por acaso. Cada um apareceu porque havia um mecanismo obrigando a
> olhar.
>
> Não é produto, é projeto de estudo: 25 itens, um deles não verificado e assinalado como tal, a
> busca depende de vocabulário previsto, e o exemplo de empresa é fictício.
>
> A métrica mais baixa do projeto diz que quase três em cada dez frases com cara de norma não
> apontam para item nenhum. Isso está publicado no repositório, ao lado dos números bons.

## Checklist de gravação

- [ ] Duração dentro de 3 minutos
- [ ] Demonstração ao vivo de uma resposta com citação, de uma recusa e de uma correção de premissa
- [ ] Mostrar a sidebar com a contagem de itens verificados e a data de referência na tela
- [ ] Mostrar a saída de `python src/eval.py --dry-run`, que é rápida, ou o `out/eval_report.md`
- [ ] Áudio limpo, sem ruído de fundo
- [ ] Nenhuma tela com dado de empresa real, usar apenas `data/empresa_exemplo.json`

## Números para conferir antes de gravar

Estes mudam a cada execução. Rode `python src/eval.py --dry-run` e `python src/check_fontes.py`
antes de falar qualquer um deles.

| O que | Valor em 11/08/2026 |
|---|---|
| Itens na base | 25, sendo 24 verificados |
| Casos de avaliação | 29, na composição 19/5/5 |
| Recuperação, citação, recusa e correção de premissa | 100% |
| Densidade de citação | 72% |

## Link do vídeo

[a preencher após a gravação]
