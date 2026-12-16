
import ollama

from app.core.config import settings


client = ollama.Client(
    host=settings.OLLAMA_BASE_URL
)


def generate_answer(question: str, context: str) -> str:
    """
    Generate an answer using the local Ollama model.
    """

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    if not context.strip():
        return "No relevant information was found in the uploaded documents."

    response = client.chat(
        model=settings.OLLAMA_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "/no_think\n"
                    "You are a helpful document assistant. "
                    "Answer questions using only the supplied context. "
                    "If the answer is not available in the context, "
                    "clearly say that the information is not available "
                    "in the uploaded documents. Never invent information."
                ),
            },
            {
                "role": "user",
                "content": f"""
Context:
{context}

Question:
{question}

Answer:
""",
            },
        ],
        options={
            "temperature": 0.2,
            "num_predict": 1024,
        },
    )

    answer = response.message.content

    return answer.strip() if answer else "No answer generated."
