from __future__ import annotations

from dataclasses import dataclass

from deepcoderesearch.schemas.tools import PermissionLevel


@dataclass
class PolicyConfig:
    shell_requires_approval: bool = True
    write_requires_approval: bool = True
    network_requires_approval: bool = True
    execute_requires_approval: bool = True
    auto_approve_readonly: bool = False


def needs_human_approval(permission: PermissionLevel, cfg: PolicyConfig) -> bool:
    if permission == PermissionLevel.read:
        return False
    if permission == PermissionLevel.network:
        return cfg.network_requires_approval
    if permission == PermissionLevel.write:
        return cfg.write_requires_approval
    if permission == PermissionLevel.execute:
        return cfg.shell_requires_approval or cfg.execute_requires_approval
    return True
