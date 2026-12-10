from collections import Counter

import pytest
from engine_ingest.registry import Company, RegistryError, load_registry

VALID = """
[[company]]
source = "greenhouse"
slug = "acme"
name = "Acme"
"""

SEED = [
    ("greenhouse", "anthropic", "Anthropic"),
    ("greenhouse", "databricks", "Databricks"),
    ("greenhouse", "scaleai", "Scale AI"),
    ("greenhouse", "gitlab", "GitLab"),
    ("greenhouse", "vercel", "Vercel"),
    ("greenhouse", "monzo", "Monzo"),
    ("greenhouse", "stripe", "Stripe"),
    ("greenhouse", "datadog", "Datadog"),
    ("ashby", "openai", "OpenAI"),
    ("ashby", "cohere", "Cohere"),
    ("ashby", "langchain", "LangChain"),
    ("ashby", "supabase", "Supabase"),
    ("ashby", "n8n", "n8n"),
    ("ashby", "elevenlabs", "ElevenLabs"),
    ("ashby", "ramp", "Ramp"),
    ("ashby", "notion", "Notion"),
    ("lever", "palantir", "Palantir"),
]


def write(tmp_path, text):
    path = tmp_path / "registry.toml"
    path.write_text(text, encoding="utf-8")
    return path


def test_valid_file_loads(tmp_path):
    assert load_registry(write(tmp_path, VALID)) == [Company("greenhouse", "acme", "Acme")]


def test_packaged_registry_has_the_seed_companies():
    companies = load_registry()
    assert len(companies) == 17
    assert Counter(c.source for c in companies) == {"greenhouse": 8, "ashby": 8, "lever": 1}
    assert [(c.source, c.slug, c.name) for c in companies] == SEED


def test_company_is_frozen():
    company = Company("greenhouse", "acme", "Acme")
    with pytest.raises(AttributeError):
        company.slug = "other"


def test_registry_error_is_a_value_error():
    assert issubclass(RegistryError, ValueError)


@pytest.mark.parametrize(
    ("case", "text"),
    [
        ("unknown source", VALID.replace('"greenhouse"', '"workday"')),
        ("bad slug", VALID.replace('"acme"', '"-acme"')),
        ("slug with a slash", VALID.replace('"acme"', '"acme/x"')),
        ("slug with a trailing newline", VALID.replace('"acme"', '"acme\\n"')),
        ("empty name", VALID.replace('"Acme"', '""')),
        ("blank name", VALID.replace('"Acme"', '"   "')),
        ("duplicate source and slug", VALID + VALID.replace('"Acme"', '"Acme 2"')),
        ("missing key", VALID.replace('name = "Acme"\n', "")),
        ("unknown key", VALID + 'url = "https://example.com"\n'),
    ],
)
def test_invalid_registry_raises(tmp_path, case, text):
    with pytest.raises(RegistryError):
        load_registry(write(tmp_path, text))


def test_same_slug_in_another_source_is_allowed(tmp_path):
    text = VALID + VALID.replace('"greenhouse"', '"lever"')
    assert len(load_registry(write(tmp_path, text))) == 2
