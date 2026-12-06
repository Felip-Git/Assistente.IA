
from assistente.services.ai_service import send_message

print("=" * 50)
print("TESTE DO ASSISTENTE DIGITAL")
print("=" * 50)

perguntas = [
    "Olá! Quem é você?",
    "Quero aumentar as letras do meu celular. Como faço?",
    "Um desconhecido pediu o código que recebi por SMS. O que devo fazer?",
    "Ele disse que é funcionário do banco e precisa do código para proteger minha conta."
]

for pergunta in perguntas:
    print(f"\nVocê: {pergunta}")

    resposta = send_message(pergunta)

    print(f"\nAssistente: {resposta}")
    print("-" * 50)
