"""Carga e busca na base normativa da Nora.

A busca é lexical, implementada só com a biblioteca padrão. Não há embeddings nem
banco vetorial. A limitação está documentada no README e em
``docs/02-base-conhecimento.md``: a busca não capta sinônimo nem paráfrase, então
uma pergunta que não repete nenhum termo da base tende a recuperar itens fracos.
Isso é aceitável aqui porque a base é pequena e o vocabulário do domínio é estável.
"""

from __future__ import annotations

import functools
import json
import re
import unicodedata
from pathlib import Path

CAMINHO_BASE = Path(__file__).resolve().parent.parent / "data" / "base_normativa.json"

PESO_TITULO = 3
PESO_TERMOS = 3
PESO_TEMA = 2
PESO_CORPO = 1

# Dois termos casam quando compartilham um prefixo desse tamanho. É um
# substituto barato para stemming: resolve "registrar" contra "registro" e
# "psicossociais" contra "psicossocial" sem tabela de sufixos nem dependência
# externa. Cinco caracteres é curto o bastante para pegar flexão e longo o
# bastante para não aproximar palavras de raízes diferentes.
TAMANHO_PREFIXO = 5

MARCADOR_PENDENTE = "[PENDENTE"

STOPWORDS = frozenset(
    """
    a as o os um uma uns umas de do da dos das em no na nos nas por para pelo pela
    com sem sob sobre entre ate apos e ou mas que qual quais quando onde como porque
    se ja nao sim eu tu ele ela nos vos eles elas meu minha seu sua isso isto esse
    essa este esta aquele aquela ao aos e ser estar ter haver foi era sao e mais
    menos muito pouco todo toda todos todas outro outra qualquer cada tambem so
    posso pode podem preciso devo deve tem fazer faz ha
    """.split()
)


def normalizar(texto: str) -> str:
    """Coloca em minúsculas, remove acentos e troca pontuação por espaço.

    Todo espaço em branco vira espaço simples, inclusive os espaços Unicode que
    modelos de linguagem costumam emitir (U+00A0, U+202F e semelhantes). Sem essa
    uniformização, uma comparação por substring falha contra um texto visualmente
    idêntico, o que já produziu falso negativo na métrica de correção de premissa.
    """
    sem_acento = "".join(
        caractere
        for caractere in unicodedata.normalize("NFD", texto or "")
        if unicodedata.category(caractere) != "Mn"
    )
    sem_pontuacao = re.sub(r"[^a-z0-9\s]+", " ", sem_acento.lower())
    return re.sub(r"\s+", " ", sem_pontuacao).strip()


def tokenizar(texto: str) -> list[str]:
    """Normaliza e devolve os termos úteis, sem stopwords e sem termos de 1 letra."""
    return [
        termo
        for termo in normalizar(texto).split()
        if len(termo) > 1 and termo not in STOPWORDS
    ]


@functools.lru_cache(maxsize=1)
def carregar_base() -> list[dict]:
    """Carrega a base normativa do disco, com cache em memória."""
    if not CAMINHO_BASE.exists():
        raise FileNotFoundError(
            f"Base normativa não encontrada em {CAMINHO_BASE}. "
            f"Verifique se o arquivo data/base_normativa.json existe."
        )
    with CAMINHO_BASE.open(encoding="utf-8") as arquivo:
        itens = json.load(arquivo)
    if not isinstance(itens, list):
        raise ValueError("A base normativa deve ser uma lista de itens.")
    return itens


def ids_validos() -> set[str]:
    """Devolve o conjunto de ids existentes na base."""
    return {item["id"] for item in carregar_base()}


def item_pendente(item: dict) -> bool:
    """Indica se o conteúdo do item ainda aguarda verificação em fonte primária."""
    return item.get("conteudo", "").lstrip().startswith(MARCADOR_PENDENTE)


def _prefixo_comum(primeiro: str, segundo: str) -> int:
    """Conta quantos caracteres iniciais duas palavras têm em comum."""
    tamanho = 0
    for caractere_a, caractere_b in zip(primeiro, segundo):
        if caractere_a != caractere_b:
            break
        tamanho += 1
    return tamanho


def _casa(termo: str, tokens: set[str]) -> bool:
    """Indica se o termo aparece no conjunto, aceitando variação de flexão."""
    if termo in tokens:
        return True
    if len(termo) < TAMANHO_PREFIXO:
        return False
    return any(
        len(outro) >= TAMANHO_PREFIXO
        and _prefixo_comum(termo, outro) >= TAMANHO_PREFIXO
        for outro in tokens
    )


def _pontuar(item: dict, termos: list[str]) -> int:
    """Calcula o score de um item para os termos da pergunta."""
    titulo = set(tokenizar(item.get("titulo", "")))
    tema = set(tokenizar(item.get("tema", "")))
    busca = set(tokenizar(" ".join(item.get("termos_busca", []))))
    corpo = set(
        tokenizar(
            " ".join(
                [
                    item.get("conteudo", ""),
                    item.get("fonte", ""),
                    item.get("referencia", ""),
                ]
            )
        )
    )

    score = 0
    for termo in set(termos):
        if _casa(termo, titulo):
            score += PESO_TITULO
        if _casa(termo, busca):
            score += PESO_TERMOS
        if _casa(termo, tema):
            score += PESO_TEMA
        if _casa(termo, corpo):
            score += PESO_CORPO
    return score


def buscar(pergunta: str, k: int = 5) -> list[dict]:
    """Devolve os ``k`` itens da base mais próximos da pergunta, por busca lexical.

    Itens com score zero são descartados. Se nenhum item pontuar, a lista volta
    vazia, e cabe ao agente recusar por ausência de sustentação na base.
    """
    termos = tokenizar(pergunta)
    if not termos:
        return []

    pontuados = [(_pontuar(item, termos), item) for item in carregar_base()]
    relevantes = [(score, item) for score, item in pontuados if score > 0]
    relevantes.sort(key=lambda par: (-par[0], par[1]["id"]))
    return [item for _, item in relevantes[:k]]


def estatisticas() -> dict:
    """Resume o estado da base para exibição na interface."""
    itens = carregar_base()
    datas = sorted({item.get("data_referencia", "") for item in itens if item.get("data_referencia")})
    return {
        "total": len(itens),
        "verificados": sum(1 for item in itens if item.get("verificado")),
        "pendentes": sum(1 for item in itens if item_pendente(item)),
        "data_referencia": datas[-1] if datas else "não informada",
    }
