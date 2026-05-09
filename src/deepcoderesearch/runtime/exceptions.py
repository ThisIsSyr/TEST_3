class DeepCodeError(Exception):
    """Base error for runtime failures."""


class HumanRejectedError(DeepCodeError):
    """Raised when operator rejects a gated action."""


class ToolExecutionError(DeepCodeError):
    """Raised when sandboxed tool constraints are violated."""
