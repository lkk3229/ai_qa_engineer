class LLMError(Exception):
    """Base exception for LLM-related failures."""


class LLMConnectionError(LLMError):
    """Raised when the Ollama server is unavailable."""


class LLMTimeoutError(LLMError):
    """Raised when the LLM request times out."""


class LLMModelNotFoundError(LLMError):
    """Raised when the requested model is unavailable."""


class LLMResponseError(LLMError):
    """Raised for other Ollama API failures."""


class LLMInvalidResponseError(LLMError, ValueError):
    """Raised when the generated response is invalid."""