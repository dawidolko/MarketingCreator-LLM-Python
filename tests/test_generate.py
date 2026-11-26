"""
Generating one piece of copy: the schema sent to Ollama, the retry after invalid JSON, the error after two failures,
hashtags moved out of a post, options merged with the config and a None option dropped.
"""

from marketer.generate import generate
from marketer.schema import Draft, draft_schema, move_hashtags
from tests.conftest import answer


def test_schema_has_hashtags_only_for_posts():
    assert "hashtags" not in draft_schema(False)["properties"]
    assert draft_schema(True)["required"] == ["text", "hashtags"]


def test_trailing_hashtags_are_tidied_and_moved_out_of_the_text():
    draft = move_hashtags(Draft(text="Ciepła kawa w drodze #kawa #Kawa #rano;", hashtags=["poranek"]))
    assert draft.text == "Ciepła kawa w drodze"
    assert draft.hashtags == ["#poranek", "#kawa", "#rano"]


def test_a_messy_hashtag_tail_after_the_last_sentence_is_cut_off():
    draft = move_hashtags(Draft(text="Kup teraz! 📻 #kawa #dobraKawa #aktywnas redukcja szumów"))
    assert draft.text == "Kup teraz! 📻"
    assert draft.hashtags == ["#kawa", "#dobraKawa", "#aktywnas"]


def test_punctuation_glued_to_the_last_hashtag_does_not_keep_the_tail():
    draft = move_hashtags(Draft(text="Pojedź do pracy z kawą 😊 #kubek #dojazd #gotowe;!"))
    assert draft.text == "Pojedź do pracy z kawą 😊"
    assert draft.hashtags == ["#kubek", "#dojazd", "#gotowe"]


def test_a_hashtag_inside_a_sentence_stays_in_the_text():
    draft = move_hashtags(Draft(text="Nasze #EchoAir to hit. Kup teraz! #muzyka"))
    assert draft.text == "Nasze #EchoAir to hit. Kup teraz!"
    assert draft.hashtags == ["#muzyka"]


def test_generate_retries_once_after_invalid_json(fake_llm, product):
    llm = fake_llm("not json", answer("Kubek termiczny, który grzeje cały dzień"))
    result = generate(llm, product, "headline", "formal")
    assert result.text.startswith("Kubek termiczny")
    assert len(llm.calls) == 2
    assert result.error is None
    assert llm.calls[1]["options"]["seed"] == llm.calls[0]["options"]["seed"] + 1


def test_two_failures_give_an_error_instead_of_raising(fake_llm, product):
    result = generate(fake_llm("{", "{}"), product, "slogan")
    assert result.error and not result.passed
    assert result.text == ""


def test_options_are_merged_and_none_drops_the_seed(fake_llm, product, settings):
    llm = fake_llm(answer("Ciepło na każdą drogę"))
    generate(llm, product, "slogan", options={"temperature": 1.2, "seed": None})
    sent = llm.calls[0]["options"]
    assert sent["temperature"] == 1.2 and "seed" not in sent
    assert sent["top_k"] == settings.generation["top_k"]


def test_the_prompt_carries_voice_language_keyword_and_forbidden_words(fake_llm, product):
    llm = fake_llm(answer("Text"))
    generate(llm, product, "post", "playful", "en")
    system, user = (message["content"] for message in llm.calls[0]["messages"])
    assert "best in the world" in system
    assert "playful" in user and "English" in user and "kubek termiczny" in user


def test_an_unreadable_answer_counts_as_a_failed_check(fake_llm, product):
    result = generate(fake_llm("{", "{}"), product, "post")
    assert result.row()["failed_checks"] == "answer"
