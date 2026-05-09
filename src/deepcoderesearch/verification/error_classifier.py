from __future__ import annotations

from enum import Enum


class ErrorCategory(str, Enum):
    SyntaxError = "SyntaxError"
    ImportError = "ImportError"
    ModuleNotFoundError = "ModuleNotFoundError"
    AssertionError = "AssertionError"
    Timeout = "Timeout"
    ToolError = "ToolError"
    Unknown = "Unknown"


class ErrorClassifier:
    def classify(self, log: str) -> ErrorCategory:
        s = log
        low = s.lower()
        if "timeouterror" in low or "timeoutexpired" in low or ("timeout" in low and "timed out" in low):
            return ErrorCategory.Timeout
        if "ModuleNotFoundError" in s or "module not found" in low:
            return ErrorCategory.ModuleNotFoundError
        if "SyntaxError" in s or "syntaxerror" in low:
            return ErrorCategory.SyntaxError
        if "ImportError" in s or ("importerror" in low and "error" in low):
            return ErrorCategory.ImportError
        if "AssertionError" in s or " assertion " in low or "AssertionError".lower() in low:
            return ErrorCategory.AssertionError
        if "ToolError" in s or "tool error" in low:
            return ErrorCategory.ToolError
        return ErrorCategory.Unknown
