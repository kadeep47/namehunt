"""Tests for the normalizer module."""

from normalizer import normalize, generate_domains


class TestNormalize:
    """Tests for the normalize function."""

    def test_lowercase(self):
        assert normalize("VectorFlow") == "vectorflow"

    def test_remove_spaces(self):
        assert normalize("My Startup") == "mystartup"

    def test_remove_symbols(self):
        assert normalize("AI.Tool!") == "aitool"

    def test_remove_mixed_symbols(self):
        assert normalize("Hello-World_2024 #AI") == "helloworld2024ai"

    def test_empty_string(self):
        assert normalize("") == ""

    def test_already_clean(self):
        assert normalize("foobar") == "foobar"

    def test_numbers_preserved(self):
        assert normalize("Startup123") == "startup123"

    def test_unicode_stripped(self):
        assert normalize("café") == "caf"


class TestGenerateDomains:
    """Tests for the generate_domains function."""

    def test_count(self):
        domains = generate_domains("xyz")
        assert len(domains) == 2

    def test_format(self):
        domains = generate_domains("abc")
        assert "abc.com" in domains
        assert "abc.ai" in domains

    def test_empty_input(self):
        assert generate_domains("") == []

    def test_order(self):
        domains = generate_domains("test")
        assert domains[0] == "test.com"
        assert domains[1] == "test.ai"

    def test_long_name(self):
        domains = generate_domains("superlongstartupname")
        assert domains == ["superlongstartupname.com", "superlongstartupname.ai"]
