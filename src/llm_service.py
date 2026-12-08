import ollama


def generate_ai_response(prompt):

    response = ollama.chat(
        model="llama3.2:3b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a professional business operations assistant. "
                    "Give concise, accurate and friendly responses. "
                    "Never invent prices, discounts, product features or availability. "
                    "Use only the information provided in the prompt. "
                    "Keep customer responses within 80 words. "
                    "Give clear, polite, concise and helpful responses."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]


if __name__ == "__main__":

    print("========== LOCAL AI ASSISTANT TEST ==========")

    question = input("Ask your AI assistant something: ")

    answer = generate_ai_response(question)

    print("\nAI Response:")
    print(answer)