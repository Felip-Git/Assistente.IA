
from urllib.parse import urlparse, urlencode

from playwright.sync_api import (
    sync_playwright,
    TimeoutError as PlaywrightTimeoutError
)


GOVBR_URL = "https://www.gov.br/pt-br"


def validar_url_publica(url):
    """
    Permite somente endereços HTTPS do domínio gov.br.
    """

    parsed_url = urlparse(url)

    if parsed_url.scheme != "https":
        raise ValueError("Apenas endereços HTTPS são permitidos.")

    hostname = parsed_url.hostname or ""

    if hostname != "gov.br" and not hostname.endswith(".gov.br"):
        raise ValueError("Este domínio não está autorizado para automação.")

    return True


def consultar_pagina_publica(url):
    """
    Abre uma página pública autorizada e coleta seu conteúdo textual.
    """

    validar_url_publica(url)

    resultado = {
        "sucesso": False,
        "url": url,
        "titulo": "",
        "conteudo": "",
        "erro": None
    }

    navegador = None

    try:
        with sync_playwright() as playwright:

            navegador = playwright.chromium.launch(
                headless=False
            )

            pagina = navegador.new_page(
                locale="pt-BR"
            )

            pagina.goto(
                url,
                wait_until="domcontentloaded",
                timeout=30000
            )

            pagina.wait_for_timeout(2000)

            resultado["url"] = pagina.url
            resultado["titulo"] = pagina.title()

            resultado["conteudo"] = pagina.locator(
                "body"
            ).inner_text(timeout=10000)[:4000]

            resultado["sucesso"] = True

    except PlaywrightTimeoutError:
        resultado["erro"] = (
            "A página demorou demais para responder."
        )

    except Exception as erro:
        resultado["erro"] = str(erro)

    finally:
        if navegador:
            navegador.close()

    return resultado


def buscar_no_govbr(termo):
    """
    Pesquisa um assunto no portal gov.br e retorna
    os principais links encontrados.
    """

    termo = termo.strip()

    if not termo:
        return {
            "sucesso": False,
            "termo": termo,
            "resultados": [],
            "erro": "Informe um assunto para pesquisar."
        }

    parametros = urlencode({
        "SearchableText": termo
    })

    url_busca = f"{GOVBR_URL}/@@search?{parametros}"

    resultado = {
        "sucesso": False,
        "termo": termo,
        "titulo": "",
        "resultados": [],
        "erro": None
    }

    navegador = None

    try:
        validar_url_publica(url_busca)

        with sync_playwright() as playwright:

            navegador = playwright.chromium.launch(
                headless=False
            )

            pagina = navegador.new_page(
                locale="pt-BR"
            )

            pagina.goto(
                url_busca,
                wait_until="domcontentloaded",
                timeout=30000
            )

            pagina.wait_for_timeout(2000)

            resultado["titulo"] = pagina.title()

            links = pagina.locator("main a").all()

            encontrados = set()

            for link in links:

                texto = link.inner_text().strip()
                endereco = link.get_attribute("href")

                if not texto or not endereco:
                    continue

                if endereco.startswith("/"):
                    endereco = (
                        "https://www.gov.br" + endereco
                    )

                try:
                    validar_url_publica(endereco)
                except ValueError:
                    continue

                if endereco in encontrados:
                    continue

                encontrados.add(endereco)

                resultado["resultados"].append({
                    "titulo": texto,
                    "url": endereco
                })

                if len(resultado["resultados"]) >= 8:
                    break

            resultado["sucesso"] = True

            navegador.close()
            navegador = None

    except PlaywrightTimeoutError:
        resultado["erro"] = (
            "A pesquisa demorou demais para responder."
        )

    except Exception as erro:
        resultado["erro"] = str(erro)

    finally:
        if navegador:
            navegador.close()

    return resultado
