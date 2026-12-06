
from assistente.database.db_service import (
    initialize_db,
    save_interaction,
    get_interactions,
    get_interaction_count
)


print("=" * 50)
print("TESTE DO BANCO DE DADOS")
print("=" * 50)

# Inicializar banco
initialize_db()

print("\nBanco de dados inicializado!")

# Inserir interações de teste
save_interaction(
    "Como aumentar as letras do meu celular?",
    2.5
)

save_interaction(
    "Um desconhecido pediu minha senha do banco.",
    1.8
)

save_interaction(
    "Como utilizar o Gov.br?",
    3.2
)

print("\nInterações registradas!")

# Consultar registros
interactions = get_interactions()

print("\nREGISTROS:")

for interaction in interactions:
    print(interaction)

# Consultar quantidade
total = get_interaction_count()

print(f"\nTotal de interações: {total}")

print("\nTeste finalizado!")
