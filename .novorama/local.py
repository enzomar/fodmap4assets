"""Local-only Novorama adapter. No credentials, publish or deploy operations."""
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]
TASKS = {'test-assets-local': [['python3', '.novorama/validate_assets.py']]}
USE_MISE = False


def main():
    target = sys.argv[1]
    commands = TASKS[target]
    rc = 0
    try:
        env = dict(os.environ)
        if USE_MISE:
            # Trust only the checkout-local configuration created for this adapter.
            env["MISE_TRUSTED_CONFIG_PATHS"] = str(ROOT)
            subprocess.run(["mise", "install"], cwd=ROOT, env=env, check=True)
        for command in commands:
            subprocess.run((["mise", "exec", "--"] if USE_MISE else []) + command,
                           cwd=ROOT, env=env, check=True)
    except (OSError, subprocess.CalledProcessError) as exc:
        rc = getattr(exc, "returncode", 1) or 1
    warnings = []
    if rc == 0:
        from validate_assets import inspect_assets
        mismatched = inspect_assets(ROOT)
        if mismatched:
            warnings.append(f"{mismatched} JPEG extensions contain PNG or WebP data")
    report = {"execution_id": str(uuid.uuid4()), "action": target.split("-")[0],
              "status": ("SUCCESS_WITH_WARNINGS" if warnings else "SUCCESS") if rc == 0 else "FAILED", "exit_code": rc,
              "warnings": warnings, "errors": [] if rc == 0 else ["Local command failed; inspect log"],
              "target": target, "scope": "local-only"}
    if path := os.environ.get("NOVORAMA_REPORT_JSON"):
        Path(path).write_text(json.dumps(report), encoding="utf-8")
    print(json.dumps(report), flush=True)
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
