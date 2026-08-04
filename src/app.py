"""Interface de chat da Nora, em Streamlit.

Execute com ``streamlit run src/app.py``.
"""

from __future__ import annotations

import streamlit as st

from agente import responder
from base import estatisticas
from backends import obter_backend

AVISO_FIXO = (
    "Nora orienta sobre a NR-1 e não emite parecer jurídico. "
    "Ela não afirma se a sua empresa está em conformidade e não substitui "
    "SESMT, medicina do trabalho, engenharia de segurança ou assessoria jurídica."
)


def montar_sidebar() -> None:
    """Desenha a barra lateral com o estado do backend e da base."""
    with st.sidebar:
        st.header("Estado do sistema")

        try:
            motor = obter_backend()
            st.metric("Backend", motor.nome)
            st.caption(f"Modelo: {motor.modelo}")
        except Exception as erro:
            st.error(f"Backend indisponível: {erro}")

        dados = estatisticas()
        st.divider()
        st.subheader("Base normativa")
        st.metric("Itens verificados", f"{dados['verificados']} / {dados['total']}")
        st.caption(f"Data de referência: {dados['data_referencia']}")
        st.caption(f"Itens com conteúdo pendente: {dados['pendentes']}")

        if dados["verificados"] == 0:
            st.warning(
                "Nenhum item da base foi validado em fonte primária ainda. "
                "Trate toda resposta como ponto de partida para consulta oficial."
            )

        st.divider()
        st.info(AVISO_FIXO)


def main() -> None:
    """Ponto de entrada da aplicação."""
    st.set_page_config(page_title="Nora, orientação sobre NR-1", page_icon="📋")
    st.title("Nora")
    st.caption(
        "Orientação sobre a NR-1 e o gerenciamento de fatores de risco "
        "psicossociais no trabalho."
    )

    montar_sidebar()

    if "historico" not in st.session_state:
        st.session_state.historico = []

    for turno in st.session_state.historico:
        with st.chat_message(turno["papel"]):
            st.markdown(turno["texto"])
            if turno.get("itens"):
                st.caption("Itens recuperados: " + ", ".join(turno["itens"]))

    pergunta = st.chat_input("Pergunte sobre a NR-1 e riscos psicossociais")
    if not pergunta:
        return

    st.session_state.historico.append({"papel": "user", "texto": pergunta})
    with st.chat_message("user"):
        st.markdown(pergunta)

    with st.chat_message("assistant"):
        with st.spinner("Consultando a base normativa"):
            try:
                resultado = responder(pergunta)
            except Exception as erro:
                st.error(f"Não foi possível gerar a resposta: {erro}")
                return

        st.markdown(resultado["resposta"])
        if resultado["itens_recuperados"]:
            st.caption(
                "Itens recuperados: " + ", ".join(resultado["itens_recuperados"])
            )
        else:
            st.caption("Nenhum item da base foi recuperado para esta pergunta.")

        if resultado["recusou"]:
            st.caption("Resposta classificada como recusa.")

    st.session_state.historico.append(
        {
            "papel": "assistant",
            "texto": resultado["resposta"],
            "itens": resultado["itens_recuperados"],
        }
    )


if __name__ == "__main__":
    main()
