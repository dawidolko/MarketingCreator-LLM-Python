"""
Files and tables: reading products, the batch table, the catalogue, the report, the chart, campaign ranking, image
descriptions turned into products and the style metrics.
"""

import json

import pandas as pd

from marketer.batch import COLUMNS, run_batch
from marketer.campaign import run_campaign
from marketer.metrics import style, summary
from marketer.products import read_products
from marketer.report import build_report, catalogue, save_outputs
from marketer.vision import from_image
from tests.conftest import answer

TEXT = "Kubek termiczny Polarny trzyma ciepło przez osiem godzin w drodze do pracy"


def test_read_products_splits_features_and_numbers_rows(tmp_path):
    source = tmp_path / "p.csv"
    source.write_text("name,features,lang\nKubek,stal;pokrywka,pl\nMug,steel,en\n", encoding="utf-8")
    products = read_products(source)
    assert [p.id for p in products] == ["1", "2"]
    assert products[0].features == ["stal", "pokrywka"]


def test_batch_writes_one_row_per_product_and_format(fake_llm, product, tmp_path):
    llm = fake_llm(answer(TEXT), answer("Ciepło w drodze"))
    table, results = run_batch(llm, [product], ["headline", "slogan"])
    assert list(table.columns) == COLUMNS and len(table) == 2
    paths = save_outputs(table, tmp_path, "p.csv", "qwen")
    assert paths["chart"].read_text().lstrip().startswith("<?xml")
    assert "## Kubek termiczny Polarny" in paths["catalogue"].read_text()


def test_report_counts_pass_rates_and_failed_checks():
    table = pd.DataFrame(
        [
            {
                "product": "A",
                "format": "slogan",
                "text": "x",
                "hashtags": "",
                "passed": True,
                "failed_checks": "",
                "latency_s": 1.0,
            },
            {
                "product": "A",
                "format": "post",
                "text": "y",
                "hashtags": "#a",
                "passed": False,
                "failed_checks": "length;hashtags",
                "latency_s": 3.0,
            },
        ]
    )
    report = build_report(table, "p.csv", "qwen")
    assert "Passed checks: 1 (50%)" in report and "length" in report and "2.00 s" in report
    assert "_(check: length;hashtags)_" in catalogue(table)


def test_campaign_ranks_passing_variants_first(fake_llm, product):
    llm = fake_llm(answer("x"), answer("Ciepło na drogę do pracy"))
    table, _ = run_campaign(llm, product, "slogan", voices=("formal",), temperatures=(0.4, 1.0))
    assert table.iloc[0]["passed"] and not table.iloc[1]["passed"]


def test_image_description_becomes_a_product(fake_llm):
    seen = {"name": "kubek", "category": "kuchnia", "colours": ["niebieski"], "features": ["uchwyt"], "use": "kawa"}
    llm = fake_llm(json.dumps(seen), answer("Niebieski kubek z uchwytem do kawy na każdy poranek w domu i biurze"))
    found, result = from_image(llm, b"png", "headline", "casual", "pl")
    assert found.name == "kubek"
    assert "niebieski" in llm.calls[1]["messages"][1]["content"]
    assert "gemma3" in result.model


def test_style_metrics_and_summary():
    measured = style("Super kubek na drogę! Super kubek na drogę! Naprawdę!")
    assert measured["exclamations"] == 3 and measured["repeated_triples"] >= 1
    assert summary(["a b", "a b", "c d"])["distinct_outputs"] == 2
