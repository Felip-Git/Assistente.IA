
from assistente.automation.browser_service import buscar_no_govbr


def process_user_request(message):
    """
    Identifica solicitações explícitas de pesquisa no gov.br
    e encaminha para a automação.
    """

    message_normalized = message.lower().strip()

    comandos_pesquisa = [
        "pesquise no gov.br",
        "pesquisa no gov.br",
        "procure no gov.br",
        "busque no gov.br",
        "pesquise no governo federal",
        "procure no governo federal"
    ]

    comando_identificado = next(
        (
            comando
            for comando in comandos_pesquisa
            if comando in message_normalized
        ),
        None
    )

    if not comando_identificado:
        return None

    termo = message_normalized.split(
        comando_identificado,
        1
    )[1].strip()

    if not termo:
        return (
            "Claro! Qual assunto você gostaria que eu "
            "pesquisasse no portal gov.br?"
        )

    resultado = buscar_no_govbr(termo)

    if not resultado["sucesso"]:
        return (
            "Não consegui realizar a pesquisa no portal "
            f"gov.br. Motivo: {resultado['erro']}"
        )

    if not resultado["resultados"]:
        return (
            f"Não encontrei resultados para '{termo}' "
            "no portal gov.br."
        )

    resposta = [
        f"Encontrei informações sobre '{termo}' no portal gov.br:\n"
    ]

    for numero, item in enumerate(
        resultado["resultados"][:5],
        start=1
    ):
        resposta.append(
            f"{numero}. {item['titulo']}\n"
            f"   {item['url']}"
        )

    resposta.append(
        "\nEsses são os resultados encontrados. "
        "Você pode escolher um deles para consultar."
    )

    return "\n\n".join(resposta)
