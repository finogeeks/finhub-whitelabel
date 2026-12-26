"""Automated flag schema & .env hygiene validator tests (positive + negative)."""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from validate_flags_lib import (  # noqa: E402
    RELEASE_PLACEHOLDERS,
    check_env_hygiene_text,
    check_features_yaml_file,
    check_release_placeholders,
    check_retired_flag_references,
    check_yaml11_quoted_enums,
    run_flag_validation,
)

LEGACY_DURABLE_ENV_EXAMPLE = """# Legacy pre-consolidation durable-execution.env.example kept by an existing fork
FLEET_COMPOSE_PROFILES=persona-skill,claw-fleet-manager,durable-execution
DURABLE_EXECUTION_MANAGED_ADMISSION=0
DURABLE_EXECUTION_REPORT_V1_PILOT=0
OPEN_LOOP_PUBLICATION_EFFECT_KEYS=0
OPEN_LOOP_DURABLE_OUTBOX_HANDOFF=0
A2A_GATEWAY_DELEGATED_TASK_CONTROL=0
G5_HOST_TOOL_INVOCATION=0
RESTATE_CRON_CUTOVER_PROTOCOL=0
"""

LEGACY_OAUTH_ENV_EXAMPLE = """# Legacy pre-consolidation oauth-provider.env.example
OAUTH_PROVIDER_ENABLED=false
OAUTH_ISSUER=https://hub.example.com
OAUTH_LOGIN_URL=https://hub.example.com/login
"""


class FlagValidationTests(unittest.TestCase):
    def _fill_placeholders(self, text: str) -> str:
        return (
            text.replace("<MIN_FEATURES_YAML_RELEASE>", "1.1.38")
            .replace("<BUILD_SHA>", "deadbeef")
        )

    def _copy_deploy_tree(self, *, fill_placeholders: bool = True) -> Path:
        tmp = Path(tempfile.mkdtemp(prefix="finhub-wl-flags-"))
        self.addCleanup(shutil.rmtree, tmp, True)
        for rel in (
            "deploy/features.yaml.example",
            "deploy/durable-execution.env.example",
            "deploy/oauth-provider.env.example",
            "deploy/compose/docker-compose.whitelabel.override.yml",
            "deploy/compose/docker-compose.services-config.override.yml",
            "deploy/helm/values-whitelabel.yaml",
            "deploy/helm/values-services-config.yaml",
        ):
            src = REPO_ROOT / rel
            dest = tmp / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            content = src.read_text(encoding="utf-8")
            if fill_placeholders:
                content = self._fill_placeholders(content)
            dest.write_text(content, encoding="utf-8")
        return tmp

    def _copy_repo_with_filled_placeholders(self) -> Path:
        tmp = Path(tempfile.mkdtemp(prefix="finhub-wl-repo-"))
        self.addCleanup(shutil.rmtree, tmp, True)
        for pattern in ("README*.md", "AGENTS.md", "docs/**/*.md", "skills/**/*.md", "deploy/**/*"):
            for src in REPO_ROOT.glob(pattern):
                if not src.is_file():
                    continue
                dest = tmp / src.relative_to(REPO_ROOT)
                dest.parent.mkdir(parents=True, exist_ok=True)
                try:
                    text = src.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    shutil.copy(src, dest)
                else:
                    dest.write_text(self._fill_placeholders(text), encoding="utf-8")
        return tmp

    def test_repo_passes_flag_validation_cleanly(self) -> None:
        # While release placeholders remain in docs/tarball.md or templates, the repo MUST fail
        # solely with unfilled_release_placeholder so an incomplete PR cannot be merged early.
        live_result = run_flag_validation(REPO_ROOT)
        non_placeholder = [
            i for i in live_result.issues if i.code != "unfilled_release_placeholder"
        ]
        self.assertEqual(
            non_placeholder,
            [],
            "\n".join(f"{i.file}:{i.line} [{i.code}] {i.message}" for i in non_placeholder),
        )
        self.assertEqual(
            live_result.warnings,
            [],
            "\n".join(f"{w.file}:{w.line} [{w.code}] {w.message}" for w in live_result.warnings),
        )
        tarball_text = (REPO_ROOT / "docs/tarball.md").read_text(encoding="utf-8")
        if any(token in tarball_text for token in RELEASE_PLACEHOLDERS):
            self.assertFalse(live_result.ok)
            self.assertTrue(
                any(
                    i.file == "docs/tarball.md" and i.code == "unfilled_release_placeholder"
                    for i in live_result.issues
                )
            )

        # Once placeholders are replaced with a published release, full validation passes cleanly.
        filled_repo = self._copy_repo_with_filled_placeholders()
        result = run_flag_validation(filled_repo)
        self.assertTrue(
            result.ok,
            "\n".join(f"{i.file}:{i.line} [{i.code}] {i.message}" for i in result.issues),
        )
        self.assertEqual(
            result.warnings,
            [],
            "\n".join(f"{w.file}:{w.line} [{w.code}] {w.message}" for w in result.warnings),
        )

    def test_unfilled_release_placeholders_fail_validation(self) -> None:
        issues = check_release_placeholders(
            "docs/tarball.md",
            "https://example.com/finhub-offline-<MIN_FEATURES_YAML_RELEASE>-<BUILD_SHA>.tar.gz\n",
        )
        self.assertEqual(len(issues), 2)
        self.assertTrue(all(i.code == "unfilled_release_placeholder" for i in issues))

        tmp = self._copy_deploy_tree(fill_placeholders=True)
        tarball = tmp / "docs/tarball.md"
        tarball.parent.mkdir(parents=True, exist_ok=True)
        tarball.write_text("v<MIN_FEATURES_YAML_RELEASE> <BUILD_SHA>\n", encoding="utf-8")
        result = run_flag_validation(tmp)
        self.assertFalse(result.ok)
        self.assertEqual(
            [i.code for i in result.issues],
            ["unfilled_release_placeholder", "unfilled_release_placeholder"],
        )

        # Placeholder inside deploy/features.yaml.example also fails validation.
        tarball.write_text("v1.1.38 deadbeef\n", encoding="utf-8")
        features = tmp / "deploy/features.yaml.example"
        features.write_text(
            "# Requires <MIN_FEATURES_YAML_RELEASE>\n" + features.read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        result2 = run_flag_validation(tmp)
        self.assertFalse(result2.ok)
        self.assertEqual([i.code for i in result2.issues], ["unfilled_release_placeholder"])

    def test_unquoted_yaml11_enum_fails(self) -> None:
        issues = check_yaml11_quoted_enums(
            "deploy/features.yaml.example",
            "rollout:\n  conversation_lease_mode: off\n",
        )
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].code, "yaml11_unquoted_enum")

    def test_quoted_yaml11_enum_passes(self) -> None:
        issues = check_yaml11_quoted_enums(
            "deploy/features.yaml.example",
            'rollout:\n  conversation_lease_mode: "off"\n',
        )
        self.assertEqual(issues, [])

    def test_legacy_fork_env_templates_pass_with_warnings(self) -> None:
        tmp = self._copy_deploy_tree()
        (tmp / "deploy/durable-execution.env.example").write_text(
            LEGACY_DURABLE_ENV_EXAMPLE, encoding="utf-8"
        )
        (tmp / "deploy/oauth-provider.env.example").write_text(
            LEGACY_OAUTH_ENV_EXAMPLE, encoding="utf-8"
        )
        result = run_flag_validation(tmp)
        self.assertTrue(
            result.ok,
            "\n".join(f"{i.file}:{i.line} [{i.code}] {i.message}" for i in result.issues),
        )
        warning_codes = {w.code for w in result.warnings}
        self.assertIn("dotenv_flag_default", warning_codes)
        self.assertIn("legacy_retired_flag_in_env_template", warning_codes)

    def test_documented_pins_pass_without_errors_or_warnings(self) -> None:
        tmp = self._copy_deploy_tree()
        (tmp / "deploy/durable-execution.env.example").write_text(
            "FLEET_COMPOSE_PROFILES=persona-skill,claw-fleet-manager,durable-execution\n"
            "FINCLAW_GUEST_FLAT_WORKSPACE=1\n"
            "PLATFORM_POOL_ISOLATION_READY=1\n"
            "AI_INFRA_RS_DURABILITY_D1=1\n",
            encoding="utf-8",
        )
        result = run_flag_validation(tmp)
        self.assertTrue(
            result.ok,
            "\n".join(f"{i.file}:{i.line} [{i.code}] {i.message}" for i in result.issues),
        )
        self.assertEqual(result.warnings, [])

    def test_customer_durable_execution_opt_out_passes_with_warning(self) -> None:
        tmp = self._copy_deploy_tree()
        features = tmp / "deploy/features.yaml.example"
        features.write_text(
            features.read_text(encoding="utf-8")
            .replace("    managed_admission: true", "    managed_admission: false")
            .replace("    dp_chat_start: true", "    dp_chat_start: false"),
            encoding="utf-8",
        )
        result = run_flag_validation(tmp)
        self.assertTrue(
            result.ok,
            "\n".join(f"{i.file}:{i.line} [{i.code}] {i.message}" for i in result.issues),
        )
        warn_codes = [w.code for w in result.warnings]
        self.assertEqual(warn_codes.count("custom_whitelabel_default"), 2)

    def test_helm_services_env_override_passes_and_bad_helm_values_fail(self) -> None:
        tmp = self._copy_deploy_tree()
        helm_values = tmp / "deploy/helm/values-whitelabel.yaml"
        base = helm_values.read_text(encoding="utf-8")
        helm_values.write_text(
            base
            + "\nservicesEnv:\n"
            + "  identity-service:\n"
            + '    OAUTH_PROVIDER_ENABLED: "true"\n'
            + '    CONVERSATION_LEASE_MODE: "log_only"\n',
            encoding="utf-8",
        )
        ok_result = run_flag_validation(tmp)
        self.assertTrue(
            ok_result.ok,
            "\n".join(f"{i.file}:{i.line} [{i.code}] {i.message}" for i in ok_result.issues),
        )
        self.assertEqual(ok_result.warnings, [])

        # Unquoted YAML 1.1 boolean-like enum and retired flag in Helm values still fail.
        helm_values.write_text(
            base
            + "\nservicesEnv:\n"
            + "  ag-ui-server:\n"
            + "    CONVERSATION_LEASE_MODE: off\n"
            + '    G5_HOST_TOOL_INVOCATION: "0"\n',
            encoding="utf-8",
        )
        bad_result = run_flag_validation(tmp)
        self.assertFalse(bad_result.ok)
        bad_codes = {i.code for i in bad_result.issues}
        self.assertIn("yaml11_unquoted_enum", bad_codes)
        self.assertIn("retired_flag_reference", bad_codes)

    def test_compose_empty_passthrough_passes_and_default_fails(self) -> None:
        ok_issues = check_env_hygiene_text(
            "deploy/compose/test.yml",
            "      - DURABLE_EXECUTION_MANAGED_ADMISSION=${DURABLE_EXECUTION_MANAGED_ADMISSION:-}\n",
            "compose",
        )
        self.assertEqual(ok_issues, [])

        bad_issues = check_env_hygiene_text(
            "deploy/compose/test.yml",
            "      - DURABLE_EXECUTION_MANAGED_ADMISSION=${DURABLE_EXECUTION_MANAGED_ADMISSION:-0}\n",
            "compose",
        )
        self.assertEqual(len(bad_issues), 1)
        self.assertEqual(bad_issues[0].code, "compose_flag_default")
        self.assertEqual(bad_issues[0].severity, "error")

    def test_retired_flags_rejected_in_docs(self) -> None:
        issues = check_retired_flag_references(
            "docs/capabilities.md",
            "G5_HOST_TOOL_INVOCATION=0\nWORKSPACE_WRITER_FILE_BRIDGE=0\nPROACTIVE_APPROVAL_MODE=in_session\n",
        )
        self.assertEqual(len(issues), 3)
        self.assertTrue(all(i.code == "retired_flag_reference" for i in issues))

    def test_services_yaml_boundary_enforced(self) -> None:
        tmp = self._copy_deploy_tree()
        features = tmp / "deploy/features.yaml.example"
        features.write_text(
            features.read_text(encoding="utf-8") + "\nfeatures:\n  honeytokens:\n    enabled: false\n",
            encoding="utf-8",
        )
        for use_pyyaml in (True, False):
            errors, _ = check_features_yaml_file(tmp, _use_pyyaml=use_pyyaml)
            self.assertTrue(
                any(i.code == "services_yaml_boundary" for i in errors),
                f"expected services_yaml_boundary (use_pyyaml={use_pyyaml}), got {errors}",
            )

    def test_stdlib_parser_validates_repo_without_pyyaml(self) -> None:
        filled_repo = self._copy_repo_with_filled_placeholders()
        result = run_flag_validation(filled_repo, _use_pyyaml=False)
        self.assertTrue(
            result.ok,
            "\n".join(f"{i.file}:{i.line} [{i.code}] {i.message}" for i in result.issues),
        )
        self.assertEqual(result.warnings, [])

    def test_stdlib_parser_catches_invalid_schema_values_without_pyyaml(self) -> None:
        tmp = self._copy_deploy_tree()
        features = tmp / "deploy/features.yaml.example"
        original = features.read_text(encoding="utf-8")

        # 1. Invalid bool type (string instead of bool)
        features.write_text(
            original.replace("    managed_admission: true", '    managed_admission: "true"'),
            encoding="utf-8",
        )
        errors, _ = check_features_yaml_file(tmp, _use_pyyaml=False)
        self.assertTrue(any(e.code == "invalid_value_type" for e in errors), errors)

        # 2. Invalid enum value
        features.write_text(
            original.replace('  conversation_lease_mode: "off"', '  conversation_lease_mode: "bogus"'),
            encoding="utf-8",
        )
        errors, _ = check_features_yaml_file(tmp, _use_pyyaml=False)
        self.assertTrue(any(e.code == "invalid_enum_value" for e in errors), errors)

        # 3. Unknown schema key
        features.write_text(
            original + "\noperator:\n  extra_unknown_flag: true\n",
            encoding="utf-8",
        )
        errors, _ = check_features_yaml_file(tmp, _use_pyyaml=False)
        # Duplicate top-level "operator" key triggers invalid_yaml
        self.assertTrue(any(e.code == "invalid_yaml" for e in errors), errors)

        features.write_text(
            original.replace("  redis:\n    cluster_enabled: false", "  redis:\n    cluster_enabled: false\n    unknown_key: true"),
            encoding="utf-8",
        )
        errors, _ = check_features_yaml_file(tmp, _use_pyyaml=False)
        self.assertTrue(any(e.code == "unknown_schema_key" for e in errors), errors)

        # 4. Missing schema key
        features.write_text(
            original.replace("    cluster_enabled: false\n", ""),
            encoding="utf-8",
        )
        errors, _ = check_features_yaml_file(tmp, _use_pyyaml=False)
        self.assertTrue(any(e.code == "missing_schema_key" for e in errors), errors)

        # 5. Tab indentation syntax error
        features.write_text("rollout:\n\tdurable_execution:\n\t\tmanaged_admission: true\n", encoding="utf-8")
        errors, _ = check_features_yaml_file(tmp, _use_pyyaml=False)
        self.assertTrue(any(e.code == "invalid_yaml" for e in errors), errors)

    def test_features_yaml_example_matches_finalized_defaults_and_marker(self) -> None:
        features_path = REPO_ROOT / "deploy/features.yaml.example"
        content = features_path.read_text(encoding="utf-8")
        self.assertIn("# whitelabel-defaults-applied: durable_execution", content)
        self.assertIn("    require_mcp_servers_allowlist: false", content)
        self.assertIn("    multi_tenant: false", content)


if __name__ == "__main__":
    unittest.main()
