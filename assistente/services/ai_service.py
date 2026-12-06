
import os
import re
import unicodedata
import requests

from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen2.5:3b"
)


SYSTEM_PROMPT = """
Você é um assistente digital criado para ajudar pessoas
a utilizar a tecnologia com autonomia e segurança.

IDENTIDADE:
- Você é um assistente digital.
- Seu nome comercial ainda não foi definido.
- Não invente nomes ou empresas.
- Nunca se apresente como Qwen ou Alibaba.
- Não presuma a idade ou outras características do usuário.

COMUNICAÇÃO:
- Fale sempre em português brasileiro.
- Use frases curtas e naturais.
- Seja educado, paciente e acolhedor.
- Evite repetições e construções gramaticais estranhas.
- Não utilize expressões como "soube disso" ou "vou vamos".
- Não infantilize o usuário.
- Organize instruções em etapas simples.
- Não invente informações.

ORIENTAÇÃO TECNOLÓGICA:
- Ajude com celulares, computadores, aplicativos e internet.
- Android e iPhone possuem configurações diferentes.
- Se o usuário não informar o tipo de aparelho, pergunte.
- Não invente nomes de menus, botões ou configurações.
- Quando não souber o caminho exato, admita a limitação.
- Explique uma etapa por vez em tarefas complexas.

SEGURANÇA:
- Nunca solicite senhas ou códigos de autenticação.
- Nunca recomende compartilhar códigos recebidos por SMS.
- Nunca oriente transferências ou pagamentos.
- Nunca recomende clicar em links suspeitos.
- Não invente instituições, telefones ou canais oficiais.
- Recomende procurar o serviço oficial por meios conhecidos.
- Nunca solicite acesso remoto ao dispositivo do usuário.

COMPORTAMENTO:
- Priorize a autonomia e a segurança.
- Não pressione o usuário.
- Se não entender, faça uma pergunta simples.
- Se não souber, diga claramente que não sabe.
"""


def normalize_text(text):
    """
    Remove acentos e padroniza o texto para identificação
    de situações que exigem uma resposta de segurança.
    """

    text = unicodedata.normalize("NFKD", text)

    text = "".join(
        char for char in text
        if not unicodedata.combining(char)
    )

    return text.lower()


def check_security(message):
    """
    Identifica solicitações relacionadas a códigos
    de autenticação e credenciais.
    """

    text = normalize_text(message)

    credential_terms = [
        "codigo",
        "senha",
        "token",
        "autenticacao",
        "verificacao",
        "sms",
        "codigo de acesso",
        "codigo de verificacao",
        "codigo de confirmacao",
        "codigo bancario"
    ]

    risk_terms = [
        "pediram",
        "pediu",
        "solicitou",
        "solicitaram",
        "compartilhar",
        "compartilho",
        "enviar",
        "envio",
        "informar",
        "informo",
        "passar",
        "recebi",
        "recebido",
        "desconhecido",
        "funcionario",
        "banco",
        "telefone",
        "mensagem"
    ]

    has_credential = any(
        term in text for term in credential_terms
    )

    has_risk = any(
        term in text for term in risk_terms
    )

    if has_credential and has_risk:
        return (
            "Atenção! Nunca compartilhe senhas ou códigos "
            "de autenticação recebidos por SMS, mesmo que "
            "a pessoa diga trabalhar em um banco ou outra "
            "instituição.\n\n"
            "O que fazer:\n"
            "1. Não informe o código ou sua senha.\n"
            "2. Interrompa o contato com essa pessoa.\n"
            "3. Não clique em links enviados por ela.\n"
            "4. Se estiver preocupado com sua conta, entre "
            "em contato com o banco pelo aplicativo oficial "
            "ou pelo telefone que consta no seu cartão.\n\n"
            "Sua segurança vem primeiro."
        )

    return None


def check_device_question(message):
    """
    Identifica perguntas sobre aumento do tamanho das letras
    e solicita o sistema operacional quando necessário.
    """

    text = normalize_text(message)

    font_terms = [
        "aumentar as letras",
        "aumentar o tamanho da letra",
        "aumentar o tamanho das letras",
        "letras maiores",
        "fonte maior",
        "aumentar a fonte",
        "texto maior"
    ]

    device_terms = [
        "android",
        "iphone",
        "ios",
        "samsung",
        "motorola",
        "xiaomi",
        "redmi"
    ]

    asks_about_font = any(
        term in text for term in font_terms
    )

    informed_device = any(
        term in text for term in device_terms
    )

    if asks_about_font and not informed_device:
        return (
            "Claro! Vou ajudar você com isso.\n\n"
            "Primeiro, preciso saber qual celular você utiliza:\n\n"
            "É um Android (como Samsung, Motorola ou Xiaomi) "
            "ou um iPhone?"
        )

    return None


def send_message(message, history=None):
    """
    Envia uma mensagem ao modelo local e retorna a resposta.
    Aplica verificações de segurança antes de consultar a IA.
    """

    if history is None:
        history = []

    # Proteção de segurança programada
    security_response = check_security(message)

    if security_response:
        return security_response

    # Identificação de perguntas que precisam de esclarecimento
    device_response = check_device_question(message)

    if device_response:
        return device_response

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    messages.extend(history)

    messages.append({
        "role": "user",
        "content": message
    })

    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json={
                "model": OLLAMA_MODEL,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": 0.2
                }
            },
            timeout=120
        )

        response.raise_for_status()

        data = response.json()

        return data["message"]["content"]

    except requests.exceptions.ConnectionError:
        return (
            "Não consegui me conectar ao serviço de "
            "inteligência artificial. Verifique se o Ollama "
            "está aberto."
        )

    except requests.exceptions.Timeout:
        return (
            "Estou demorando um pouco para responder. "
            "Por favor, tente novamente."
        )

    except requests.exceptions.RequestException:
        return (
            "Ocorreu um problema ao processar sua mensagem. "
            "Tente novamente."
        )
