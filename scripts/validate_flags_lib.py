"""Flag consolidation & .env hygiene validator for finhub-whitelabel.

Mirrors the finalized `config/features.yaml` schema and `.env` hygiene rules from
the FinHub offline release without requiring network access or Node/Bun.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

try:
    import yaml  # type: ignore[import-untyped]
except Exception:  # pragma: no cover - optional fallback when PyYAML absent
    yaml = None  # type: ignore[assignment]


EXEMPT_ENV_VARS = frozenset({"FINCLAW_GUEST_FLAT_WORKSPACE"})

# All env vars registered in FLAG_REGISTRY (including deprecated/inverted aliases).
REGISTRY_ENV_VARS = frozenset(
    {
        # Rollout gates
        "DURABLE_EXECUTION_MANAGED_ADMISSION",
        "DURABLE_EXECUTION_DP_CHAT_START",
        "OPEN_LOOP_PUBLICATION_EFFECT_KEYS",
        "OPEN_LOOP_DURABLE_OUTBOX_HANDOFF",
        "A2A_GATEWAY_DELEGATED_TASK_CONTROL",
        "RESTATE_CRON_CUTOVER_PROTOCOL",
        "AI_INFRA_RS_DURABILITY_D1",
        "AI_INFRA_RS_DURABILITY_D2",
        "AI_INFRA_RS_DURABILITY_D3",
        "CONVERSATION_LEASE_MODE",
        "SESSION_RUNTIME_SWITCH",
        # Operator flags
        "PROACTIVE_SUPER_AGENT_ENABLED",
        "AG_UI_ACTIVITY_NARRATION_ENABLED",
        "AG_UI_ENFORCE_REGISTERED_AGENT",
        "MCP_UI_REQUIRE_MCP_SERVERS_ALLOWLIST",
        "AGENT_MODE",
        "AI_INFRA_SHADOW_MODE",
        "CLAW_CONTRACT_HANDSHAKE",
        "CONVERSATION_STORE_MULTI_TENANT",
        "OPEN_LOOP_WAKE_WORKER",
        "OAUTH_PROVIDER_ENABLED",
        "PUBLIC_REGISTRATION_ENABLED",
        "AUTH_MODE",
        "AUTH_FABRIC_ENABLED",
        "AUTH_FABRIC_MODE",
        "AUTH_FABRIC_ENFORCEMENT_PROXY_ENABLED",
        "AUTH_FABRIC_ALLOW_DIRECT_ENFORCE",
        "AUTH_FABRIC_REQUIRE_PROVENANCE",
        "SKILL_SCAN_ENABLED",
        "CATALOG_SEED_ENABLED",
        "CATALOG_SEED_FETCH_ON_SYNC",
        "CATALOG_SEED_FETCH_ON_STARTUP",
        "CATALOG_SEED_FETCH_WHEN_EMPTY",
        "CATALOG_ALIGN_ON_STARTUP",
        "SKIP_CATALOG_ALIGN",
        "APNS_ENABLED",
        "FCM_ENABLED",
        "PUSH_MOCK_MODE",
        "FINCLAW_GUEST_FLAT_WORKSPACE",
        "CLAW_ROUTE_LOOPBACK_REWRITE",
        "CLAW_FLEET_STOP_ALL_ON_SHUTDOWN",
        "PLATFORM_POOL_ISOLATION_READY",
        "A2A_GATEWAY_EXTERNAL_ALLOW_PRIVATE_HOSTS",
        "A2A_GATEWAY_EXTERNAL_ALLOW_HTTP",
        "REDIS_CLUSTER_ENABLED",
    }
)

# Flags deleted, retired, or graduated in FinHub flag consolidation.
RETIRED_OR_DELETED_FLAGS = frozenset(
    {
        "G5_HOST_TOOL_INVOCATION",
        "g5_host_tool_invocation",
        "PER_SESSION_STREAM_STATE_ENABLED",
        "WORKSPACE_WRITER_FILE_BRIDGE",
        "WORKSPACE_WRITER_LEASE_BACKEND",
        "DURABLE_EXECUTION_REPORT_V1_PILOT",
        "PROACTIVE_FINHUB_CHAT_SOURCE_ENABLED",
        "AG_UI_PROACTIVE_TURN_COMPLETE_HOOK",
        "PROACTIVE_APPROVAL_MODE",
        "PREFER_LOCAL_SESSION_FOR_CONNECT",
        "AG_UI_KEEP_CHECKPOINT_WHEN_EMPTY",
        "RUN_RESUME_ENABLED",
        "ORCHESTRATOR_SIBLING_AGENTS_CONTEXT",
        "ORCHESTRATOR_ONBOARDING_ENABLED",
        "ENABLE_ROLLING_TOKEN_LIMIT_CHECK",
        "CHANNEL_INBOX_DUAL_WRITE",
        "CLAW_CONTRACT_HANDSHAKE_STRICT",
        "AI_INFRA_RS_SKIP_CONTRACT_HANDSHAKE",
        "CONFIG_AUTH_FABRIC_ENABLED",
        "CONFIG_AUTH_FABRIC_MODE",
        "CONFIG_AUTH_FABRIC_ENFORCEMENT_PROXY_ENABLED",
        "ONBOARDING_ENABLED",
        "MULTI_TENANT",
    }
)

# Expected schema in deploy/features.yaml.example: path -> ("bool",) or ("enum", allowed_values)
FEATURES_YAML_SCHEMA: dict[str, tuple[str, tuple[str, ...]]] = {
    "rollout.durable_execution.managed_admission": ("bool", ()),
    "rollout.durable_execution.dp_chat_start": ("bool", ()),
    "rollout.open_loop.publication_effect_keys": ("bool", ()),
    "rollout.open_loop.durable_outbox_handoff": ("bool", ()),
    "rollout.a2a_gateway.delegated_task_control": ("bool", ()),
    "rollout.claw_fleet.restate_cron_cutover_protocol": ("bool", ()),
    "rollout.finclaw.durability_d1": ("bool", ()),
    "rollout.finclaw.durability_d2": ("bool", ()),
    "rollout.finclaw.durability_d3": ("bool", ()),
    "rollout.conversation_lease_mode": ("enum", ("off", "log_only", "enforce")),
    "rollout.conversation_store.session_runtime_switch": ("bool", ()),
    "operator.proactive_super_agent.enabled": ("bool", ()),
    "operator.ag_ui.activity_narration_enabled": ("bool", ()),
    "operator.ag_ui.enforce_registered_agent": ("bool", ()),
    "operator.ag_ui.require_mcp_servers_allowlist": ("bool", ()),
    "operator.ag_ui.agent_mode": ("enum", ("orchestrator", "emulated")),
    "operator.orchestrator.ai_infra_shadow_mode": ("bool", ()),
    "operator.orchestrator.claw_contract_handshake": ("enum", ("off", "warn", "strict")),
    "operator.conversation_store.multi_tenant": ("bool", ()),
    "operator.open_loop.wake_worker_enabled": ("bool", ()),
    "operator.identity.oauth_provider_enabled": ("bool", ()),
    "operator.identity.public_registration_enabled": ("bool", ()),
    "operator.identity.auth_mode": ("enum", ("mixed", "local", "oidc")),
    "operator.identity.platform_pool_isolation_ready": ("bool", ()),
    "operator.auth_fabric.allow_direct_enforce": ("bool", ()),
    "operator.auth_fabric.require_provenance": ("bool", ()),
    "operator.skill_service.skill_scan_enabled": ("bool", ()),
    "operator.skill_service.catalog_seed_enabled": ("bool", ()),
    "operator.skill_service.catalog_seed_fetch_on_sync": ("bool", ()),
    "operator.skill_service.catalog_seed_fetch_on_startup": ("bool", ()),
    "operator.skill_service.catalog_seed_fetch_when_empty": ("bool", ()),
    "operator.skill_service.catalog_align_on_startup": ("bool", ()),
    "operator.push.apns_enabled": ("bool", ()),
    "operator.push.fcm_enabled": ("bool", ()),
    "operator.push.mock_mode": ("bool", ()),
    "operator.claw_fleet.finclaw_guest_flat_workspace": ("bool", ()),
    "operator.claw_fleet.route_loopback_rewrite": ("bool", ()),
    "operator.claw_fleet.stop_all_on_shutdown": ("bool", ()),
    "operator.a2a_gateway.external_allow_private_hosts": ("bool", ()),
    "operator.a2a_gateway.external_allow_http": ("bool", ()),
    "operator.redis.cluster_enabled": ("bool", ()),
}

EXPECTED_WHITELABEL_ROLLOUT_DEFAULTS: dict[str, Any] = {
    "rollout.durable_execution.managed_admission": True,
    "rollout.durable_execution.dp_chat_start": True,
    "rollout.open_loop.publication_effect_keys": False,
    "rollout.open_loop.durable_outbox_handoff": False,
    "rollout.a2a_gateway.delegated_task_control": False,
    "rollout.claw_fleet.restate_cron_cutover_protocol": False,
    "rollout.finclaw.durability_d2": False,
    "rollout.finclaw.durability_d3": False,
    "rollout.conversation_lease_mode": "off",
    "rollout.conversation_store.session_runtime_switch": False,
}

# Keys that must remain in config/services.yaml, never duplicated into features.yaml.
FORBIDDEN_FEATURES_YAML_PATHS = (
    "features.honeytokens",
    "features.auth_fabric",
    "operator.honeytokens",
    "operator.auth_fabric.enabled",
    "operator.auth_fabric.mode",
    "operator.auth_fabric.enforcement_proxy_enabled",
)


@dataclass
class FlagIssue:
    file: str
    line: int
    code: str
    message: str


@dataclass
class FlagValidationResult:
    issues: list[FlagIssue] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return len(self.issues) == 0


def _strip_inline_comment(raw: str) -> str:
    in_single = False
    in_double = False
    for idx, ch in enumerate(raw):
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double and (idx == 0 or raw[idx - 1].isspace()):
            return raw[:idx].strip()
    return raw.strip()


def _unquote(raw: str) -> str:
    trimmed = raw.strip()
    if len(trimmed) >= 2 and (
        (trimmed[0] == '"' and trimmed[-1] == '"') or (trimmed[0] == "'" and trimmed[-1] == "'")
    ):
        return trimmed[1:-1]
    return trimmed


def _is_allowed_compose_value(env_var: str, raw_rhs: str) -> bool:
    rhs = _unquote(_strip_inline_comment(raw_rhs)).strip()
    if rhs == "":
        return True
    return rhs in {f"${env_var}", f"${{{env_var}}}", f"${{{env_var}:-}}", f"${{{env_var}-}}"}


def _get_yaml_path(doc: Any, dotted_path: str) -> tuple[bool, Any]:
    cur = doc
    for seg in dotted_path.split("."):
        if not isinstance(cur, dict) or seg not in cur:
            return False, None
        cur = cur[seg]
    return True, cur


def check_yaml11_quoted_enums(rel_file: str, content: str) -> list[FlagIssue]:
    issues: list[FlagIssue] = []
    for idx, raw_line in enumerate(content.splitlines(), start=1):
        trimmed = raw_line.strip()
        if not trimmed or trimmed.startswith("#"):
            continue
        m = re.match(r"^([a-zA-Z0-9_.-]+):\s*(.+)$", trimmed)
        if not m:
            continue
        key, rhs = m.group(1), _strip_inline_comment(m.group(2))
        if re.fullmatch(r"(?:off|on|yes|no)", rhs, flags=re.IGNORECASE):
            issues.append(
                FlagIssue(
                    file=rel_file,
                    line=idx,
                    code="yaml11_unquoted_enum",
                    message=f'key "{key}" has unquoted YAML 1.1 boolean-like value "{rhs}" — quote as "{rhs}"',
                )
            )
    return issues


def check_env_hygiene_text(rel_file: str, content: str, kind: str) -> list[FlagIssue]:
    issues: list[FlagIssue] = []
    for idx, raw_line in enumerate(content.splitlines(), start=1):
        trimmed = raw_line.strip()
        if not trimmed or trimmed.startswith("#"):
            continue

        if kind == "dotenv":
            m = re.match(r"^([A-Z][A-Z0-9_]*)=(.*)$", trimmed)
            if not m:
                continue
            env_var, rhs = m.group(1), m.group(2)
            if env_var not in REGISTRY_ENV_VARS or env_var in EXEMPT_ENV_VARS:
                continue
            val = _unquote(_strip_inline_comment(rhs)).strip()
            if val != "":
                issues.append(
                    FlagIssue(
                        file=rel_file,
                        line=idx,
                        code="dotenv_flag_default",
                        message=f'non-empty default "{val}" for {env_var} (comment out or leave blank; source of truth is config/features.yaml)',
                    )
                )
            continue

        if kind == "compose":
            list_match = re.match(r"^-\s*['\"]?([A-Z][A-Z0-9_]*)=(.*)$", trimmed)
            if list_match:
                env_var, rhs = list_match.group(1), list_match.group(2)
                if env_var not in REGISTRY_ENV_VARS or env_var in EXEMPT_ENV_VARS:
                    continue
                if (trimmed.startswith('- "') and rhs.endswith('"')) or (
                    trimmed.startswith("- '") and rhs.endswith("'")
                ):
                    rhs = rhs[:-1]
                if not _is_allowed_compose_value(env_var, rhs):
                    issues.append(
                        FlagIssue(
                            file=rel_file,
                            line=idx,
                            code="compose_flag_default",
                            message=f'non-empty Compose default "{rhs.strip()}" for {env_var} (use empty passthrough ${{{env_var}:-}})',
                        )
                    )
                continue

            map_match = re.match(r"^([A-Z][A-Z0-9_]*):\s*(.*)$", trimmed)
            if map_match:
                env_var, rhs = map_match.group(1), map_match.group(2)
                if env_var not in REGISTRY_ENV_VARS or env_var in EXEMPT_ENV_VARS:
                    continue
                if not _is_allowed_compose_value(env_var, rhs):
                    issues.append(
                        FlagIssue(
                            file=rel_file,
                            line=idx,
                            code="compose_flag_default",
                            message=f'non-empty Compose default "{rhs.strip()}" for {env_var} (use empty passthrough ${{{env_var}:-}})',
                        )
                    )
            continue

        if kind == "helm-values":
            m = re.match(r"^([A-Z][A-Z0-9_]*):\s*(.*)$", trimmed)
            if not m:
                continue
            env_var, rhs = m.group(1), m.group(2)
            if env_var not in REGISTRY_ENV_VARS or env_var in EXEMPT_ENV_VARS:
                continue
            val = _unquote(_strip_inline_comment(rhs)).strip()
            if val != "":
                issues.append(
                    FlagIssue(
                        file=rel_file,
                        line=idx,
                        code="helm_flag_default",
                        message=f'non-empty Helm values default "{val}" for {env_var} (use "" or omit; source of truth is config/features.yaml)',
                    )
                )
    return issues


def check_retired_flag_references(rel_file: str, content: str) -> list[FlagIssue]:
    issues: list[FlagIssue] = []
    pattern = re.compile(
        r"\b(" + "|".join(re.escape(name) for name in sorted(RETIRED_OR_DELETED_FLAGS)) + r")\b"
    )
    for idx, line in enumerate(content.splitlines(), start=1):
        for m in pattern.finditer(line):
            issues.append(
                FlagIssue(
                    file=rel_file,
                    line=idx,
                    code="retired_flag_reference",
                    message=f'reference to deleted/graduated flag "{m.group(1)}"',
                )
            )
    return issues


def check_features_yaml_file(root: Path, rel_file: str = "deploy/features.yaml.example") -> list[FlagIssue]:
    path = root / rel_file
    if not path.is_file():
        return [FlagIssue(file=rel_file, line=1, code="missing_file", message=f"{rel_file} is missing")]

    content = path.read_text(encoding="utf-8")
    issues: list[FlagIssue] = []
    issues.extend(check_yaml11_quoted_enums(rel_file, content))
    issues.extend(check_retired_flag_references(rel_file, content))

    if yaml is None:
        return issues

    try:
        parsed = yaml.safe_load(content)
    except Exception as exc:
        issues.append(FlagIssue(file=rel_file, line=1, code="invalid_yaml", message=f"YAML parse error: {exc}"))
        return issues

    if not isinstance(parsed, dict):
        issues.append(FlagIssue(file=rel_file, line=1, code="invalid_yaml", message="top-level YAML must be a mapping"))
        return issues

    for forbidden in FORBIDDEN_FEATURES_YAML_PATHS:
        found, _ = _get_yaml_path(parsed, forbidden)
        if found:
            issues.append(
                FlagIssue(
                    file=rel_file,
                    line=1,
                    code="services_yaml_boundary",
                    message=f'"{forbidden}" belongs in config/services.yaml, not {rel_file}',
                )
            )

    for dotted, (kind, allowed) in FEATURES_YAML_SCHEMA.items():
        found, val = _get_yaml_path(parsed, dotted)
        if not found:
            issues.append(
                FlagIssue(
                    file=rel_file,
                    line=1,
                    code="missing_schema_key",
                    message=f'missing key "{dotted}" in {rel_file}',
                )
            )
            continue
        if kind == "bool" and not isinstance(val, bool):
            issues.append(
                FlagIssue(
                    file=rel_file,
                    line=1,
                    code="invalid_value_type",
                    message=f'expected boolean at "{dotted}", got {type(val).__name__} ({val!r})',
                )
            )
        elif kind == "enum" and (not isinstance(val, str) or val not in allowed):
            issues.append(
                FlagIssue(
                    file=rel_file,
                    line=1,
                    code="invalid_enum_value",
                    message=f'invalid enum value {val!r} at "{dotted}" (expected one of: {", ".join(allowed)})',
                )
            )

    for dotted, expected in EXPECTED_WHITELABEL_ROLLOUT_DEFAULTS.items():
        found, val = _get_yaml_path(parsed, dotted)
        if found and val != expected:
            issues.append(
                FlagIssue(
                    file=rel_file,
                    line=1,
                    code="unexpected_whitelabel_default",
                    message=f'expected white-label default {expected!r} at "{dotted}", got {val!r}',
                )
            )

    def _flatten_keys(node: dict[str, Any], prefix: str = "") -> list[str]:
        out: list[str] = []
        for k, v in node.items():
            full = f"{prefix}.{k}" if prefix else str(k)
            if isinstance(v, dict):
                out.extend(_flatten_keys(v, full))
            else:
                out.append(full)
        return out

    for dotted in _flatten_keys(parsed):
        if dotted not in FEATURES_YAML_SCHEMA and not any(
            dotted == fb or dotted.startswith(fb + ".") for fb in FORBIDDEN_FEATURES_YAML_PATHS
        ):
            issues.append(
                FlagIssue(
                    file=rel_file,
                    line=1,
                    code="unknown_schema_key",
                    message=f'unexpected key "{dotted}" not in finalized config/features.yaml schema',
                )
            )

    return issues


def run_flag_validation(root: Path) -> FlagValidationResult:
    result = FlagValidationResult()
    result.issues.extend(check_features_yaml_file(root))

    deploy_dir = root / "deploy"
    if deploy_dir.is_dir():
        for env_file in sorted(deploy_dir.glob("*.env.example")):
            rel = str(env_file.relative_to(root))
            text = env_file.read_text(encoding="utf-8")
            result.issues.extend(check_env_hygiene_text(rel, text, "dotenv"))
            result.issues.extend(check_retired_flag_references(rel, text))

        compose_dir = deploy_dir / "compose"
        if compose_dir.is_dir():
            for yml in sorted(compose_dir.glob("*.yml")) + sorted(compose_dir.glob("*.yaml")):
                rel = str(yml.relative_to(root))
                text = yml.read_text(encoding="utf-8")
                result.issues.extend(check_env_hygiene_text(rel, text, "compose"))
                result.issues.extend(check_retired_flag_references(rel, text))

        helm_dir = deploy_dir / "helm"
        if helm_dir.is_dir():
            for yml in sorted(helm_dir.glob("values*.yaml")) + sorted(helm_dir.glob("values*.yml")):
                rel = str(yml.relative_to(root))
                text = yml.read_text(encoding="utf-8")
                result.issues.extend(check_env_hygiene_text(rel, text, "helm-values"))
                result.issues.extend(check_retired_flag_references(rel, text))

    # Guard active docs, skills, and READMEs against deleted/graduated flag regressions.
    doc_candidates: list[Path] = []
    for rel_glob in ("README*.md", "AGENTS.md", "docs/**/*.md", "skills/**/*.md", "deploy/**/*.md"):
        doc_candidates.extend(sorted(root.glob(rel_glob)))
    for doc_path in doc_candidates:
        if not doc_path.is_file():
            continue
        rel = str(doc_path.relative_to(root))
        result.issues.extend(check_retired_flag_references(rel, doc_path.read_text(encoding="utf-8")))

    return result


def print_flag_result(result: FlagValidationResult) -> int:
    if result.ok:
        print("validate-flags: PASS")
        return 0
    print(f"validate-flags: FAIL ({len(result.issues)} issue(s))")
    for issue in result.issues:
        print(f"  - {issue.file}:{issue.line} [{issue.code}] {issue.message}")
    return 1
