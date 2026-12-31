from pathlib import Path
import gzip
import json
import shutil

import pytest

from dataset_pipeline_preview.cli import main
from dataset_pipeline_preview.pipeline import run_domain


@pytest.fixture
def project(root, tmp_path) -> Path:
    """A copy of the project folder, so output stays inside the project folder."""
    for name in ("config", "samples"):
        shutil.copytree(root / name, tmp_path / name)
    return tmp_path


@pytest.mark.parametrize("domain,expected", [("legal", 3), ("cybersecurity", 3)])
def test_run_domain_exports_manifest(project, domain, expected):
    out = project / "output"
    r = run_domain(domain, project, out)
    assert r["deduplicated"] == expected
    manifest = json.loads((out / domain / "manifest.json").read_text())
    assert manifest["total"] == expected and manifest["preview_edition"] is True
    rows = []
    for split in ("train", "val", "test"):
        with gzip.open(out / domain / f"{split}.jsonl.gz", "rt") as fh:
            rows += [json.loads(l) for l in fh]
    assert {row["domain"] for row in rows} == {domain}
    assert all("labels" in row for row in rows)


def test_only_two_domains_and_unknown_rejected(project):
    with pytest.raises(FileNotFoundError):
        run_domain("unknown", project, project / "output")
    with pytest.raises(SystemExit):
        main(["run", "--domain", "unknown"])


def test_cli_dry_run_writes_nothing(project, capsys):
    assert main(["run", "--all", "--dry-run", "--root", str(project), "--out", "output"]) == 0
    assert "(dry run)" in capsys.readouterr().out
    assert not (project / "output").exists()


# Path confinement: config, input and output paths must stay inside the project folder.

def test_input_path_cannot_escape_project(project, tmp_path_factory):
    from dataset_pipeline_preview.paths import PathEscapeError

    outside = tmp_path_factory.mktemp("outside") / "outside.jsonl"
    outside.write_text('{"id": "x", "text": "outside record"}\n')
    cfg_path = project / "config" / "legal.json"
    cfg = json.loads(cfg_path.read_text())
    for bad in (str(outside), "../outside/outside.jsonl", "samples/../../outside.jsonl"):
        cfg["input"] = bad
        cfg_path.write_text(json.dumps(cfg))
        with pytest.raises(PathEscapeError):
            run_domain("legal", project, project / "output")
    assert not (project / "output").exists()


def test_input_symlink_cannot_escape_project(project, tmp_path_factory):
    from dataset_pipeline_preview.paths import PathEscapeError

    outside = tmp_path_factory.mktemp("outside") / "outside.jsonl"
    outside.write_text('{"id": "x", "text": "outside record"}\n')
    link = project / "samples" / "link.jsonl"
    link.symlink_to(outside)
    cfg_path = project / "config" / "legal.json"
    cfg = json.loads(cfg_path.read_text())
    cfg["input"] = "samples/link.jsonl"
    cfg_path.write_text(json.dumps(cfg))
    with pytest.raises(PathEscapeError):
        run_domain("legal", project, project / "output")


def test_config_domain_must_match(project):
    cfg_path = project / "config" / "legal.json"
    cfg = json.loads(cfg_path.read_text())
    cfg["domain"] = "../escaped"
    cfg_path.write_text(json.dumps(cfg))
    with pytest.raises(ValueError):
        run_domain("legal", project, project / "output")
    assert not (project.parent / "escaped").exists()


def test_output_path_cannot_escape_project(project, tmp_path_factory, capsys):
    from dataset_pipeline_preview.paths import PathEscapeError

    outside = tmp_path_factory.mktemp("outside")
    for bad in (str(outside), "../outside-output"):
        with pytest.raises(PathEscapeError):
            run_domain("legal", project, Path(bad))
        rc = main(["run", "--domain", "legal", "--root", str(project), "--out", bad])
        assert rc == 1
        assert "must stay inside the project folder" in capsys.readouterr().err
    assert not any(outside.iterdir())
    assert not (project.parent / "outside-output").exists()


def test_output_inside_project_is_allowed(project):
    r = run_domain("legal", project, project / "build" / "datasets")
    assert r["split"]["train"] == 3
    assert (project / "build" / "datasets" / "legal" / "manifest.json").exists()
