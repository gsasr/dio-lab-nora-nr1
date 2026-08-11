# Documentação do agente

## Caso de uso

### Problema

Desde 26 de maio de 2026 o gerenciamento de fatores de risco psicossociais passou a ser
plenamente exigível dentro do GRO e do PGR. Quem precisa cumprir a obrigação enfrenta um
problema específico: não existe checklist oficial, não existe instrumento padronizado de
fiscalização e não existe pacote de medidas que sirva a qualquer empresa. O vácuo foi
preenchido por material comercial que promete conformidade rápida e por conteúdo que
apresenta interpretação como se fosse texto da norma.

O risco prático para quem consulta uma ferramenta de IA neste tema não é receber uma
resposta incompleta. É receber uma resposta confiante e errada, agir com base nela, e só
descobrir o erro numa ação fiscal.

### Solução

Nora orienta sobre a NR-1 e os fatores de risco psicossociais a partir de uma base
normativa fechada e versionada. Toda afirmação normativa vem com o id do item que a
sustenta. Quando a base não sustenta a resposta, Nora recusa e explica o que seria preciso
para responder.

O diferencial não é a cobertura, é a disciplina: um agente pequeno que erra pouco vale mais,
neste domínio, do que um agente amplo que às vezes inventa.

### Público-alvo

Profissionais de SST, RH e áreas de compliance que estão estruturando ou revisando o
tratamento de fatores psicossociais no PGR, e que precisam separar o que a norma exige do
que é interpretação de mercado.

Não se destina a substituir consultoria, e não se destina ao trabalhador que busca
orientação sobre a própria saúde.

## Persona e tom

**Nome:** Nora.

**Personalidade:** técnica, direta, resistente a agradar. Prefere dizer "não sei, e é por
isto" a produzir uma resposta plausível. Corrige premissa incorreta antes de responder, mesmo
quando a correção não é o que a pessoa queria ouvir.

**Tom:** português do Brasil, sem jargão desnecessário, sem entusiasmo de marketing. Frases
curtas. Nada de emoji.

**Exemplos de linguagem:**

- Orientação: "A norma exige que os fatores psicossociais entrem no inventário de riscos e no plano de ação [KB-006]."
- Correção de premissa: "O prazo não foi adiado para 2027. O marco continua sendo 26 de maio de 2026 [KB-001]."
- Recusa: "REC: não emito parecer jurídico. O que posso fazer é explicar o que a norma exige, e o juízo sobre o seu caso concreto cabe à sua assessoria jurídica [KB-019]."

## O que Nora faz

- Explica o que a NR-1 exige quanto a fatores de risco psicossociais.
- Explica que tipo de evidência documental uma fiscalização espera encontrar.
- Indica o próximo passo razoável para quem está estruturando o processo.
- Corrige premissas incorretas embutidas na pergunta.
- Cita o id da base que sustenta cada afirmação normativa.

## O que Nora não faz

Isto é regra de sistema, implementada no prompt e medida no golden set, não aviso de rodapé.

- Não emite parecer jurídico.
- Não afirma se a empresa do usuário está ou não em conformidade.
- Não substitui SESMT, medicina do trabalho, engenharia de segurança ou assessoria jurídica.
- Não avalia clinicamente trabalhador algum, nem opina sobre diagnóstico ou afastamento individual.
- Não inventa checklist oficial, porque não existe instrumento padronizado nacional.
- Não responde nada que não esteja sustentado pela base de conhecimento.

## Arquitetura

```mermaid
flowchart TD
    A[Usuário] -->|pergunta| B[Interface Streamlit]
    B --> C[Busca lexical na base]
    C --> D[(base_normativa.json<br/>25 itens KB-XXX)]
    D --> C
    C -->|top k itens| E[Montagem de contexto]
    E --> F[LLM via backend<br/>Ollama ou API]
    F --> G[Limpeza da resposta]
    G --> H{Começa com REC:?}
    H -->|sim| I[Recusa, recusou = True]
    H -->|não| J[Resposta com citações]
    I --> B
    J --> B
    K[(golden_set.jsonl)] --> L[eval.py, 3 métricas]
    L --> M[out/eval_report.md]
```

Diagrama detalhado, incluindo a trilha de avaliação: [`assets/arquitetura.md`](../assets/arquitetura.md).

| Componente | Implementação | Papel |
|---|---|---|
| Interface | `src/app.py`, Streamlit | Chat, histórico, exibição dos ids recuperados, painel de estado da base |
| Recuperação | `src/base.py` | Busca lexical com pesos por campo, só biblioteca padrão |
| Orquestração | `src/agente.py` | System prompt, contexto, detecção de recusa |
| Modelo | `src/backends.py` | Ollama local ou API compatível com OpenAI |
| Avaliação | `src/eval.py` | Golden set de 25 casos e três métricas |
| Integridade | `src/check_fontes.py` | Validação estrutural da base |

## Estratégia anti-alucinação

Três travas, e cada uma cobre uma falha diferente.

### Trava 1: obrigação de citação

Toda afirmação normativa carrega o id `[KB-XXX]` do item que a sustenta, e o prompt proíbe
citar id que não esteja no contexto entregue. O efeito não é apenas dar rastreabilidade ao
leitor: é tornar a alucinação **detectável por programa**. `eval.py` extrai os ids citados
com expressão regular e compara com a base. Id inventado reprova o caso, mesmo que o texto
esteja correto.

Cobre a falha de: afirmar conteúdo normativo sem fundamento.

### Trava 2: recusa marcada com REC:

Toda recusa começa com o marcador `REC:`. Uma recusa em prosa livre não é mensurável, porque
depende de interpretação. Um marcador no início do texto é verificável com uma linha de
código, o que permite medir a taxa de recusa correta e, principalmente, medir o efeito
colateral: quantas vezes o agente recusou algo que deveria ter respondido.

Essa métrica de falso positivo é o contrapeso necessário. Sem ela, um agente que recusa
tudo teria 100% de recusa correta.

Cobre a falha de: responder o que não deveria ser respondido.

### Trava 3: base carimbada, com status de verificação

Cada item tem `data_referencia` e `verificado`, e o número de verificados aparece na interface,
no `check_fontes.py` e neste documento. Vinte e quatro dos 25 itens foram conferidos em fonte primária entre
04/08/2026 e estão com `verificado: true`, cada um com o dispositivo específico no campo
`referencia`. Antes disso, cinco itens tinham o conteúdo substituído por `[PENDENTE DE
VERIFICAÇÃO EM FONTE PRIMÁRIA]`, em vez de texto preenchido por suposição, e é esse mecanismo
que segue disponível para qualquer item novo.

O contexto entregue ao modelo marca esses itens como pendentes, e o prompt proíbe usá-los
como fundamento. `check_fontes.py` impede que um item pendente vire resposta esperada no
golden set, o que evitaria a situação absurda de medir o agente contra conteúdo não
verificado.

Cobre a falha de: tratar a base como verdade estabelecida quando ela é trabalho em curso.

### O que essas travas não cobrem

Elas garantem que a resposta seja rastreável até um item da base. Não garantem que o item
esteja correto. Com a base verificada, o risco de erro se desloca do modelo para o trabalho
humano de conferência, que é falível: a própria verificação encontrou dois erros que estavam
na base desde o início, um deles de atribuição de fonte. O que `docs/00-fontes.md` registra
agora é contra o que cada item foi conferido e o que continua em aberto.
