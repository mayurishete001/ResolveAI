
from backend.services.rag_services import (
    predict_intent,
    retrieve_context
)

queries = [
    "Where is my order?",
    "I want to cancel my subscription",
    "How can I update my email address?",
    "I need help getting a refund",
    "I forgot my account password"
]

for query in queries:

    print("\n" + "=" * 60)

    print("QUERY:", query)

    intent, confidence = predict_intent(query)

    print("ML PREDICTED INTENT:", intent)

    print("DECISION SCORE:", confidence)

    results = retrieve_context(query)

    print("\nHYBRID RETRIEVAL:")

    for item in results:

        print(
            item["intent"],
            "| Similarity:",
            round(item["similarity_score"], 3),
            "| Hybrid:",
            round(item["hybrid_score"], 3)
        )
