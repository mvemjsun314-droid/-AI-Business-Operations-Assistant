import streamlit as st
from google import genai


def generate_ai_response(prompt):

    try:
        client = genai.Client(
            api_key=st.secrets["GEMINI_API_KEY"]
        )

        response = client.models.generate_content(
           model="gemini-3.5-flash-lite",
            contents=[
                {
                    "role": "user",
                    "parts": [
                        {
                            "text": (
                                "You are a professional business operations assistant. "
                                "Give concise, accurate and friendly responses. "
                                "Never invent prices, discounts, product features or availability. "
                                "Use only the information provided in the prompt. "
                                "Keep customer responses within 80 words. "
                                "Give clear, polite, concise and helpful responses.\n\n"
                                + prompt
                            )
                        }
                    ]
                }
            ]
        )

        return response.text

    except Exception as e:
        return f"AI service error: {str(e)}"