
import pickle
import faiss
import numpy as np
import requests
import re
import joblib

from pathlib import Path
from sentence_transformers import SentenceTransformer


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_DIR = BASE_DIR / "models"

FAISS_PATH = MODEL_DIR / "semantic_search" / "faiss_index.bin"
METADATA_PATH = MODEL_DIR / "semantic_search" / "metadata.pkl"

ML_MODEL_PATH = MODEL_DIR / "best_intent_model.pkl"
VECTORIZER_PATH = MODEL_DIR / "best_vectorizer.pkl"

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "qwen2.5:1.5b"

SIMILARITY_THRESHOLD = 0.60
TOP_K = 5


# ==========================================
# 2. LOAD EMBEDDING MODEL
# ==========================================

embedding_model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2",
    device="cpu"
)


# ==========================================
# 3. LOAD FAISS INDEX
# ==========================================

loaded_index = faiss.read_index(
    str(FAISS_PATH)
)


# ==========================================
# 4. LOAD METADATA
# ==========================================

with open(METADATA_PATH, "rb") as file:
    loaded_metadata = pickle.load(file)


# ==========================================
# 5. LOAD ML INTENT MODEL
# ==========================================

intent_model = joblib.load(ML_MODEL_PATH)
intent_vectorizer = joblib.load(VECTORIZER_PATH)

print("ResolveAI RAG components loaded successfully!")
print("FAISS vectors:", loaded_index.ntotal)
print("Intent model loaded successfully!")


# ==========================================
# 6. PREDICT CUSTOMER INTENT
# ==========================================

def predict_intent(query):

    query_vector = intent_vectorizer.transform([query])

    predicted_intent = intent_model.predict(query_vector)[0]

    confidence = None

    if hasattr(intent_model, "decision_function"):

        scores = intent_model.decision_function(query_vector)
        confidence = float(np.max(scores))

    elif hasattr(intent_model, "predict_proba"):

        probabilities = intent_model.predict_proba(query_vector)
        confidence = float(np.max(probabilities))

    return predicted_intent, confidence


# ==========================================
# 7. FAISS SEMANTIC RETRIEVAL
# ==========================================

def semantic_retrieval(query, top_k=TOP_K):

    query_embedding = embedding_model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    ).astype("float32")

    scores, indices = loaded_index.search(
        query_embedding,
        top_k
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx == -1:
            continue

        result = loaded_metadata[idx].copy()
        result["similarity_score"] = float(score)

        results.append(result)

    return results


# ==========================================
# 8. IMPROVED HYBRID RETRIEVAL
# ==========================================

def retrieve_context(query, top_k=TOP_K):

    predicted_intent, intent_confidence = predict_intent(query)

    search_k = min(
        max(top_k * 20, 50),
        loaded_index.ntotal
    )

    semantic_results = semantic_retrieval(
        query,
        top_k=search_k
    )

    if predicted_intent == "track_order":

        matching_results = [
            item for item in semantic_results
            if item.get("intent") == "track_order"
        ]

        if matching_results:
            selected_results = matching_results[:top_k]
        else:
            selected_results = semantic_results[:top_k]

    else:
        selected_results = semantic_results[:top_k]

    hybrid_results = []

    for item in selected_results:

        semantic_score = item["similarity_score"]
        result_intent = item.get("intent", "")

        intent_match = result_intent == predicted_intent

        hybrid_score = semantic_score

        if intent_match:
            hybrid_score += 0.15

        item["predicted_intent"] = predicted_intent
        item["intent_match"] = intent_match
        item["hybrid_score"] = float(hybrid_score)

        hybrid_results.append(item)

    hybrid_results.sort(
        key=lambda x: x["hybrid_score"],
        reverse=True
    )

    return hybrid_results[:top_k]


# ==========================================
# 9. BUILD SAFE CONTEXT
# ==========================================

def build_safe_context(retrieved_results):

    safe_context = []

    for item in retrieved_results:

        response_text = item.get("response", "")

        sentences = re.split(
            r'(?<=[.!?])\s+',
            response_text
        )

        cleaned_sentences = [
            sentence.strip()
            for sentence in sentences
            if "{{" not in sentence and "}}" not in sentence
        ]

        cleaned_response = " ".join(cleaned_sentences)

        if cleaned_response.strip():

            safe_context.append({
                "intent": item.get("intent", ""),
                "response": cleaned_response,
                "similarity": item["similarity_score"],
                "hybrid_score": item["hybrid_score"]
            })

    return safe_context


# ==========================================
# 10. GENERATE SAFE RAG RESPONSE
# ==========================================

def generate_safe_rag_response(query):

    # Email address update safety check
    email_update_pattern = (
        r"\b(change|update|edit|modify|correct)\b"
        r".{0,40}\b(email|e-mail)\b"
        r"|"
        r"\b(email|e-mail)\b"
        r".{0,40}\b(change|update|edit|modify)\b"
    )

    if re.search(
        email_update_pattern,
        query,
        re.IGNORECASE
    ):

        return (
            "I can help with account-related questions, "
            "but I don't have verified instructions for "
            "changing your email address. Please contact "
            "official customer support for assistance."
        )

    # Reliable order tracking response
    predicted_intent, _ = predict_intent(query)

    if predicted_intent == "track_order":

        return (
            "I'd be happy to help you track your order. "
            "Could you please provide your order number? "
            "Once you share the order details, our customer "
            "support team can help you check its status."
        )
        # Reliable password recovery response
    if predicted_intent == "recover_password":

        return (
            "To reset your password, open the login page "
            "and select 'Forgot Password' if available. "
            "Enter your registered email address and follow "
            "the instructions you receive. Check your spam "
            "folder if needed. Never share your password or OTP."
        )

    # Retrieve relevant context
    results = retrieve_context(
        query,
        top_k=TOP_K
    )

    if not results:

        return (
            "I couldn't find reliable information. "
            "Please clarify your question."
        )

    # Check semantic similarity
    best_similarity = max(
        item["similarity_score"]
        for item in results
    )

    if best_similarity < SIMILARITY_THRESHOLD:

        return (
            "I couldn't find reliable information. "
            "Please contact official customer support."
        )

    safe_context = build_safe_context(results)

    if not safe_context:

        return (
            "I couldn't find sufficient verified information. "
            "Please contact official customer support."
        )

    context_text = "\n\n".join([

        f"Intent: {item['intent']}\n"
        f"Reference: {item['response']}"

        for item in safe_context

    ])

    prompt = f"""
You are ResolveAI, a professional customer support assistant.

Use the following reference information to answer the customer.

REFERENCE INFORMATION:
{context_text}

CUSTOMER QUESTION:
{query}

STRICT RULES:

1. Use only information supported by the references.
2. Never invent URLs, policies, phone numbers or contact details.
3. Never promise refunds, cancellations or other outcomes.
4. Never ask for passwords, OTPs or sensitive credentials.
5. If the references do not answer the question, say so clearly.
6. Do not confuse placing an order with tracking an order.
7. Do not confuse newsletter cancellation with paid subscription cancellation.
8. Do not confuse shipping address updates with email address updates.
9. Give a short, professional and polite response.

ANSWER:
"""

    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.2,
            "num_predict": 180
        }
    }

    try:

        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=180
        )

        response.raise_for_status()

        answer = response.json().get(
            "response", ""
        ).strip()

        answer = re.sub(
            r"\{\{.*?\}\}",
            "[not available]",
            answer
        )

        if not answer:

            return (
                "Sorry, I couldn't generate a response. "
                "Please try again."
            )

        return answer

    except requests.RequestException:

        return (
            "Sorry, the AI service is temporarily unavailable. "
            "Please try again."
        )

    except (ValueError, KeyError):

        return (
            "Sorry, an error occurred while generating "
            "the response. Please try again."
        )


print("Improved Hybrid RAG pipeline is ready!")
