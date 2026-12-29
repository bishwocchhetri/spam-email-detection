"""Unit tests for text preprocessing utilities."""

from src.preprocessing import clean_corpus, clean_text, tokenize


def test_clean_text_lowercases_and_strips_punctuation():
    result = clean_text("FREE Money! Claim NOW!!!")
    assert result == "free money claim now"


def test_clean_text_removes_html_tags_and_decodes_entities():
    raw = "<html><body><h1>WINNER&nbsp;ALERT</h1><p>Claim &amp; get paid</p></body></html>"
    cleaned = clean_text(raw)
    assert "<" not in cleaned and ">" not in cleaned
    assert "winner" in cleaned and "alert" in cleaned
    assert "claim" in cleaned and "get paid" in cleaned


def test_clean_text_replaces_urls_emails_and_phones():
    cleaned = clean_text(
        "Visit https://example.com/path?id=1 or email scammer@fake.com or call +1-800-555-0199"
    )
    assert "urltoken" in cleaned
    assert "emailtoken" in cleaned
    assert "phonetoken" in cleaned
    assert "scammer" not in cleaned
    assert "example" not in cleaned


def test_clean_text_replaces_currency_symbols():
    cleaned = clean_text("Win $1,000,000 or €500 today")
    assert "moneytoken" in cleaned
    assert "$" not in cleaned and "€" not in cleaned


def test_clean_text_collapses_whitespace():
    cleaned = clean_text("  Hello\n\n\t world   \r\n this   is   a   test  ")
    assert cleaned == "hello world this is a test"


def test_clean_text_handles_empty_and_none():
    assert clean_text(None) == ""
    assert clean_text("") == ""
    assert clean_text("   \n\t  ") == ""


def test_tokenize_returns_tokens():
    tokens = tokenize("Free prize, click here!")
    assert tokens == ["free", "prize", "click", "here"]


def test_clean_corpus_processes_iterable():
    result = clean_corpus(["Hello World", "FREE CASH"])
    assert result == ["hello world", "free cash"]
