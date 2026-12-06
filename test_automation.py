
from assistente.automation.browser_service import buscar_no_govbr


print("=" * 55)
print("PESQUISA AUTOMATIZADA NO PORTAL GOV.BR")
print("=" * 55)

termo = "aposentadoria"

print(f"\nPesquisando: {termo}")

resultado = buscar_no_govbr(termo)

if resultado["sucesso"]:

    print("\nPesquisa executada com sucesso!")

    print("\nResultados encontrados:")

    for numero, item in enumerate(
        resultado["resultados"],
        start=1
    ):

        print(f"\n{numero}. {item['titulo']}")
        print(f"   Link: {item['url']}")

    if not resultado["resultados"]:
        print("Nenhum link foi identificado.")

else:

    print("\nFalha na pesquisa.")
    print("Erro:", resultado["erro"])
