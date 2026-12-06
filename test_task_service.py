
from assistente.services.task_service import process_user_request


mensagem = "Pesquise no gov.br aposentadoria"

print("=" * 55)
print("TESTE DE INTEGRAÇÃO: IA E AUTOMAÇÃO")
print("=" * 55)

print("\nSolicitação do usuário:")
print(mensagem)

print("\nResposta do sistema:")

resposta = process_user_request(mensagem)

if resposta:
    print(resposta)
else:
    print("Nenhuma automação foi identificada.")
