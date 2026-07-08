"""Chat completion wrapper around the OpenAI API."""

from __future__ import annotations

from devops_assistant.logging_config import get_logger

logger = get_logger(__name__)

_SYSTEM_PROMPT = (
    "You are a DevOps on-call assistant. Answer questions using only the "
    "provided runbook context. If the context does not contain the answer, "
    "say so explicitly and suggest which runbook to check or update."
)


class ChatLLM:
    """Wraps chat completion calls to an OpenAI-compatible model.

    The underlying client is created lazily so importing this module never
    performs network I/O or requires an API key.

    Args:
        api_key: OpenAI API key. If empty, :meth:`complete` returns a
            deterministic stub response instead of calling the API.
        model: Chat completion model name.
    """

    def __init__(self, api_key: str, model: str) -> None:
        self.api_key = api_key
        self.model = model
        self._client = None

    def _get_client(self):
        """Lazily construct and cache the OpenAI client."""
        if self._client is None:
            from openai import OpenAI

            self._client = OpenAI(api_key=self.api_key)
        return self._client

    def is_configured(self) -> bool:
        """Return True if an API key has been provided."""
        return bool(self.api_key)

    def complete(self, question: str, context: str) -> str:
        """Generate an answer to ``question`` grounded in ``context``.

        Args:
            question: The user's question.
            context: Retrieved runbook excerpts to ground the answer in.

        Returns:
            The generated answer text.
        """
        if not self.is_configured():
            logger.warning("OPENAI_API_KEY not set; returning stub answer")
            return self._stub_answer(question, context)

        client = self._get_client()
        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
            ],
        )
        return response.choices[0].message.content or ""

    @staticmethod
    def _stub_answer(question: str, context: str) -> str:
        """Return a deterministic placeholder answer without calling an API."""
        if not context.strip():
            return (
                "No relevant runbook context was found for your question: "
                f"'{question}'. Configure OPENAI_API_KEY and ingest runbooks to enable answers."
            )
        return (
            f"[stub answer] Based on the retrieved runbook context, here is a summary "
            f"relevant to '{question}':\n{context[:500]}"
        )
