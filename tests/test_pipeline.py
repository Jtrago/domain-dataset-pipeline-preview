import gzip
import json

import pytest

from dataset_pipeline_preview.cli import main
from dataset_pipeline_preview.pipeline import run_domain


@pytest.mark.parametrize("domain,expected", [("legal", 3), ("cybersecurity", 3)])
def test_run_domain_exports_manifest(root, tmp_path, domain, expected):
    r = run_domain(domain, root, tmp_path)
    assert r["deduplicated"] == expected
    manifest = json.loads((tmp_path / domain / "manifest.json").read_text())
    assert manifest["total"] == expected and manifest["preview_edition"] is True
    rows = []
    for split in ("train", "val", "test"):
        with gzip.open(tmp_path / domain / f"{split}.jsonl.gz", "rt") as fh:
            rows += [json.loads(l) for l in fh]
    assert {row["domain"] for row in rows} == {domain}
    assert all("labels" in row for row in rows)


def test_only_two_domains_and_unknown_rejected(root, tmp_path):
    with pytest.raises(FileNotFoundError):
        run_domain("unknown", root, tmp_path)
    with pytest.raises(SystemExit):
        main(["run", "--domain", "unknown"])


def test_cli_dry_run_writes_nothing(root, tmp_path, capsys):
    assert main(["run", "--all", "--dry-run", "--root", str(root), "--out", str(tmp_path)]) == 0
    assert "(dry run)" in capsys.readouterr().out
    assert not any(tmp_path.iterdir())
