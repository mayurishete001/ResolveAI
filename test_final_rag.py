
from backend.services.rag_services import (
    predict_intent,
    retrieve_context,
    generate_safe_rag_response
)

test_queries = [
    "I want to get a refund",
    "I forgot my account password",
    "Where is my order?",
    "I want to cancel my order",
    "How can I update my email address?",
    "How can I check my invoice?",
    "I want to subscribe to your newsletter",
    "What is the weather today?"
]

print("\n" + "=" * 65)
print("RESOLVEAI - FINAL RAG EVALUATION")
print("=" * 65)

for i, query in enumerate(test_queries, 1):

    print("\n" + "-" * 65)
    print(f"TEST CASE {i}")
    print("CUSTOMER QUERY:", query)

    try:

        intent, score = predict_intent(query)

        results = retrieve_context(query)

        print("PREDICTED INTENT:", intent)

        if results:
            print(
                "TOP RETRIEVED INTENT:",
                results[0]["intent"]
            )

            print(
                "SIMILARITY:",
                round(results[0]["similarity_score"], 3)
            )

        answer = generate_safe_rag_response(query)

        print("\nRESOLVEAI RESPONSE:")
        print(answer)

    except Exception as error:

        print("ERROR:", error)

print("\n" + "=" * 65)
print("FINAL TESTING COMPLETED")
print("=" * 65)
queries = [
    "I forgot my account password",
    "Where is my order?"
]

for query in queries:

    print("\nQUERY:", query)

    results = retrieve_context(query)

    for item in results:

        print("\nINTENT:", item["intent"])
        print("RESPONSE:", item["response"])