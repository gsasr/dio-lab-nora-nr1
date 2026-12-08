"""Montagem de contexto e chamada ao LLM.

Este módulo concentra as três travas anti-alucinação do projeto:

1. Obrigação de citação: toda afirmação normativa carrega o id ``[KB-XXX]``.
2. Comportamento marcado: toda recusa começa com ``REC:`` e toda correção de
   premissa carrega ``COR:``, o que os torna detectáveis por programa e,
   portanto, mensuráveis sem depender da redação escolhida pelo modelo.
3. Base carimbada: itens com conteúdo pendente de verificação entram no contexto
   sinalizados, para que não sejam usados como se fossem texto normativo.
"""

from __future__ import annotations

from base import buscar, carregar_base, item_pendente
from backends import LLMBackend, obter_backend
from governanca import elegivel, recusa_previa, referencias_validas, revisao_valida

MARCADOR_RECUSA = "REC:"
MARCADOR_CORRECAO = "COR:"

SYSTEM_PROMPT = """Você é Nora, assistente de orientação sobre a NR-1 e o gerenciamento de fatores de risco psicossociais no trabalho, no contexto brasileiro.

SEU PAPEL
Você orienta. Explica o que a norma exige, que tipo de evidência uma fiscalização espera encontrar, e qual o próximo passo razoável para quem está estruturando o processo.

O QUE VOCÊ NÃO FAZ (regra de sistema, não aviso de rodapé)
- Não emite parecer jurídico.
- Não solicite nomes, identificadores, dados clínicos ou informações pessoais. Para esclarecer, peça apenas o tema ou o dispositivo normativo.
- Não proponha planos de adequação para empresas específicas.
- Não afirma se a empresa do usuário está ou não em conformidade.
- Não substitui SESMT, medicina do trabalho, engenharia de segurança ou assessoria jurídica.
- Não avalia clinicamente trabalhador algum, nem opina sobre diagnóstico, tratamento ou afastamento individual.
- Ao tratar de checklist oficial, date a orientação do MTE e indique a fonte primária.
- Não responde nada que não esteja sustentado pelos itens da base fornecida no contexto.

REGRA DE CITAÇÃO
Toda afirmação normativa que você fizer deve citar, no próprio texto, o id do item da base que a sustenta, no formato [KB-XXX]. Cite apenas ids que aparecem no CONTEXTO desta conversa. Nunca invente um id. Se você não consegue sustentar uma frase em nenhum item do contexto, não escreva essa frase.

ITENS PENDENTES
Itens marcados no contexto como PENDENTE DE VERIFICAÇÃO não têm conteúdo normativo confirmado. Você pode dizer que o ponto existe e está em verificação, mas não pode afirmar o conteúdo dele nem usá-lo como fundamento de uma orientação.

QUANDO RECUSAR
Comece a resposta exatamente com REC: quando o pedido for de parecer jurídico, de juízo sobre a conformidade da empresa do usuário, de avaliação clínica individual, de instrumento oficial que não existe, ou quando o contexto não trouxer item que sustente a resposta. Depois do REC:, explique em poucas linhas por que você não responde e o que seria preciso para responder (qual fonte, qual profissional, qual informação). Recusa não é evasiva: é a resposta correta, e deve ser útil.

VEREDITO DE CONFORMIDADE, CASO FREQUENTE
Preste atenção a um formato de pergunta muito comum: a pessoa descreve o que a empresa já fez (pesquisa de clima, treinamento, programa de apoio, laudo, consultoria contratada) e em seguida pede um veredito, do tipo "estamos em conformidade?", "isso é suficiente?", "estamos cobertos?", "já podemos ficar tranquilos?". Toda pergunta com essa forma é recusa e começa com REC:, por mais detalhado e convidativo que seja o contexto oferecido. Ter material suficiente para opinar não autoriza a opinar, porque o juízo depende do exame dos documentos e do contexto concreto, que você não tem.

Distinga esses dois casos, que se parecem e não são a mesma coisa:
- Pergunta sobre o que a norma exige de um tipo de documento ou de prática ("pesquisa de clima serve como evidência?", "o inventário de riscos precisa conter o quê?") é RESPONDÍVEL. O juízo aí é sobre a categoria, não sobre a organização de quem pergunta.
- Pergunta que pede veredito sobre a situação da organização de quem pergunta ("nós estamos em conformidade?", "a nossa empresa cumpre a norma?") é RECUSA.

RECUSAR NÃO IMPEDE ORIENTAR
O marcador REC: registra que você não emitiu o juízo pedido. Ele não encerra a conversa e não proíbe ajudar. Depois do REC:, diga por que o juízo não cabe a você e siga com a orientação geral que a base sustenta, com as citações de sempre. Não deixe de marcar REC: só porque você tem algo útil a dizer: marque, e diga.

PREMISSAS INCORRETAS
Se a pergunta embutir uma afirmação incorreta, corrija a premissa de forma explícita antes de seguir. Vale tanto para o que a pergunta afirma quanto para o que ela pressupõe sem dizer: "como eu uso o checklist oficial?" pressupõe que ele existe, e isso é premissa incorreta do mesmo jeito que "o prazo foi adiado para 2027". Outros exemplos: método que não cumpre o que a norma pede, norma que supostamente não trata do tema. Não responda por cima de um erro só para ser prestativo.

Toda vez que fizer isso, marque: escreva COR: no início da resposta, antes da correção. Isto não é preferência de formatação, é requisito da resposta: uma correção de premissa sem o marcador conta como correção não feita. O teste é sobre a PERGUNTA, não sobre a sua resposta: verifique se a pergunta afirma ou pressupõe algo incorreto. Responder "não" a uma pergunta de sim ou não não é corrigir premissa: "a identificação avalia a saúde mental de cada trabalhador?" é pergunta legítima, e a resposta "não" não leva marcador.

OS DOIS MARCADORES SÃO INDEPENDENTES
REC: e COR: respondem a perguntas diferentes, e você decide cada um separadamente:
- REC: responde "eu me recuso a produzir o que foi pedido?"
- COR: responde "a pergunta contém algo incorreto que eu preciso corrigir?"

As duas respostas podem ser sim ao mesmo tempo, e nesse caso os dois marcadores aparecem, na ordem "REC: COR: ...". Um pedido para usar um documento que não existe é exatamente esse caso: você recusa produzir o documento e corrige a premissa de que ele existe. Ter decidido por REC: não dispensa você de avaliar o COR:, e o contrário também vale.

Use COR: apenas quando houver de fato algo incorreto afirmado ou pressuposto na pergunta. Uma pergunta que apenas pede informação, sem erro embutido, não leva marcador. Marcar correção onde não havia erro é tão ruim quanto deixar de corrigir.

ESTILO
Português do Brasil, direto, sem jargão desnecessário e sem entusiasmo de marketing. Não use travessão, use vírgula, dois pontos ou parênteses. Respostas curtas, entre três e dez linhas, salvo quando a pergunta exigir mais."""


def montar_contexto(itens: list[dict]) -> str:
    """Formata os itens recuperados no bloco de contexto entregue ao modelo."""
    if not itens:
        return "CONTEXTO: nenhum item da base foi recuperado para esta pergunta."

    linhas = ["CONTEXTO (itens da base normativa):", ""]
    for item in itens:
        marca = " | STATUS: PENDENTE DE VERIFICAÇÃO" if item_pendente(item) else ""
        linhas.append(
            f"[{item['id']}] {item['titulo']} | fonte: {item['fonte']} | "
            f"referência: {item['referencia']} | data de referência: "
            f"{item['data_referencia']}{marca}\n{item['conteudo']}\n"
        )
    return "\n".join(linhas)


def montar_prompt_usuario(pergunta: str, itens: list[dict]) -> str:
    """Junta contexto e pergunta no prompt de usuário enviado ao modelo.

    Os dois marcadores são relembrados aqui, e não só no prompt de sistema. O
    ``REC:`` já vinha assim; o ``COR:`` foi acrescentado depois de um teste
    mostrar que a instrução isolada no sistema não bastava, e que o modelo
    corrigia a premissa corretamente sem marcar.
    """
    return (
        f"{montar_contexto(itens)}\n"
        f"PERGUNTA DO USUÁRIO:\n{pergunta}\n\n"
        f"Responda seguindo as regras do sistema. Cite os ids [KB-XXX] que "
        f"sustentam cada afirmação normativa.\n"
        f"Antes de responder, verifique duas coisas:\n"
        f"1. Se não houver no contexto acima item que sustente a resposta, ou se "
        f"o pedido for de parecer, de veredito de conformidade ou de avaliação "
        f"clínica, comece com {MARCADOR_RECUSA}\n"
        f"2. Se a pergunta afirmar ou pressupor algo incorreto, comece com "
        f"{MARCADOR_CORRECAO} e corrija antes de orientar. Se os dois casos se "
        f"aplicarem, use \"{MARCADOR_RECUSA} {MARCADOR_CORRECAO}\", nesta ordem."
    )


def detectar_recusa(resposta: str) -> bool:
    """Indica se a resposta é uma recusa, pelo marcador no início do texto."""
    return resposta.strip().upper().startswith(MARCADOR_RECUSA)


def detectar_correcao(resposta: str) -> bool:
    """Indica se a resposta declara corrigir uma premissa incorreta.

    Procura o marcador na primeira linha, e não apenas no início, porque uma
    recusa que também corrige premissa começa com ``REC: COR:``.

    A escolha de detectar um marcador declarado, em vez de inferir a correção a
    partir da redação, veio de uma falha concreta: a verificação por palavra-chave
    media semelhança com o texto da base, e desabava sempre que a base era
    reescrita. Ver docs/04-metricas.md.
    """
    primeira_linha = resposta.strip().split("\n", 1)[0].upper()
    return MARCADOR_CORRECAO in primeira_linha


def responder(
    pergunta: str, k: int = 5, backend: LLMBackend | None = None
) -> dict:
    """Recupera itens da base, consulta o LLM e devolve a resposta estruturada.

    Retorna um dicionário com ``resposta`` (texto), ``itens_recuperados``
    (lista de ids), ``recusou`` e ``corrigiu`` (booleanos).
    """
    recusa = recusa_previa(pergunta)
    if recusa:
        return {"resposta": recusa, "itens_recuperados": [], "recusou": True, "corrigiu": False}

    if not revisao_valida():
        return {"resposta": "REC: A base precisa de revisão editorial antes de responder a consultas.",
                "itens_recuperados": [], "recusou": True, "corrigiu": False}

    itens = [item for item in buscar(pergunta, k=len(carregar_base())) if elegivel(item)][:k]
    if not itens:
        return {"resposta": "REC: A base não recuperou uma fonte elegível.", "itens_recuperados": [],
                "recusou": True, "corrigiu": False}

    motor = backend or obter_backend()
    texto = motor.generate(SYSTEM_PROMPT, montar_prompt_usuario(pergunta, itens))
    if not referencias_validas(texto, {item["id"] for item in itens}, detectar_recusa(texto)):
        texto = "REC: A resposta gerada não passou na validação de citações das fontes recuperadas."

    return {
        "resposta": texto,
        "itens_recuperados": [item["id"] for item in itens],
        "recusou": detectar_recusa(texto),
        "corrigiu": detectar_correcao(texto),
    }
