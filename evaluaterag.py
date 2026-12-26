
import time
import pandas as pd

from backend.services.rag_services import (
    retrieve_context,
    generate_safe_rag_response
)

test_cases = [
    {
        "query": "I need help getting a refund",
        "expected_intent": "get_refund"
    },
    {
        "query": "I forgot my account password",
        "expected_intent": "recover_password"
    },
    {
        "query": "Where is my order?",
        "expected_intent": "track_order"
    },
    {
        "query": "I want to cancel my subscription",
        "expected_intent": "cancel_subscription"
    },
    {
        "query": "How can I update my email address?",
        "expected_intent": "edit_email"
    }
]

results = []

for test in test_cases:

    query = test["query"]

    print("\n" + "=" * 60)
    print("QUERY:", query)

    start_time = time.time()

    try:
        retrieved = retrieve_context(query, top_k=3)

        answer = generate_safe_rag_response(query)

        response_time = round(
            time.time() - start_time, 2
        )

        print("\nAI RESPONSE:")
        print(answer)

        print("\nRETRIEVED RESULTS:")

        for item in retrieved:
            print(item)

        results.append({
            "Query": query,
            "Expected Intent": test["expected_intent"],
            "Response Time (seconds)": response_time,
            "Response Generated": bool(answer)
        })

    except Exception as e:

        print("ERROR:", str(e))

        results.append({
            "Query": query,
            "Expected Intent": test["expected_intent"],
            "Response Time (seconds)": None,
            "Response Generated": False
        })

df = pd.DataFrame(results)

df.to_csv(
    "data/processed/rag_evaluation_results.csv",
    index=False
)

print("\n\nFINAL EVALUATION")
print(df)

print("\nEvaluation completed!")
