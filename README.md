# 🤖 ResolveAI – Intelligent Customer Support Automation Platform

ResolveAI is an AI-powered customer support automation platform that combines **Natural Language Processing (NLP), Machine Learning, Semantic Search, Hybrid Retrieval-Augmented Generation (RAG), and Local Large Language Models (LLMs)** to understand customer queries and generate relevant responses.

The platform is designed to improve customer support automation through intelligent intent detection, sentiment analysis, emotion recognition, named entity extraction, and context-aware response generation.

## 🚀 Key Features

- **Intent Classification:** Predicts customer query intent using traditional Machine Learning models.
- **BERT-Based Classification:** Experiments with DistilBERT for intent classification.
- **Sentiment Analysis:** Identifies positive and negative customer sentiment.
- **Emotion Detection:** Detects emotions such as joy, sadness, anger, fear, love, and surprise.
- **Named Entity Recognition:** Extracts entities using spaCy.
- **Semantic Search:** Finds relevant support responses using Sentence Transformers and FAISS.
- **Hybrid RAG Pipeline:** Combines intent-based filtering and semantic retrieval.
- **Local LLM Integration:** Uses Qwen 2.5 (1.5B) through Ollama for response generation.
- **FastAPI Backend:** Provides REST API endpoints for customer queries.
- **Streamlit Dashboard:** Interactive customer support interface with conversation history and analytics.
- **SQLite Database:** Stores saved conversations and supports analytics.

## 🧠 Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Data Processing | Pandas, NumPy |
| Visualization | Matplotlib, Seaborn |
| Machine Learning | Scikit-learn |
| Deep Learning / NLP | PyTorch, Transformers |
| NLP Processing | NLTK, spaCy |
| Embeddings | Sentence Transformers |
| Vector Search | FAISS |
| LLM | Qwen 2.5 (1.5B) |
| LLM Runtime | Ollama |
| Backend | FastAPI |
| Frontend | Streamlit |
| Database | SQLite |
| Model Storage | Pickle |

## 🏗️ Project Architecture

```text
Customer Query
      |
      v
Streamlit Dashboard
      |
      v
FastAPI Backend
      |
      v
Intent Classification
      |
      v
Hybrid Retrieval Pipeline
      |
      +----------------------+
      |                      |
      v                      v
Intent Prediction      FAISS Semantic Search
      |                      |
      +----------+-----------+
                 |
                 v
          Context Selection
                 |
                 v
         
