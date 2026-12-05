"""The offline kit: checksums, the smoke test, and the manifest fields install.sh reads. The full kit (download,
install with the network cut off) runs in CI's offline job; see .github/workflows/test.yml."""
import json
import subprocess

from conftest import ROOT

from schemantic import offline


def test_verify_names_a_changed_and_a_missing_file(tmp_path):
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.txt").write_text("b", encoding="utf-8")
    offline.write_sums(tmp_path)
    assert offline.verify(tmp_path)["ok"]
    (tmp_path / "a.txt").write_text("changed", encoding="utf-8")
    (tmp_path / "sub" / "b.txt").unlink()
    (tmp_path / "new.txt").write_text("new", encoding="utf-8")
    report = offline.verify(tmp_path)
    assert not report["ok"]
    assert (report["changed"], report["missing"], report["extra"]) == (["a.txt"], ["sub/b.txt"], ["new.txt"])


def test_verify_refuses_a_folder_that_is_not_a_kit(tmp_path):
    assert not offline.verify(tmp_path)["ok"]


def test_smoke_reproduces_its_digest_and_refuses_another():
    first = offline.smoke()
    assert first["ok"] and first["errors"] == [] and first["parity"]["pixels"] == 0
    assert offline.smoke(first["digest"])["ok"]
    wrong = offline.smoke("0" * 64)
    assert not wrong["ok"] and "differently" in wrong["problem"]


def test_install_script_reads_the_manifest_it_is_shipped_with(tmp_path):
    """install.sh reads two fields with sed; the manifest is written by json.dumps(indent=2)."""
    manifest = {"schemantic": "0", "python": "3.12", "smoke_digest": "abc123", "wheels": [{"python": "nested"}]}
    (tmp_path / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    field = offline.INSTALL.split("field() { ")[1].split("; }")[0]
    out = subprocess.run(["sh", "-c", f'KIT="{tmp_path}"; {field.replace("$1", "python")}; '
                                      f'{field.replace("$1", "smoke_digest")}'], capture_output=True, text=True)
    assert out.stdout.split() == ["3.12", "abc123"]


def test_kit_ships_what_the_runtime_reads():
    """Every path under the repository that the package reads (`ROOT / "..."`) is in the kit, except the gallery,
    which only `schemantic gallery` writes in a checkout."""
    import re
    read = {"/".join(re.findall(r'"([^"]+)"', m)) for f in (ROOT / "schemantic").glob("*.py")
            for m in re.findall(r'ROOT / "[^"]+"(?: / "[^"]+")?', f.read_text(encoding="utf-8"))}
    shipped = lambda path: any(path == n or path.startswith(n + "/") for n in offline.RUNTIME)  # noqa: E731
    assert {p for p in read if not shipped(p)} == {"assets/gallery"}


def test_doctor_and_smoke_run_from_an_installed_package(tmp_path):
    """A wheel puts only the package in site-packages: no requirements.txt and no examples beside it."""
    import shutil
    import subprocess
    import sys
    site = tmp_path / "site"
    shutil.copytree(ROOT / "schemantic", site / "schemantic", ignore=shutil.ignore_patterns("__pycache__"))
    run = lambda *args: subprocess.run([sys.executable, *args], cwd=site, capture_output=True, text=True, timeout=300)  # noqa: E731
    assert run("-c", "import schemantic.config as c; print(c.ROOT)").stdout.strip() == str(site)
    doctor = json.loads(run("-m", "schemantic", "doctor", "--no-install").stdout)
    assert doctor["ok"], doctor
    smoke = json.loads(run("-m", "schemantic", "smoke").stdout)
    assert smoke["ok"], smoke


def test_the_smoke_spec_is_the_example():
    assert (ROOT / "schemantic" / "smoke" / "orderplatform-toegang.yaml").read_bytes() == \
        (ROOT / "examples" / "orderplatform-toegang.yaml").read_bytes()


def fake_kit(tmp_path, **manifest):
    """A kit with just what install.sh reads before it installs: the manifest, the script and the checksums."""
    import sys
    import sysconfig
    kit = tmp_path / "kit"
    kit.mkdir(parents=True)
    fields = {"python": f"{sys.version_info[0]}.{sys.version_info[1]}", "platform": sysconfig.get_platform(), "smoke_digest": "x", **manifest}
    (kit / "manifest.json").write_text(json.dumps(fields, indent=2) + "\n", encoding="utf-8")
    (kit / "install.sh").write_text(offline.INSTALL, encoding="utf-8")
    offline.write_sums(kit)
    home = tmp_path / "home"
    for old in ("venv", "browsers"):
        (home / old).mkdir(parents=True)
        (home / old / "keep").write_text("the working install", encoding="utf-8")
    return kit, home


def install(kit, home, python):
    import os
    env = {**os.environ, "SCHEMANTIC_HOME": str(home), "PYTHON": str(python)}
    return subprocess.run(["sh", str(kit / "install.sh")], capture_output=True, text=True, env=env, timeout=120)


def test_a_failed_install_leaves_the_previous_one_in_place(tmp_path):
    import sys
    kit, home = fake_kit(tmp_path)
    no_venv = tmp_path / "python-without-venv"  # a Debian python3 without python3-venv
    no_venv.write_text(f'#!/bin/sh\n[ "$1 $2" = "-m venv" ] && {{ echo "ensurepip is not available" >&2; exit 1; }}\n'
                       f'exec "{sys.executable}" "$@"\n', encoding="utf-8")
    no_venv.chmod(0o755)
    run = install(kit, home, no_venv)
    assert run.returncode != 0 and "back in place" in run.stderr, run.stderr
    assert (home / "venv" / "keep").exists() and (home / "browsers" / "keep").exists()
    assert not (home / "venv.old").exists()


def test_install_refuses_an_added_file_or_another_platform_before_touching_anything(tmp_path):
    import sys
    kit, home = fake_kit(tmp_path / "added")
    (kit / "json.py").write_text("print('UNLISTED CODE RAN')\n", encoding="utf-8")
    run = install(kit, home, sys.executable)
    assert run.returncode != 0 and "json.py" in run.stderr and "UNLISTED" not in run.stdout + run.stderr
    assert (home / "venv" / "keep").exists()
    kit, home = fake_kit(tmp_path / "elsewhere", platform="plan9-sparc")
    run = install(kit, home, sys.executable)
    assert run.returncode != 0 and "built for plan9-sparc" in run.stderr and (home / "venv" / "keep").exists()


def test_verify_fails_on_an_unlisted_file(tmp_path):
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    offline.write_sums(tmp_path)
    (tmp_path / "json.py").write_text("x = 1\n", encoding="utf-8")
    report = offline.verify(tmp_path)
    assert not report["ok"] and report["extra"] == ["json.py"]
