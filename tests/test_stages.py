from dataset_pipeline_preview.clean import clean, normalize_text
from dataset_pipeline_preview.dedupe import dedupe
from dataset_pipeline_preview.export import assign_split
from dataset_pipeline_preview.label import label_all


def test_normalize_strips_html_and_whitespace():
    assert normalize_text("<p>Hello&amp;  <b>world</b></p>") == "Hello& world"


def test_clean_filters_short_records():
    out = list(clean([{"text": "short"}, {"text": "x" * 50}], {"cleaning": {"min_chars": 40}}))
    assert len(out) == 1


def test_exact_dedupe_ignores_case_and_spacing():
    recs = [{"text": "Same  Text here"}, {"text": "same text HERE"}, {"text": "different"}]
    assert len(list(dedupe(recs))) == 2


def test_split_is_deterministic():
    ratios = {"train": 0.8, "val": 0.1, "test": 0.1}
    assert all(assign_split("ID-1", ratios) == assign_split("ID-1", ratios) for _ in range(3))


def test_placeholder_labels_use_schema_fields():
    rec = next(label_all([{"id": "a", "text": "t"}], {"labels": {"fields": ["severity"]}}))
    assert rec["labels"]["severity"] == "placeholder" and rec["labels"]["confidence"] == 0.0
