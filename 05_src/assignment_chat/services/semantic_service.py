import json
import os
from openai import OpenAI
import chromadb


# Initialize OpenAI client using API Gateway
client = OpenAI(
    base_url="https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1",
    api_key="any value",
    default_headers={"x-api-key": os.getenv("API_GATEWAY_KEY")}
)


# Persistent Chroma client
chroma_client = chromadb.PersistentClient(path="./chroma_db")


def get_embedding(text: str):
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding


def initialize_vector_store():
    """
    Load JSON data and store embeddings in persistent ChromaDB.
    Run this once to build the vector store.
    """

    collection = chroma_client.get_or_create_collection(
        name="policy_documents"
    )

    with open("data/policy_documents.json", "r") as f:
        documents = json.load(f)

    for doc in documents:
        embedding = get_embedding(doc["content"])

        collection.add(
            documents=[doc["content"]],
            metadatas=[{"title": doc["title"]}],
            ids=[doc["id"]],
            embeddings=[embedding]
        )

    print("Vector store initialized successfully.")


def query_vector_store(query: str):
    """
    Perform semantic search over stored documents.
    """

    collection = chroma_client.get_collection(name="policy_documents")

    query_embedding = get_embedding(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=2
    )

    return results


def answer_semantic_query(question: str) -> str:
    """
    Retrieve relevant documents and generate a natural-language answer.
    """

    results = query_vector_store(question)

    retrieved_docs = results["documents"][0]

    context = "\n\n".join(retrieved_docs)

    prompt = f"""
You are PolicyNavigator, a policy analysis assistant.

Using ONLY the information below, answer the question clearly and concisely.

Context:
{context}

Question:
{question}

Answer:
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a professional policy analyst."},
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content