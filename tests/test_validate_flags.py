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
    check_env_hygiene_text,
    check_retired_flag_references,
    check_yaml11_quoted_enums,
    run_flag_validation,
)


class FlagValidationTests(unittest.TestCase):
    def _copy_deploy_tree(self) -> Path:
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
            shutil.copy(src, dest)
        return tmp

    def test_repo_passes_flag_validation(self) -> None:
        result = run_flag_validation(REPO_ROOT)
        self.assertTrue(
            result.ok,
            "\n".join(f"{i.file}:{i.line} [{i.code}] {i.message}" for i in result.issues),
        )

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

    def test_non_empty_dotenv_flag_default_fails(self) -> None:
        issues = check_env_hygiene_text(
            "deploy/durable-execution.env.example",
            "DURABLE_EXECUTION_MANAGED_ADMISSION=0\nOAUTH_PROVIDER_ENABLED=false\n",
            "dotenv",
        )
        self.assertEqual(len(issues), 2)
        self.assertTrue(all(i.code == "dotenv_flag_default" for i in issues))

    def test_commented_dotenv_and_exempt_pin_pass(self) -> None:
        issues = check_env_hygiene_text(
            "deploy/durable-execution.env.example",
            "# DURABLE_EXECUTION_MANAGED_ADMISSION=0\n"
            "FLEET_COMPOSE_PROFILES=persona-skill,claw-fleet-manager,durable-execution\n"
            "FINCLAW_GUEST_FLAT_WORKSPACE=1\n",
            "dotenv",
        )
        self.assertEqual(issues, [])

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

    def test_retired_flags_rejected(self) -> None:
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
        result = run_flag_validation(tmp)
        self.assertFalse(result.ok)
        self.assertTrue(any(i.code == "services_yaml_boundary" for i in result.issues))

    def test_whitelabel_durable_default_enforced(self) -> None:
        tmp = self._copy_deploy_tree()
        features = tmp / "deploy/features.yaml.example"
        features.write_text(
            features.read_text(encoding="utf-8").replace("    managed_admission: true", "    managed_admission: false"),
            encoding="utf-8",
        )
        result = run_flag_validation(tmp)
        self.assertFalse(result.ok)
        self.assertTrue(any(i.code == "unexpected_whitelabel_default" for i in result.issues))


if __name__ == "__main__":
    unittest.main()
