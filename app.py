
import time
import streamlit as st

from assistente.services.ai_service import (
    send_message,
    check_security
)

from assistente.services.task_service import (
    process_user_request
)

from assistente.database.db_service import (
    initialize_db,
    save_interaction
)


# --------------------------------------------------
# CONFIGURAÇÃO DA PÁGINA
# --------------------------------------------------

st.set_page_config(
    page_title="Assistente Digital",
    page_icon="💙",
    layout="wide",
    initial_sidebar_state="expanded"
)

initialize_db()


# --------------------------------------------------
# ESTILIZAÇÃO
# --------------------------------------------------

st.markdown("""
<style>

    .stApp {
        background-color: #F5F8FC;
    }

    .block-container {
        max-width: 1050px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3 {
        color: #173B65;
    }

    .main-description {
        color: #64748B;
        font-size: 17px;
    }

    .welcome-card {
        background-color: white;
        border: 1px solid #E1EAF4;
        border-radius: 16px;
        padding: 25px;
        margin-top: 15px;
        margin-bottom: 25px;
    }

    .welcome-title {
        color: #173B65;
        font-size: 23px;
        font-weight: 700;
    }

    .welcome-text {
        color: #52657A;
        font-size: 16px;
        line-height: 1.6;
    }

    div[data-testid="stChatMessage"] {
        background-color: white;
        border: 1px solid #E5EDF5;
        border-radius: 14px;
        padding: 12px;
        margin-bottom: 12px;
    }

    div.stButton > button {
        border-radius: 10px;
        min-height: 65px;
        text-align: left;
        border: 1px solid #DCE6F1;
        background-color: white;
        color: #173B65;
        font-size: 15px;
        white-space: normal;
    }

    div.stButton > button:hover {
        border-color: #3985C8;
        color: #1765B3;
    }

    div[data-testid="stChatInput"] textarea {
        font-size: 17px;
    }

    section[data-testid="stSidebar"] {
        background-color: #EDF3FA;
    }

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# ESTADO DA CONVERSA
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "welcome" not in st.session_state:
    st.session_state.welcome = True


def new_conversation():
    st.session_state.messages = []
    st.session_state.welcome = True


# --------------------------------------------------
# PROCESSAMENTO DAS MENSAGENS
# --------------------------------------------------

def process_message(message):

    if not message or not message.strip():
        return

    st.session_state.welcome = False

    st.session_state.messages.append({
        "role": "user",
        "content": message
    })

    history = [
        {
            "role": item["role"],
            "content": item["content"]
        }
        for item in st.session_state.messages[:-1]
    ]

    start_time = time.perf_counter()

    try:

        with st.spinner("Estou preparando sua resposta..."):

            # 1. Verificação de segurança
            security_response = check_security(message)

            if security_response:

                answer = security_response

            else:

                # 2. Verificação de solicitação de automação
                task_response = process_user_request(message)

                if task_response is not None:

                    answer = task_response

                else:
                    print("\n===== HISTÓRICO DA CONVERSA =====")

                    for item in history:
                         print(item["role"], ":", item["content"])

                    print("===== FIM DO HISTÓRICO =====\n")
                    # 3. Pergunta comum: encaminha para a IA
                    answer = send_message(message, history)

        response_time = time.perf_counter() - start_time

        status = "respondido"

    except Exception as error:

        print(f"Erro ao processar mensagem: {error}")

        response_time = time.perf_counter() - start_time

        answer = (
            "Desculpe, ocorreu um problema ao processar "
            "sua solicitação. Tente novamente."
        )

        status = "erro"

    # --------------------------------------------------
    # HISTÓRICO
    # --------------------------------------------------

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    # --------------------------------------------------
    # REGISTRO NO BANCO
    # --------------------------------------------------

    try:

        save_interaction(
            message=message,
            response_time=response_time,
            status=status
        )

    except Exception as error:

        print(f"Erro ao registrar interação: {error}")


# --------------------------------------------------
# MENU LATERAL
# --------------------------------------------------

with st.sidebar:

    st.markdown("# 💙 Assistente")

    st.caption("Seu apoio no mundo digital")

    st.divider()

    if st.button(
        "＋ Nova conversa",
        use_container_width=True
    ):

        new_conversation()
        st.rerun()

    st.divider()

    st.markdown("### Áreas de ajuda")

    st.markdown("""
    📱 **Celular**

    Aplicativos, configurações e acessibilidade.

    🏛️ **Serviços digitais**

    Gov.br e serviços públicos.

    🛡️ **Segurança**

    Proteção contra golpes digitais.

    💻 **Computador**

    Internet e ferramentas digitais.
    """)

    st.divider()

    st.caption(
        "Assistente desenvolvido com Inteligência Artificial local."
    )


# --------------------------------------------------
# CABEÇALHO
# --------------------------------------------------

st.markdown("# 💙 Olá! Que bom ter você aqui.")

st.markdown(
    '<p class="main-description">'
    'Seu assistente para uma vida digital mais simples, '
    'segura e independente.'
    '</p>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# MENSAGEM DE BOAS-VINDAS
# --------------------------------------------------

if st.session_state.welcome:

    st.markdown("""
    <div class="welcome-card">

        <div class="welcome-title">
            Como posso ajudar você hoje?
        </div>

        <p class="welcome-text">
            Você pode escrever ou perguntar sobre qualquer
            dificuldade que esteja encontrando ao utilizar
            a tecnologia. Vou orientar você com calma,
            passo a passo.
        </p>

    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Escolha um assunto para começar")

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "📱  Como utilizar meu celular?",
            use_container_width=True
        ):

            process_message(
                "Quero aprender a utilizar melhor meu celular. "
                "Pode me ajudar?"
            )

            st.rerun()

        if st.button(
            "🏛️  Como acessar o Gov.br?",
            use_container_width=True
        ):

            process_message(
                "Quero aprender a utilizar o Gov.br. "
                "Pode me orientar?"
            )

            st.rerun()

    with col2:

        if st.button(
            "🛡️  Como identificar um golpe?",
            use_container_width=True
        ):

            process_message(
                "Quero aprender a identificar golpes digitais."
            )

            st.rerun()

        if st.button(
            "💻  Preciso de ajuda com tecnologia",
            use_container_width=True
        ):

            process_message(
                "Estou com uma dificuldade relacionada "
                "à tecnologia e preciso de ajuda."
            )

            st.rerun()


# --------------------------------------------------
# HISTÓRICO DO CHAT
# --------------------------------------------------

for message in st.session_state.messages:

    avatar = (
        "👤"
        if message["role"] == "user"
        else "💙"
    )

    with st.chat_message(
        message["role"],
        avatar=avatar
    ):

        st.markdown(message["content"])


# --------------------------------------------------
# CAMPO DE MENSAGEM
# --------------------------------------------------

user_input = st.chat_input(
    "Digite sua dúvida aqui..."
)

if user_input:

    process_message(user_input)
    st.rerun()


# --------------------------------------------------
# RODAPÉ
# --------------------------------------------------

st.divider()

st.caption(
    "Este assistente utiliza Inteligência Artificial. "
    "Em situações sensíveis, confirme as informações "
    "nos canais oficiais."
)
