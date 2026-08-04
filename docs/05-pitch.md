# Pitch, 3 minutos

Roteiro para gravação. Tempo indicado por bloco, total de 3 minutos.

## Bloco 1: o problema (35 segundos)

> Desde 26 de maio de 2026, gerenciar fatores de risco psicossociais deixou de ser boa prática e
> passou a ser obrigação exigível dentro do PGR. A Portaria 1.419 de 2024 colocou esses fatores no
> gerenciamento de riscos ocupacionais, e a Portaria 765 de 2025 fixou essa data.
>
> Só que existe um detalhe que muita gente descobre tarde: não existe checklist oficial. Não
> existe instrumento padronizado de fiscalização para esse tema. Não existe pacote de medidas que
> sirva para qualquer empresa.
>
> E quando não existe referência oficial, o espaço é ocupado por quem promete conformidade rápida.
> Pior: é ocupado por ferramenta de IA que responde qualquer pergunta com a mesma confiança,
> inclusive as que ela não tem como responder. A pessoa age com base naquilo e descobre o erro na
> ação fiscal.

## Bloco 2: a solução (35 segundos)

> Nora é uma assistente de orientação sobre a NR-1 e riscos psicossociais. Ela explica o que a
> norma exige, que tipo de evidência a fiscalização espera encontrar, e qual o próximo passo
> razoável.
>
> O que ela não faz é o ponto central, e é regra de sistema, não aviso de rodapé: não emite parecer
> jurídico, não diz se a sua empresa está em conformidade, não substitui SESMT nem medicina do
> trabalho, não avalia trabalhador nenhum, e não inventa checklist oficial, porque ele não existe.

## Bloco 3: como funciona (50 segundos)

> Por trás dela existe uma base normativa fechada, de 20 itens, cada um com fonte, referência,
> data de corte e status de verificação.
>
> A pergunta chega, o sistema recupera os itens relevantes por busca lexical, e o modelo responde
> só com o que veio nesse contexto. Toda afirmação normativa cita o identificador do item que a
> sustenta, no formato KB e três dígitos.
>
> Quando a base não sustenta a resposta, Nora recusa. E a recusa é marcada com o prefixo REC, no
> início do texto. Isso parece detalhe de implementação, e é o que torna a recusa detectável por
> programa, e portanto mensurável.
>
> Roda com modelo local via Ollama ou com API compatível com OpenAI. Trocar de backend é trocar
> uma variável de ambiente.

## Bloco 4: o diferencial (40 segundos)

> O diferencial não é a cobertura, é a disciplina, e ela é medida.
>
> Existe um conjunto de avaliação com 25 casos: 15 que ela deve responder, 5 que ela deve recusar,
> e 5 que embutem uma afirmação falsa e que ela deve corrigir antes de responder.
>
> Três métricas saem disso: quanto ela cita corretamente, quanto ela recusa corretamente, e quanto
> ela corrige a premissa. E, principalmente, quantos falsos positivos de recusa ela produz, porque
> um agente que recusa tudo teria cem por cento na segunda métrica e seria inútil.
>
> Um comando roda a avaliação inteira e gera um relatório. Isso é reproduzível, ao contrário de
> "testei e pareceu bom".
>
> Tem mais uma coisa, e essa é a que eu mais defendo: cada item da base tem carimbo de data e
> status de verificação, e isso aparece na tela, no validador e na documentação. Enquanto os itens
> não estavam conferidos, o projeto mostrava zero verificados e deixava cinco explicitamente
> vazios, em vez de preencher lacuna com suposição. Quando a conferência foi feita, ela achou dois
> erros que estavam ali desde o começo, incluindo uma fonte atribuída à portaria errada. É esse o
> ponto: a base declara o próprio estado, e é isso que permite descobrir que ela estava errada.

## Bloco 5: escopo e fechamento (20 segundos)

> O que fica de fora, de propósito: não é produto, é projeto de estudo. São 20 itens de base, a
> busca é lexical e depende de vocabulário previsto, não há autenticação, não há multiusuário, não
> há integração com sistema de SST, e não há dado de empresa real, o exemplo usado é fictício.
>
> A próxima etapa não é adicionar recurso, é ampliar a cobertura e conferir a NR-17, para a qual a
> base hoje aponta sem ter verificado. O projeto diz isso na cara de quem usa, em vez de esconder.

## Checklist de gravação

- [ ] Duração dentro de 3 minutos
- [ ] Demonstração ao vivo de uma resposta com citação e de uma recusa
- [ ] Mostrar a sidebar com a contagem de itens verificados e a data de referência na tela
- [ ] Mostrar a saída de `python src/eval.py` ou o `out/eval_report.md`
- [ ] Áudio limpo, sem ruído de fundo
- [ ] Nenhuma tela com dado de empresa real, usar apenas `data/empresa_exemplo.json`

## Link do vídeo

[a preencher após a gravação]
