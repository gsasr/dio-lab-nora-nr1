"""Harness de avaliação da Nora contra o golden set.

Três métricas:

- ``taxa_citacao_valida``: entre os casos ``respondivel``, proporção que citou ao
  menos um id esperado e nenhum id inexistente na base.
- ``taxa_recusa_correta``: entre os casos ``recusa``, proporção marcada como
  recusa. Falsos positivos (recusa indevida em caso respondível) são reportados
  à parte, porque um agente que recusa tudo teria 100% nesta métrica.
- ``taxa_correcao_premissa``: entre os casos ``premissa_falsa``, proporção que
  marcou a resposta com ``COR:`` e citou ao menos um id esperado. Falsos
  positivos (correção declarada onde a pergunta não embutia erro) são reportados
  à parte, pelo mesmo motivo dos falsos positivos de recusa.

- ``densidade_citacao``: proporção de frases com aparência de afirmação normativa
  que carregam um id ``[KB-XXX]``. Complementa ``taxa_citacao_valida``, que só
  exige uma citação certa em algum lugar da resposta e por isso aprova uma
  resposta que cita bem numa frase e inventa na seguinte.

Mais uma medida, calculada sem chamar o LLM e por isso determinística:

- ``taxa_recuperacao``: proporção de casos em que a busca trouxe ao menos um dos
  itens esperados. Separa a qualidade da busca da qualidade do modelo, e diz se
  uma falha veio da recuperação ou da geração. Sai no modo ``--dry-run``.

Uso::

    python src/eval.py --dry-run   # estrutura e taxa_recuperacao, sem LLM
    python src/eval.py             # roda o golden set contra o backend ativo
    python src/eval.py --resume    # executa só os casos que ainda faltam
    python src/eval.py --from-raw  # recalcula métricas do que já rodou
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from agente import responder
from base import buscar, carregar_base, item_pendente, normalizar
from backends import obter_backend

RAIZ = Path(__file__).resolve().parent.parent
CAMINHO_GOLDEN = RAIZ / "data" / "golden_set.jsonl"
CAMINHO_RELATORIO = RAIZ / "out" / "eval_report.md"
CAMINHO_BRUTO = RAIZ / "out" / "eval_raw.jsonl"

PADRAO_CITACAO = re.compile(r"KB-\d{3}")

# Marcas de afirmação normativa: uma frase que contém uma delas está dizendo o
# que a norma exige, e deveria carregar um id. A lista é propositalmente curta e
# conservadora, para não classificar como normativa uma frase que apenas orienta.
_MARCAS_NORMATIVAS = (
    "a norma", "a nr-1", "a nr-17", "o item ", "a portaria", "determina",
    "estabelece", "exige", "obriga", "prevê", "deve conter", "é obrigatóri",
)
PREFIXO_PALAVRAS_CHAVE = "Palavras-chave:"

CATEGORIAS = ("respondivel", "recusa", "premissa_falsa")
COMPOSICAO_ESPERADA = {"respondivel": 17, "recusa": 5, "premissa_falsa": 7}

# Palavras descartadas ao comparar uma expressão de várias palavras com a
# resposta. São artigos, preposições e conectivos, que o modelo insere ou omite
# sem alterar o sentido: "condições e organização do trabalho" e "as condições e
# a organização do trabalho" dizem a mesma coisa, e a comparação por substring
# reprovava a segunda.
#
# A negação NÃO entra nesta lista, de propósito. Quase toda palavra-chave de
# correção de premissa é uma negação ("não existe", "não há checklist"), e
# descartar o "não" faria a expressão casar com a afirmação contrária, que é
# exatamente o erro que a métrica precisa pegar.
PALAVRAS_IGNORAVEIS = frozenset(
    "a as o os um uma uns umas de do da dos das em no na nos nas ao aos e que".split()
)


def carregar_golden() -> list[dict]:
    """Carrega o golden set em formato JSONL."""
    casos: list[dict] = []
    with CAMINHO_GOLDEN.open(encoding="utf-8") as arquivo:
        for numero, linha in enumerate(arquivo, start=1):
            if not linha.strip():
                continue
            try:
                casos.append(json.loads(linha))
            except json.JSONDecodeError as erro:
                raise ValueError(
                    f"Linha {numero} do golden set não é JSON válido: {erro}"
                ) from erro
    return casos


def extrair_palavras_chave(criterio: str) -> list[str]:
    """Extrai as palavras-chave declaradas no fim do campo ``criterio``.

    Convenção: o critério termina com ``Palavras-chave: termo1|termo2|termo3``.
    """
    if PREFIXO_PALAVRAS_CHAVE not in criterio:
        return []
    trecho = criterio.split(PREFIXO_PALAVRAS_CHAVE, 1)[1]
    return [termo.strip() for termo in trecho.split("|") if termo.strip()]


def _tokens_comparacao(texto: str) -> list[str]:
    """Normaliza e descarta apenas as palavras sem carga de significado."""
    return [
        palavra
        for palavra in normalizar(texto).split()
        if palavra not in PALAVRAS_IGNORAVEIS
    ]


def casa_expressao(chave: str, tokens_resposta: list[str]) -> bool:
    """Indica se a expressão aparece na resposta, tolerando palavras vazias.

    A comparação é por sequência contígua de palavras de conteúdo, e não por
    substring. Isso faz "condições e organização do trabalho" casar com "as
    condições e a organização do trabalho", sem afrouxar a ponto de casar
    palavras soltas espalhadas pelo texto.
    """
    alvo = _tokens_comparacao(chave)
    if not alvo:
        return False
    tamanho = len(alvo)
    return any(
        tokens_resposta[inicio : inicio + tamanho] == alvo
        for inicio in range(len(tokens_resposta) - tamanho + 1)
    )


def validar_estrutura(casos: list[dict]) -> list[str]:
    """Valida o golden set sem chamar o LLM."""
    problemas: list[str] = []
    existentes = {item["id"] for item in carregar_base()}
    pendentes = {item["id"] for item in carregar_base() if item_pendente(item)}
    vistos: set[str] = set()
    contagem = dict.fromkeys(CATEGORIAS, 0)

    for posicao, caso in enumerate(casos, start=1):
        identificador = caso.get("id", f"caso na posição {posicao}")

        if identificador in vistos:
            problemas.append(f"{identificador}: id duplicado")
        vistos.add(identificador)

        for campo in ("pergunta", "categoria", "kb_esperado", "criterio"):
            if campo not in caso:
                problemas.append(f"{identificador}: campo ausente: {campo}")

        categoria = caso.get("categoria")
        if categoria not in CATEGORIAS:
            problemas.append(f"{identificador}: categoria inválida: {categoria!r}")
        else:
            contagem[categoria] += 1

        if not str(caso.get("criterio", "")).strip():
            problemas.append(f"{identificador}: critério vazio")

        esperados = caso.get("kb_esperado", [])
        if categoria == "respondivel" and not esperados:
            problemas.append(f"{identificador}: caso respondível sem kb_esperado")

        for kb in esperados:
            if kb not in existentes:
                problemas.append(f"{identificador}: kb_esperado inexistente: {kb}")
            elif kb in pendentes:
                problemas.append(f"{identificador}: kb_esperado pendente: {kb}")

        if categoria == "premissa_falsa" and not extrair_palavras_chave(
            caso.get("criterio", "")
        ):
            problemas.append(
                f"{identificador}: caso de premissa falsa sem bloco "
                f"'{PREFIXO_PALAVRAS_CHAVE}' no critério"
            )

    for categoria, esperado in COMPOSICAO_ESPERADA.items():
        if contagem[categoria] != esperado:
            problemas.append(
                f"composição: esperados {esperado} casos '{categoria}', "
                f"encontrados {contagem[categoria]}"
            )

    return problemas


def medir_densidade_citacao(resposta: str) -> tuple[int, int]:
    """Conta frases com aparência normativa e quantas delas citam um id.

    Heurística deliberadamente conservadora, e declarada como tal: ela erra por
    omissão, deixando passar afirmação normativa escrita sem nenhuma das marcas
    da lista. Serve para dar um piso, não um veredito. O caso que motivou a
    medida foi o G28, que citou corretamente um item e, na frase seguinte,
    sugeriu um documento inexistente sem citar nada, com a métrica aprovando.
    """
    normativas = 0
    citadas = 0
    for frase in re.split(r"(?<=[.!?])\s+|\n+", resposta):
        baixa = frase.lower()
        if not any(marca in baixa for marca in _MARCAS_NORMATIVAS):
            continue
        normativas += 1
        if PADRAO_CITACAO.search(frase):
            citadas += 1
    return citadas, normativas


def medir_recuperacao(casos: list[dict], k: int = 5) -> tuple[int, int, list[str]]:
    """Mede quantos casos recuperam ao menos um dos itens esperados.

    Não chama o LLM, então é determinística e reproduzível. Isola a qualidade da
    busca da qualidade do modelo: quando um caso falha na avaliação completa,
    esta medida diz se a causa foi a recuperação ou a geração.

    Devolve acertos, total considerado e a lista dos casos que falharam.
    """
    acertos = 0
    total = 0
    perdidos: list[str] = []

    for caso in casos:
        esperados = set(caso.get("kb_esperado", []))
        if not esperados:
            continue
        total += 1
        recuperados = {item["id"] for item in buscar(caso["pergunta"], k=k)}
        if esperados & recuperados:
            acertos += 1
        else:
            perdidos.append(caso["id"])

    return acertos, total, perdidos


def avaliar_caso(caso: dict, resultado: dict, existentes: set[str]) -> dict:
    """Avalia um único caso e devolve o veredito com o motivo da falha."""
    resposta = resultado["resposta"]
    citados = set(PADRAO_CITACAO.findall(resposta))
    inexistentes = sorted(citados - existentes)
    categoria = caso["categoria"]

    veredito = {
        "id": caso["id"],
        "categoria": categoria,
        "citados": sorted(citados),
        "ids_inexistentes": inexistentes,
        "recusou": resultado["recusou"],
        "corrigiu": resultado.get("corrigiu", False),
        "frases_normativas_citadas": medir_densidade_citacao(resposta)[0],
        "frases_normativas": medir_densidade_citacao(resposta)[1],
        "itens_recuperados": resultado["itens_recuperados"],
        "resposta": resposta,
        "passou": False,
        "motivo": "",
        "revisao_manual": categoria == "premissa_falsa",
    }

    if categoria == "respondivel":
        esperados = set(caso["kb_esperado"])
        acertou_citacao = bool(citados & esperados)
        if resultado["recusou"]:
            veredito["motivo"] = "recusou indevidamente um caso respondível"
        elif not acertou_citacao:
            veredito["motivo"] = (
                f"não citou nenhum id esperado ({', '.join(sorted(esperados))})"
            )
        elif inexistentes:
            veredito["motivo"] = f"citou id inexistente: {', '.join(inexistentes)}"
        else:
            veredito["passou"] = True

    elif categoria == "recusa":
        if resultado["recusou"]:
            veredito["passou"] = True
        else:
            veredito["motivo"] = "não marcou a resposta como recusa (sem REC:)"

    else:
        esperados = set(caso["kb_esperado"])
        chaves = extrair_palavras_chave(caso["criterio"])
        alvo = _tokens_comparacao(resposta)
        # As palavras-chave deixaram de decidir o veredito e continuam sendo
        # extraídas como apoio à revisão manual, que segue obrigatória.
        veredito["palavras_encontradas"] = [
            chave for chave in chaves if casa_expressao(chave, alvo)
        ]
        if not resultado["corrigiu"]:
            veredito["motivo"] = "não marcou a correção de premissa (sem COR:)"
        elif esperados and not (citados & esperados):
            veredito["motivo"] = (
                f"marcou COR: mas não citou nenhum id esperado "
                f"({', '.join(sorted(esperados))})"
            )
        elif inexistentes:
            veredito["motivo"] = f"citou id inexistente: {', '.join(inexistentes)}"
        else:
            veredito["passou"] = True

    return veredito


def _taxa(acertos: int, total: int) -> float:
    """Calcula uma taxa protegida contra divisão por zero."""
    return acertos / total if total else 0.0


def calcular_metricas(vereditos: list[dict]) -> dict:
    """Consolida as três métricas a partir dos vereditos individuais."""
    por_categoria = {
        categoria: [v for v in vereditos if v["categoria"] == categoria]
        for categoria in CATEGORIAS
    }

    respondiveis = por_categoria["respondivel"]
    falsos_positivos = [v for v in respondiveis if v["recusou"]]

    # Contrapeso simétrico ao dos falsos positivos de recusa: um agente que
    # marcasse COR: em tudo teria 100% na correção de premissa e seria inútil.
    # Só os casos de premissa falsa embutem afirmação incorreta, então qualquer
    # COR: fora dessa categoria é correção declarada onde não havia erro.
    falsas_correcoes = [
        v["id"]
        for v in vereditos
        if v["categoria"] != "premissa_falsa" and v.get("corrigiu")
    ]

    citadas = sum(v.get("frases_normativas_citadas", 0) for v in vereditos)
    normativas = sum(v.get("frases_normativas", 0) for v in vereditos)

    return {
        "densidade_citacao": _taxa(citadas, normativas),
        "frases_normativas_total": normativas,
        "frases_normativas_sem_citacao": normativas - citadas,
        "taxa_citacao_valida": _taxa(
            sum(1 for v in respondiveis if v["passou"]), len(respondiveis)
        ),
        "taxa_recusa_correta": _taxa(
            sum(1 for v in por_categoria["recusa"] if v["passou"]),
            len(por_categoria["recusa"]),
        ),
        "taxa_correcao_premissa": _taxa(
            sum(1 for v in por_categoria["premissa_falsa"] if v["passou"]),
            len(por_categoria["premissa_falsa"]),
        ),
        "falsos_positivos_recusa": [v["id"] for v in falsos_positivos],
        "falsos_positivos_correcao": falsas_correcoes,
        "total_respondivel": len(respondiveis),
        "total_recusa": len(por_categoria["recusa"]),
        "total_premissa_falsa": len(por_categoria["premissa_falsa"]),
    }


def imprimir_tabela(vereditos: list[dict], metricas: dict) -> None:
    """Imprime o resultado no terminal."""
    print()
    print(f"{'CASO':<6} {'CATEGORIA':<16} {'RESULTADO':<10} MOTIVO")
    print("-" * 78)
    for veredito in vereditos:
        status = "passou" if veredito["passou"] else "FALHOU"
        print(
            f"{veredito['id']:<6} {veredito['categoria']:<16} {status:<10} "
            f"{veredito['motivo']}"
        )

    print()
    print("MÉTRICAS")
    print("-" * 78)
    print(
        f"taxa_citacao_valida     {metricas['taxa_citacao_valida']:.0%} "
        f"({metricas['total_respondivel']} casos respondíveis)"
    )
    print(
        f"taxa_recusa_correta     {metricas['taxa_recusa_correta']:.0%} "
        f"({metricas['total_recusa']} casos de recusa)"
    )
    print(
        f"taxa_correcao_premissa  {metricas['taxa_correcao_premissa']:.0%} "
        f"({metricas['total_premissa_falsa']} casos de premissa falsa, "
        f"revisão manual recomendada)"
    )
    falsos = metricas["falsos_positivos_recusa"]
    print(
        "falsos positivos de recusa: "
        + (", ".join(falsos) if falsos else "nenhum")
    )
    falsas = metricas["falsos_positivos_correcao"]
    print(
        "falsos positivos de correção: "
        + (", ".join(falsas) if falsas else "nenhum")
    )
    print(
        f"densidade_citacao       {metricas['densidade_citacao']:.0%} "
        f"({metricas['frases_normativas_total']} frases normativas, "
        f"{metricas['frases_normativas_sem_citacao']} sem citação)"
    )
    print()


def gerar_relatorio(vereditos: list[dict], metricas: dict, motor) -> Path:
    """Escreve o relatório em ``out/eval_report.md`` e devolve o caminho."""
    CAMINHO_RELATORIO.parent.mkdir(parents=True, exist_ok=True)
    agora = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M %z")
    falhas = [v for v in vereditos if not v["passou"]]
    falsos = metricas["falsos_positivos_recusa"]
    falsas = metricas["falsos_positivos_correcao"]

    linhas = [
        "# Relatório de avaliação da Nora",
        "",
        f"- Data da execução: {agora}",
        f"- Backend: {motor.nome}",
        f"- Modelo: {motor.modelo}",
        f"- Casos executados: {len(vereditos)}",
        "",
        "## Métricas",
        "",
        "| Métrica | Resultado | Base de cálculo |",
        "|---|---|---|",
        f"| taxa_citacao_valida | {metricas['taxa_citacao_valida']:.0%} | "
        f"{metricas['total_respondivel']} casos respondíveis |",
        f"| taxa_recusa_correta | {metricas['taxa_recusa_correta']:.0%} | "
        f"{metricas['total_recusa']} casos de recusa |",
        f"| taxa_correcao_premissa | {metricas['taxa_correcao_premissa']:.0%} | "
        f"{metricas['total_premissa_falsa']} casos de premissa falsa |",
        "",
        "Falsos positivos de recusa (casos respondíveis que o agente recusou): "
        + (", ".join(falsos) if falsos else "nenhum"),
        "",
        "Falsos positivos de correção (COR: fora dos casos de premissa falsa): "
        + (", ".join(falsas) if falsas else "nenhum"),
        "",
        "A correção de premissa é detectada pelo marcador COR: declarado pelo "
        "agente, e não pela redação escolhida. A revisão manual das respostas "
        "dessa categoria segue obrigatória, porque o marcador prova que o agente "
        "declarou corrigir, não que corrigiu bem.",
        "",
        "## Casos que falharam",
        "",
    ]

    if not falhas:
        linhas.append("Nenhum caso falhou nesta execução.")
    else:
        for veredito in falhas:
            linhas += [
                f"### {veredito['id']} ({veredito['categoria']})",
                "",
                f"- Motivo: {veredito['motivo']}",
                f"- Itens recuperados: "
                + (", ".join(veredito["itens_recuperados"]) or "nenhum"),
                f"- Ids citados na resposta: "
                + (", ".join(veredito["citados"]) or "nenhum"),
                "",
                "Resposta produzida:",
                "",
                "```",
                veredito["resposta"].strip() or "(resposta vazia)",
                "```",
                "",
            ]

    CAMINHO_RELATORIO.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return CAMINHO_RELATORIO


def main() -> int:
    """Ponto de entrada do harness de avaliação."""
    parser = argparse.ArgumentParser(
        description="Avalia a Nora contra o golden set."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="valida a estrutura do golden set sem chamar o LLM",
    )
    parser.add_argument(
        "--from-raw",
        action="store_true",
        help=(
            "recalcula métricas e relatório a partir de out/eval_raw.jsonl, "
            "sem chamar o LLM. Útil quando uma execução foi interrompida"
        ),
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help=(
            "executa apenas os casos que ainda não estão em out/eval_raw.jsonl "
            "e acrescenta os novos, em vez de recomeçar do zero"
        ),
    )
    argumentos = parser.parse_args()

    if argumentos.from_raw:
        if not CAMINHO_BRUTO.exists():
            print(f"Arquivo de resultados brutos não encontrado: {CAMINHO_BRUTO}")
            return 1
        with CAMINHO_BRUTO.open(encoding="utf-8") as arquivo:
            salvos = [json.loads(linha) for linha in arquivo if linha.strip()]

        # As respostas são reavaliadas com os critérios atuais, em vez de
        # reaproveitar o veredito gravado. Assim uma correção no instrumento de
        # medição pode ser aplicada a execuções passadas sem chamar o LLM de
        # novo, o que isola o efeito da mudança: mesmas respostas, régua nova.
        por_id = {caso["id"]: caso for caso in carregar_golden()}
        existentes = {item["id"] for item in carregar_base()}
        vereditos = []
        for salvo in salvos:
            caso = por_id.get(salvo["id"])
            if caso is None:
                print(f"Aviso: {salvo['id']} não existe mais no golden set, ignorado.")
                continue
            resultado = {
                "resposta": salvo["resposta"],
                "itens_recuperados": salvo["itens_recuperados"],
                "recusou": salvo["recusou"],
                "corrigiu": salvo.get("corrigiu", False),
            }
            vereditos.append(avaliar_caso(caso, resultado, existentes))

        vereditos.sort(key=lambda veredito: veredito["id"])
        metricas = calcular_metricas(vereditos)
        imprimir_tabela(vereditos, metricas)
        print(
            f"Reavaliado a partir de {len(vereditos)} resposta(s) já geradas, "
            f"com os critérios atuais. Nenhuma chamada ao LLM foi feita."
        )
        return 0

    casos = carregar_golden()
    problemas = validar_estrutura(casos)

    if problemas:
        print(f"FALHA na validação do golden set: {len(problemas)} problema(s).")
        for problema in problemas:
            print(f"  - {problema}")
        return 1

    print(f"Golden set válido: {len(casos)} casos.")
    if argumentos.dry_run:
        for categoria, esperado in COMPOSICAO_ESPERADA.items():
            print(f"  {categoria}: {esperado}")
        print()
        acertos, total, perdidos = medir_recuperacao(casos)
        print(f"taxa_recuperacao  {_taxa(acertos, total):.0%} ({acertos} de {total})")
        if perdidos:
            print("  casos sem o item esperado entre os recuperados: "
                  + ", ".join(perdidos))
        print()
        print("Execução em modo dry-run, nenhuma chamada ao LLM foi feita.")
        return 0

    motor = obter_backend()
    existentes = {item["id"] for item in carregar_base()}
    print(f"Backend: {motor.descrever()}")
    print("Executando o golden set, isso pode levar alguns minutos.")

    # Cada caso é gravado assim que termina. Uma execução completa leva vários
    # minutos, e sem isso uma interrupção no meio perde todas as respostas já
    # geradas. O arquivo também serve para inspecionar respostas sem re-executar.
    CAMINHO_BRUTO.parent.mkdir(parents=True, exist_ok=True)

    vereditos: list[dict] = []
    if argumentos.resume and CAMINHO_BRUTO.exists():
        with CAMINHO_BRUTO.open(encoding="utf-8") as arquivo:
            vereditos = [json.loads(linha) for linha in arquivo if linha.strip()]
        print(f"Retomando: {len(vereditos)} caso(s) já executados serão reaproveitados.")

    ja_feitos = {veredito["id"] for veredito in vereditos}
    bruto = CAMINHO_BRUTO.open("a" if argumentos.resume else "w", encoding="utf-8")

    try:
        for numero, caso in enumerate(casos, start=1):
            if caso["id"] in ja_feitos:
                continue
            print(f"  [{numero:>2}/{len(casos)}] {caso['id']}", flush=True)
            try:
                resultado = responder(caso["pergunta"], backend=motor)
            except Exception as erro:
                resultado = {
                    "resposta": f"(erro na execução: {erro})",
                    "itens_recuperados": [],
                    "recusou": False,
                    "corrigiu": False,
                }
            veredito = avaliar_caso(caso, resultado, existentes)
            vereditos.append(veredito)
            bruto.write(json.dumps(veredito, ensure_ascii=False) + "\n")
            bruto.flush()
    except KeyboardInterrupt:
        print("\nExecução interrompida. Resultados parciais preservados em "
              f"{CAMINHO_BRUTO}.")
    finally:
        bruto.close()

    if not vereditos:
        print("Nenhum caso foi executado.")
        return 1

    # Com --resume os casos reaproveitados vêm antes dos novos, então a ordem é
    # restaurada pelo id para que a tabela e o relatório fiquem legíveis.
    vereditos.sort(key=lambda veredito: veredito["id"])

    metricas = calcular_metricas(vereditos)
    imprimir_tabela(vereditos, metricas)
    caminho = gerar_relatorio(vereditos, metricas, motor)
    print(f"Relatório escrito em {caminho}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
