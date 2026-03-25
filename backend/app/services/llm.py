from openai import AsyncOpenAI

from app.core.config import settings


class LLMService:
    def __init__(self) -> None:
        self.client = AsyncOpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None

    async def answer_question(self, *, question: str, contexts: list[dict]) -> str:
        if not contexts:
            return (
                "I could not find grounded support content for that question. "
                "Please clarify your request or escalate to a support agent."
            )

        context_block = "\n\n".join(
            f"[{index + 1}] {context['title']} | {context['section']}\n{context['content']}"
            for index, context in enumerate(contexts)
        )
        if self.client is None:
            return (
                f"Based on the indexed knowledge base, here is the best grounded answer:\n\n"
                f"{contexts[0]['snippet']}\n\n"
                "If this does not fully resolve your issue, I can escalate it to a support agent."
            )

        response = await self.client.responses.create(
            model=settings.openai_chat_model,
            input=[
                {
                    "role": "system",
                    "content": [
                        {
                            "type": "input_text",
                            "text": (
                                "You are a customer support AI. Answer only using the retrieved context. "
                                "If the answer is not grounded, say so clearly and recommend escalation."
                            ),
                        }
                    ],
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": f"Question: {question}\n\nRetrieved context:\n{context_block}",
                        }
                    ],
                },
            ],
        )
        return response.output_text
