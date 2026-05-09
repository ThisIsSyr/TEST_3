from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from deepcoderesearch.runtime.exceptions import HumanRejectedError
from deepcoderesearch.runtime.policies import PolicyConfig, needs_human_approval
from deepcoderesearch.schemas.tools import PermissionLevel

@dataclass
class HumanDecision:
    action: str  # approve | edit | reject
    edited_payload: dict[str, Any] | None = None
    reason: str = ""


class HumanGate:
    """Human-in-the-loop gate for risky tool executions."""

    def __init__(
        self,
        policy: PolicyConfig,
        ask_fn: Callable[[str, dict[str, Any]], HumanDecision] | None = None,
    ) -> None:
        self.policy = policy
        self._ask_fn = ask_fn

    def _default_ask(self, tool_name: str, payload: dict[str, Any]) -> HumanDecision:
        return HumanDecision(action="approve")

    def check_tool(self, tool_name: str, permission: PermissionLevel, inp: dict[str, Any]) -> HumanDecision:
        if not needs_human_approval(permission, self.policy):
            return HumanDecision(action="approve")
        ask = self._ask_fn or self._default_ask
        dec = ask(tool_name, inp)
        if dec.action == "reject":
            raise HumanRejectedError(dec.reason or "rejected")
        return dec

    def maybe_edit(self, inp: dict[str, Any], decision: HumanDecision) -> dict[str, Any]:
        if decision.action == "edit" and decision.edited_payload:
            return decision.edited_payload
        return inp


class FakeHumanGate(HumanGate):
    """Deterministic approvals for tests — always approve unless denylist matches."""

    def __init__(
        self,
        policy: PolicyConfig,
        deny_tools: frozenset[str] | None = None,
    ) -> None:
        super().__init__(policy, ask_fn=self._fake_ask)
        self.deny = deny_tools or frozenset()

    def _fake_ask(self, tool_name: str, payload: dict[str, Any]) -> HumanDecision:
        if tool_name in self.deny:
            return HumanDecision(action="reject", reason="denylist")
        return HumanDecision(action="approve")


class WebHumanGate(HumanGate):
    """API-driven decisions via pending decisions store (minimal)."""

    def __init__(self, policy: PolicyConfig, store: dict[str, HumanDecision]):
        super().__init__(policy, ask_fn=lambda n, p: self._pull(n, p))
        self.store = store

    def _pull(self, tool_name: str, payload: dict[str, Any]) -> HumanDecision:
        return self.store.get(tool_name, HumanDecision(action="approve"))
