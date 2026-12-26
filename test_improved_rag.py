
from backend.services.rag_services import (
    predict_intent,
    retrieve_context,
    generate_safe_rag_response
)

queries = [
    "Where is my order?",
    "How can I update my email address?"
]

for query in queries:

    print("\n" + "=" * 60)
    print("QUERY:", query)

    intent, score = predict_intent(query)

    print("PREDICTED INTENT:", intent)

    results = retrieve_context(query)

    print("\nRETRIEVED RESULTS:")

    for item in results:

        print(
            item["intent"],
            "| Similarity:",
            round(item["similarity_score"], 3),
            "| Hybrid:",
            round(item["hybrid_score"], 3)
        )

    print("\nRESOLVEAI ANSWER:")
    print(generate_safe_rag_response(query))
