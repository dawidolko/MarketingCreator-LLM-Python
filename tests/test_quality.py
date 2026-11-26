"""
The automatic checks: length limits per format, the keyword by word stems, forbidden phrases, language and hashtags.
"""

from marketer.quality import detect_language, keyword_present, run_checks
from marketer.schema import Draft


def names_failed(checks):
    return {check.name for check in checks if not check.passed}


def test_keyword_is_found_in_another_grammatical_form():
    assert keyword_present("Spróbuj naszego kubka termicznego!", "kubek termiczny")
    assert not keyword_present("Nowy plecak na każdy dzień", "kubek termiczny")


def test_language_detection_tells_polish_from_english():
    assert detect_language("Twój kubek utrzyma ciepło przez cały dzień w pracy") == "pl"
    assert detect_language("Your mug keeps the coffee hot for the whole day") == "en"


def test_a_good_description_passes_every_check(product, settings):
    text = (
        "Kubek termiczny Polarny ze stali nierdzewnej utrzymuje ciepło napoju aż do ośmiu godzin, więc poranna kawa "
        "jest gorąca także po długiej drodze do pracy. Szczelna pokrywka chroni przed rozlaniem, a smukły kształt "
        "pasuje do uchwytu w samochodzie. To prosty sposób na ciepły napój dla każdego kierowcy."
    )
    checks = run_checks(product, "description", "pl", Draft(text=text), settings.limits, settings.forbidden_words)
    assert names_failed(checks) == set()


def test_too_long_headline_forbidden_phrase_and_wrong_language_fail(product, settings):
    text = "The best in the world travel mug that keeps your coffee hot for the whole long working day"
    checks = run_checks(product, "headline", "pl", Draft(text=text), settings.limits, settings.forbidden_words)
    assert {"length", "forbidden", "language", "keyword"} <= names_failed(checks)


def test_post_needs_hashtags_within_limits(product, settings):
    text = " ".join(["Kubek termiczny na drogę do pracy i z powrotem."] * 5)
    checks = run_checks(product, "post", "pl", Draft(text=text, hashtags=["#kawa"]), settings.limits, [])
    assert "hashtags" in names_failed(checks)
