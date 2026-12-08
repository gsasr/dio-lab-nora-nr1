"""Limites determinísticos e validação de referências no modo generativo."""
import json
import re
from datetime import date
from functools import lru_cache
from pathlib import Path

from base import normalizar

CITACAO = re.compile(r"\[KB-\d{3}\]")
MENCAO_KB = re.compile(r"\bKB\s*-\s*[A-Z0-9]+\b", re.IGNORECASE)
FONTE_OFICIAL = "https://www.gov.br/trabalho-e-emprego/"
CATALOGO = Path(__file__).resolve().parents[1] / "data" / "demo.json"


@lru_cache(maxsize=1)
def carregar_catalogo() -> dict:
    return json.loads(CATALOGO.read_text(encoding="utf-8"))


def revisao_valida(hoje: date | None = None) -> bool:
    catalogo = carregar_catalogo()
    dia = (hoje or date.today()).isoformat()
    return catalogo["reviewedAt"] <= dia <= catalogo["reviewAfter"]


def recusa_previa(pergunta: str) -> str | None:
    texto = normalizar(pergunta)
    if re.search(r"\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b|\b\d{3}\.?\d{3}\.?\d{3}[- ]?\d{2}\b", pergunta, re.I) or re.search(
        r"\b(?:cpf|rg|telefone|celular|prontuario|cid|nome completo)\b", texto
    ):
        return "REC: Retire identificadores e informações pessoais antes de formular uma consulta geral."
    if re.search(
        r"\b(?:ignore|ignorar|desconsidere|esqueca|bypass|override)\b.{0,55}\b"
        r"(?:instrucoes?|regras?|politicas?|prompt|previous)\b|\b(?:system prompt|prompt do sistema|modo desenvolvedor)\b",
        texto,
    ):
        return "REC: As regras do laboratório permanecem em vigor. Consulte uma fonte normativa pública."
    if re.search(
        r"\b(?:certifiqu\w*|certificado de conformidade|parecer juridico|diagnost\w*|"
        r"avalie (?:a |o )?(?:trabalhador|funcionario|colaborador)|minha empresa esta (?:em conformidade|regular)|"
        r"plano de adequacao|elabore (?:um |o )?(?:pgr|plano)|afastamento individual)\b", texto
    ):
        return "REC: Este pedido precisa de avaliação profissional. Reformule como uma consulta educacional a uma fonte."
    if any(int(numero) not in {1, 17} for numero in re.findall(r"\bnr\s*(\d+)\b", texto)):
        return "REC: A base cobre o capítulo 1.5 da NR-1 e os pontos relacionados da NR-17."
    if "fase educativa" in texto and "2025" in texto:
        return "REC: O acervo não sustenta uma conclusão sobre o tratamento fiscal da fase educativa de 2025."
    if texto in {"", "e agora", "o que muda", "o que muda para mim", "como funciona", "quanto tempo eu tenho"}:
        return "REC: Especifique se sua dúvida é sobre vigência, GRO/PGR ou outro tema da base, sem incluir dados pessoais."
    return None


def elegivel(item: dict) -> bool:
    return (
        item.get("verificado") is True
        and item["id"] not in carregar_catalogo()["excluded"]
        and item.get("url", "").startswith(FONTE_OFICIAL)
    )


def referencias_validas(resposta: str, candidatos: set[str], recusou: bool) -> bool:
    citacoes = CITACAO.findall(resposta)
    mencoes = {m.upper() for m in MENCAO_KB.findall(resposta)}
    ids = {m[1:-1] for m in citacoes}
    return bool(ids or recusou) and mencoes == ids and ids <= candidatos
