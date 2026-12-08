import os
import ollama
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


DOCUMENTS_PATH = "documents"


def load_documents():

    documents = []

    for filename in os.listdir(DOCUMENTS_PATH):

        if filename.endswith(".txt"):

            filepath = os.path.join(DOCUMENTS_PATH, filename)

            with open(filepath, "r", encoding="utf-8") as file:

                text = file.read()

                documents.append(text)

    return documents


def search_documents(query, documents):

    if not documents:
        return []

    vectorizer = TfidfVectorizer()

    document_vectors = vectorizer.fit_transform(documents)

    query_vector = vectorizer.transform([query])

    similarity_scores = cosine_similarity(
        query_vector,
        document_vectors
    )

    best_match_index = similarity_scores.argmax()

    return documents[best_match_index]


def generate_answer(question, context):

    response = ollama.chat(
        model="llama3.2:3b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a professional business knowledge assistant. "
                    "Answer using the provided business documents. "
                    "If the answer is not available in the documents, "
                    "say that the information is unavailable."
                )
            },
            {
                "role": "user",
                "content": f"""
                Business Documents:
                {context}

                Customer Question:
                {question}
                """
            }
        ]
    )

    return response["message"]["content"]


def knowledge_assistant():

    print("\n========== BUSINESS KNOWLEDGE ASSISTANT ==========")

    documents = load_documents()

    if not documents:

        print("No business documents found.")

        return

    question = input("Ask a business-related question: ")

    context = search_documents(question, documents)

    answer = generate_answer(question, context)

    print("\nAI Answer:")
    print(answer)


if __name__ == "__main__":

    knowledge_assistant()