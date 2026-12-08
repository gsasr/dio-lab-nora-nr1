"""Abstração de backend de LLM para a Nora.

Define uma interface única (:class:`LLMBackend`) e duas implementações: uma para
Ollama local e outra para APIs compatíveis com o formato OpenAI. A escolha é feita
pela variável de ambiente ``NORA_BACKEND``.

Nenhuma chave de API é lida de arquivo de código. As credenciais vêm sempre de
variável de ambiente.
"""

from __future__ import annotations

import os
import re
from abc import ABC, abstractmethod

BACKEND_PADRAO = "ollama"
MODELO_OLLAMA_PADRAO = "gpt-oss"
MODELO_API_PADRAO = "gpt-4o-mini"
HOST_OLLAMA_PADRAO = "http://localhost:11434"

_BLOCO_RACIOCINIO = re.compile(
    r"<(think|thinking|reasoning)>.*?</\1>", re.DOTALL | re.IGNORECASE
)

# Modelos de linguagem emitem com frequência caracteres tipograficamente
# equivalentes ao hífen e ao espaço, mas com outro code point. Um id escrito com
# hífen Unicode é indistinguível de KB-001 na tela e invisível para uma expressão
# regular ASCII. Uniformizar na fronteira evita que cada consumidor (extração de
# citação, comparação por palavra-chave, exibição) trate o caso por conta própria.
# Os caracteres vão como escapes de propósito: em forma literal, vários deles são
# indistinguíveis do hífen e do espaço comuns aqui no código-fonte.
_HIFENES = "\u2010\u2011\u2012\u2013\u2014\u2212"
_ESPACOS = "\u00a0\u2007\u2009\u202f\u2060\ufeff"
_REMOVER = "\u00ad"

_EQUIVALENTES = str.maketrans(
    {
        **{caractere: "-" for caractere in _HIFENES},
        **{caractere: " " for caractere in _ESPACOS},
        **{caractere: "" for caractere in _REMOVER},
    }
)


def limpar_resposta(texto: str) -> str:
    """Remove blocos de raciocínio, uniformiza caracteres e apara as bordas.

    Duas correções acontecem aqui:

    1. Modelos de raciocínio (gpt-oss, deepseek-r1 e similares) podem emitir o
       pensamento intermediário junto do conteúdo. Se esse bloco sobreviver, ele
       aparece antes do marcador ``REC:`` e quebra a detecção de recusa, que olha
       o início da resposta.
    2. Hífens e espaços Unicode são convertidos para os equivalentes ASCII. Sem
       isso, um id citado como ``KB‑001`` não é reconhecido pela extração de
       citações, e a resposta é contabilizada como se não tivesse citado nada.
    """
    sem_raciocinio = _BLOCO_RACIOCINIO.sub("", texto or "")
    return sem_raciocinio.translate(_EQUIVALENTES).strip()


class LLMBackend(ABC):
    """Interface mínima de um backend de geração de texto."""

    nome: str = "base"
    modelo: str = ""

    @abstractmethod
    def generate(self, system: str, user: str) -> str:
        """Gera uma resposta a partir de um prompt de sistema e um de usuário."""
        raise NotImplementedError

    def descrever(self) -> str:
        """Retorna uma descrição curta do backend, para exibição na interface."""
        return f"{self.nome} ({self.modelo})"


class OllamaBackend(LLMBackend):
    """Backend que usa um servidor Ollama local."""

    nome = "ollama"

    def __init__(self, modelo: str | None = None, host: str | None = None) -> None:
        self.modelo = modelo or os.getenv("NORA_MODEL", MODELO_OLLAMA_PADRAO)
        self.host = host or os.getenv("NORA_OLLAMA_HOST", HOST_OLLAMA_PADRAO)

    def generate(self, system: str, user: str) -> str:
        """Chama o endpoint de chat do Ollama e devolve o texto da resposta."""
        try:
            import ollama
        except ImportError as erro:
            raise RuntimeError(
                "O pacote 'ollama' não está instalado. Instale com "
                "'pip install ollama' ou selecione outro backend com "
                "NORA_BACKEND=api."
            ) from erro

        cliente = ollama.Client(host=self.host)
        try:
            resposta = cliente.chat(
                model=self.modelo,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                options={"temperature": 0.2, "num_ctx": int(os.getenv("NORA_NUM_CTX", "4096"))},
            )
        except Exception as erro:
            raise RuntimeError(
                f"Falha ao chamar o Ollama em {self.host} com o modelo "
                f"'{self.modelo}'. Verifique se o serviço está no ar "
                f"('ollama serve') e se o modelo foi baixado "
                f"('ollama pull {self.modelo}'). Detalhe: {erro}"
            ) from erro

        if getattr(resposta, "done_reason", None) == "length":
            return "REC: A geração foi interrompida pelo limite de saída antes de concluir a resposta."
        return limpar_resposta(resposta["message"]["content"])


class APIBackend(LLMBackend):
    """Backend que usa uma API compatível com o formato OpenAI."""

    nome = "api"

    def __init__(self, modelo: str | None = None, base_url: str | None = None) -> None:
        self.modelo = modelo or os.getenv("NORA_MODEL", MODELO_API_PADRAO)
        self.base_url = base_url or os.getenv("NORA_API_BASE") or None

    def generate(self, system: str, user: str) -> str:
        """Chama o endpoint de chat completions e devolve o texto da resposta."""
        try:
            from openai import OpenAI
        except ImportError as erro:
            raise RuntimeError(
                "O pacote 'openai' não está instalado. Instale com "
                "'pip install openai' ou selecione outro backend com "
                "NORA_BACKEND=ollama."
            ) from erro

        chave = os.getenv("NORA_API_KEY")
        if not chave:
            raise RuntimeError(
                "A variável de ambiente NORA_API_KEY não está definida. "
                "Defina a chave no ambiente ou em um arquivo .env local. "
                "Nunca escreva a chave no código."
            )

        cliente = OpenAI(api_key=chave, base_url=self.base_url)
        try:
            resposta = cliente.chat.completions.create(
                model=self.modelo,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                temperature=0.2,
            )
        except Exception as erro:
            raise RuntimeError(
                f"Falha ao chamar a API com o modelo '{self.modelo}'. "
                f"Detalhe: {erro}"
            ) from erro

        return limpar_resposta(resposta.choices[0].message.content or "")


def obter_backend(nome: str | None = None) -> LLMBackend:
    """Instancia o backend indicado por ``NORA_BACKEND`` (ollama ou api)."""
    escolhido = (nome or os.getenv("NORA_BACKEND", BACKEND_PADRAO)).strip().lower()
    if escolhido == "ollama":
        return OllamaBackend()
    if escolhido == "api":
        return APIBackend()
    raise ValueError(
        f"Backend '{escolhido}' não reconhecido. Use NORA_BACKEND=ollama ou "
        f"NORA_BACKEND=api."
    )
