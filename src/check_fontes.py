"""Validador de integridade da base normativa.

Este script deve passar antes de a base ser considerada publicável. Verifica:

- ids únicos e sequenciais, no formato KB-001, KB-002 e assim por diante;
- presença de ``fonte`` e ``data_referencia`` em todo item;
- ausência de item com conteúdo ``[PENDENTE`` referenciado em ``kb_esperado``
  do golden set, porque não se avalia o agente contra um item que ainda não
  tem conteúdo verificado.

Execute com ``python src/check_fontes.py``. Sai com código 1 se houver problema.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from base import carregar_base, item_pendente

CAMINHO_GOLDEN = Path(__file__).resolve().parent.parent / "data" / "golden_set.jsonl"
PADRAO_ID = re.compile(r"^KB-(\d{3})$")

CAMPOS_OBRIGATORIOS = (
    "id",
    "tema",
    "titulo",
    "termos_busca",
    "conteudo",
    "fonte",
    "referencia",
    "data_referencia",
    "verificado",
)
TEMAS_VALIDOS = {
    "vigencia",
    "pgr_gro",
    "identificacao_perigos",
    "fiscalizacao",
    "papeis_responsabilidades",
    "evidencia_documental",
    "limites_escopo",
}


def carregar_golden() -> list[dict]:
    """Carrega o golden set em formato JSONL."""
    if not CAMINHO_GOLDEN.exists():
        raise FileNotFoundError(f"Golden set não encontrado em {CAMINHO_GOLDEN}.")
    linhas = []
    with CAMINHO_GOLDEN.open(encoding="utf-8") as arquivo:
        for numero, linha in enumerate(arquivo, start=1):
            if not linha.strip():
                continue
            try:
                linhas.append(json.loads(linha))
            except json.JSONDecodeError as erro:
                raise ValueError(
                    f"Linha {numero} do golden set não é JSON válido: {erro}"
                ) from erro
    return linhas


def verificar_estrutura(itens: list[dict]) -> list[str]:
    """Confere campos obrigatórios e tema válido em cada item."""
    problemas: list[str] = []
    for posicao, item in enumerate(itens, start=1):
        identificador = item.get("id", f"item na posição {posicao}")
        for campo in CAMPOS_OBRIGATORIOS:
            if campo not in item:
                problemas.append(f"{identificador}: campo obrigatório ausente: {campo}")
        if not str(item.get("fonte", "")).strip():
            problemas.append(f"{identificador}: campo 'fonte' vazio")
        if not str(item.get("data_referencia", "")).strip():
            problemas.append(f"{identificador}: campo 'data_referencia' vazio")
        if not str(item.get("conteudo", "")).strip():
            problemas.append(f"{identificador}: campo 'conteudo' vazio")
        if item.get("tema") not in TEMAS_VALIDOS:
            problemas.append(
                f"{identificador}: tema inválido: {item.get('tema')!r}"
            )

        termos = item.get("termos_busca")
        if not isinstance(termos, list) or not termos:
            problemas.append(
                f"{identificador}: 'termos_busca' deve ser uma lista não vazia. "
                f"Sem ela o item só é alcançado por quem usa exatamente o "
                f"vocabulário do título"
            )
    return problemas


def verificar_ids(itens: list[dict]) -> list[str]:
    """Confere que os ids são únicos, bem formados e sequenciais a partir de 1."""
    problemas: list[str] = []
    vistos: set[str] = set()
    numeros: list[int] = []

    for item in itens:
        identificador = str(item.get("id", ""))
        casamento = PADRAO_ID.match(identificador)
        if not casamento:
            problemas.append(f"id fora do formato KB-XXX: {identificador!r}")
            continue
        if identificador in vistos:
            problemas.append(f"id duplicado: {identificador}")
        vistos.add(identificador)
        numeros.append(int(casamento.group(1)))

    esperado = list(range(1, len(numeros) + 1))
    if sorted(numeros) != esperado:
        faltando = sorted(set(esperado) - set(numeros))
        problemas.append(
            "ids não são sequenciais de KB-001 até "
            f"KB-{len(numeros):03d}. Faltando: "
            + (", ".join(f"KB-{n:03d}" for n in faltando) or "nenhum")
        )
    return problemas


def verificar_pendentes_no_golden(itens: list[dict], golden: list[dict]) -> list[str]:
    """Confere que nenhum item pendente é usado como resposta esperada."""
    pendentes = {item["id"] for item in itens if item_pendente(item)}
    existentes = {item["id"] for item in itens}
    problemas: list[str] = []

    for caso in golden:
        for identificador in caso.get("kb_esperado", []):
            if identificador not in existentes:
                problemas.append(
                    f"{caso.get('id')}: kb_esperado cita id inexistente na base: "
                    f"{identificador}"
                )
            elif identificador in pendentes:
                problemas.append(
                    f"{caso.get('id')}: kb_esperado cita item pendente de "
                    f"verificação: {identificador}"
                )
    return problemas


def main() -> int:
    """Roda todas as verificações e devolve o código de saída."""
    itens = carregar_base()
    golden = carregar_golden()

    problemas: list[str] = []
    problemas += verificar_estrutura(itens)
    problemas += verificar_ids(itens)
    problemas += verificar_pendentes_no_golden(itens, golden)

    total = len(itens)
    verificados = sum(1 for item in itens if item.get("verificado"))
    pendentes = sum(1 for item in itens if item_pendente(item))

    print(f"Base normativa: {total} itens")
    print(f"Verificados em fonte primária: {verificados} / {total}")
    print(f"Com conteúdo pendente de verificação: {pendentes}")
    print(f"Casos no golden set: {len(golden)}")
    print()

    if problemas:
        print(f"FALHA: {len(problemas)} problema(s) encontrado(s).")
        for problema in problemas:
            print(f"  - {problema}")
        return 1

    print("OK: a base passou em todas as verificações de integridade.")
    if verificados < total:
        print(
            "Aviso: a integridade estrutural está correta, mas o conteúdo ainda "
            "não foi validado em fonte primária. Ver docs/00-fontes.md."
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
