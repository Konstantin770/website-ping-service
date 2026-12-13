import socket
import http.client

import pytest

from unittest.mock import Mock

from app.monitoring import checker


@pytest.mark.parametrize(
    "code, expected",
    [
        (200, "up"),
        (302, "up"),
        (404, "down"),
        (503, "down"),
    ],
)
def test_http_status(monkeypatch, code, expected):
    resolve = Mock(return_value=object())
    request = Mock(return_value=code)

    monkeypatch.setattr(
        checker, "resolve_address", resolve
    )

    monkeypatch.setattr(
        checker, "request_status", request
    )

    result = checker.check_site(
        "https://example.com",
        5,
        "WebsitePingService/1.0",
    )

    assert result == expected

    resolve.assert_called_once_with(
        "example.com", 443
    )

    request.assert_called_once()


@pytest.mark.parametrize(
    "error",
    [
        socket.timeout(),
        OSError("Connection failed"),
        http.client.HTTPException(),
    ],
)
def test_network_error(monkeypatch, error):
    monkeypatch.setattr(
        checker,
        "resolve_address",
        Mock(return_value=object()),
    )

    monkeypatch.setattr(
        checker,
        "request_status",
        Mock(side_effect=error),
    )

    assert checker.check_site(
        "https://example.com",
        5,
        "TestAgent",
    ) == "down"


@pytest.mark.parametrize(
    "address",
    [
        "127.0.0.1",
        "192.168.1.1",
        "10.0.0.1",
    ],
)
def test_private_address_blocked(monkeypatch, address):
    monkeypatch.setattr(
        checker.socket,
        "getaddrinfo",
        Mock(return_value=[
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                socket.IPPROTO_TCP,
                "",
                (address, 443),
            )
        ]),
    )

    request = Mock()

    monkeypatch.setattr(
        checker, "request_status", request
    )

    assert checker.check_site(
        "https://example.com",
        5,
        "TestAgent",
    ) == "down"

    request.assert_not_called()
