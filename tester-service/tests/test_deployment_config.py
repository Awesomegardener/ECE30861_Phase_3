"""The reviewed grading profile must actually select the instrumented entrypoint."""

import json
import runpy
import shlex
from pathlib import Path

import pytest
from autograder.config import TEAM2, TEAM6, HarnessError, Settings

ROOT = Path(__file__).resolve().parents[2]
render = runpy.run_path(str(ROOT / "scripts/prepare_grading_deployment.py"))["commands"]


def test_candidate_commands_preserve_secrets_and_select_deployable_coverage():
    config = json.loads((ROOT / "deploy/grading-config.json").read_text())
    commands = render(config, "sha256:" + "a" * 64, "sha256:" + "b" * 64)
    for role, command in commands.items():
        args = shlex.split(command)
        assert "--no-traffic" in args and "--max=1" in args and "--max-instances=1" in args
        assert "--memory=1Gi" in args
        # The tester's request must outlive its 30-minute suite limit.
        assert ("--timeout=1900" if role == "tester" else "--timeout=900") in args
        assert args.count(next(a for a in args if a.startswith("--timeout="))) == 1
        assert not any(
            flag.startswith(
                ("--set-secrets", "--clear-secrets", "--env-vars-file", "--set-env-vars")
            )
            for flag in args
        )
        assert not any("AUTOGRADER_COVERAGE_TOKEN" in flag for flag in args)
        env = config[role]["environment"]
        updates = next(arg for arg in args if arg.startswith("--update-env-vars="))
        _, delimiter, entries = updates.removeprefix("--update-env-vars=").split("^", 2)
        assert dict(entry.split("=", 1) for entry in entries.split(delimiter)) == env
        if role == "system":
            assert env["AUTOGRADER_COVERAGE_ENABLED"] == "true"
        else:
            assert env["AUTOGRADER_SETUP_TIMEOUT_SECONDS"] == "60"
        assert int(config[role]["concurrency"]) >= 2
    assert "--args=-m,autograder.grading_server" in shlex.split(commands["system"])
    assert "cra-api-grading@sha256:" in commands["system"]
    assert "DATABASE_URL" not in config["tester"]["environment"]
    assert config["system"]["environment"]["AUTOGRADER_RESET_DATABASE"] == "cra_grading"


def test_grading_tester_authorizes_the_registered_peer_system(monkeypatch):
    config = json.loads((ROOT / "deploy/grading-config.json").read_text())
    for key, value in config["tester"]["environment"].items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("AUTOGRADER_DATABASE_URL", "unused")
    tester = Settings.environment("tester")
    assert tester.authorize() == TEAM2
    assert tester.authorize("http://136.116.160.182:8080") == TEAM6
    with pytest.raises(HarnessError) as error:
        tester.authorize("http://136.116.160.182:8081")
    assert error.value.status == 400


@pytest.mark.parametrize("digest", ["latest", "sha256:placeholder", "sha256:" + "a" * 63])
def test_missing_actual_build_digest_cannot_generate_deployment_command(digest):
    config = json.loads((ROOT / "deploy/grading-config.json").read_text())
    with pytest.raises(ValueError):
        render(config, digest, "sha256:" + "b" * 64)
