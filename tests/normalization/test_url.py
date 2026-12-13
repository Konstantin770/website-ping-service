import pytest

from app.normalization.url import normalize_url, InvalidURLError


@pytest.mark.parametrize(
    "original, expected",
    [
        ("Example.com", "https://example.com"),
        ("https://example.com/", "https://example.com"),
        ("example.com:443", "https://example.com"),
        ("  example.com  ", "https://example.com"),
        ("HTTPS://EXAMPLE.COM", "https://example.com"),
        ("http://example.com:80/", "http://example.com"),
        ("https://example.com:443/", "https://example.com"),
        ("example.com#test", "https://example.com"),
        ("пример.рф", "https://xn--e1afmkfd.xn--p1ai"),
        ("example.com:8080", "https://example.com:8080"),
        ("example.com/path/", "https://example.com/path"),
        ("example.com?x=1", "https://example.com?x=1"),
        ("http://example.com", "http://example.com"),
        ("https://example.com:80", "https://example.com:80"),
        ("https://example.com.", "https://example.com"),
    ]
)
def test_normalize_valid_url(original, expected):
    assert normalize_url(original) == expected


@pytest.mark.parametrize(
    "original",
    [
        "",
        "   ",
        "ftp://example.com",
        "localhost",
        "http://localhost:8000",
        "127.0.0.1",
        "192.168.1.1",
        "10.0.0.1",
        "172.16.0.1",
        "169.254.169.254",
        "0.0.0.0",
        "https://[::1]",
        "https://[fc00::1]",
        "example.com:99999",
        "not a website",
        "https://",
        "https://user:password@example.com",
        "https://-example.com",
        "https://example..com",
        "127.1",
    ]
)
def test_normalize_invalid_url(original):
    with pytest.raises(InvalidURLError):
        normalize_url(original)


def test_same_website():
    addresses = [
        "Example.com",
        "https://example.com/",
        "example.com:443",
        "HTTPS://EXAMPLE.COM#test",
    ]

    normalized = {
        normalize_url(address)
        for address in addresses
    }

    assert len(normalized) == 1
