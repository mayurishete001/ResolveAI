
from backend.services.rag_services import generate_safe_rag_response

query = "I need help getting a refund"

print("Customer Query:", query)

answer = generate_safe_rag_response(query)

print("\nResolveAI Response:")
print(answer)
