import http.client
import ipaddress
import socket
import ssl

from urllib.parse import urlsplit, quote

from app.normalization.url import normalize_url


def is_public_address(value):
    address = ipaddress.ip_address(value)

    mapped = getattr(address, "ipv4_mapped", None)
    address = mapped or address

    return (
        address.is_global
        and not address.is_multicast
        and not address.is_reserved
        and not getattr(address, "is_site_local", False)
    )


def resolve_address(host, port):
    records = socket.getaddrinfo(
        host,
        port,
        type=socket.SOCK_STREAM,
        proto=socket.IPPROTO_TCP,
    )

    if not records:
        raise ValueError("IP address not found")

    for record in records:
        if not is_public_address(record[4][0]):
            raise ValueError("Non-public address is forbidden")

    return next(
        (record for record in records
         if record[0] == socket.AF_INET),
        records[0],
    )


def request_status(parsed, record, timeout, user_agent):
    host = parsed.hostname
    port = parsed.port or (
        443 if parsed.scheme == "https" else 80
    )

    family, socktype, proto, _, sockaddr = record

    path = quote(
        parsed.path or "/",
        safe="/%:@!$&'()*+,;=-._~",
    )

    if parsed.query:
        path += "?" + quote(
            parsed.query,
            safe="/?%:@!$&'()*+,;=-._~",
        )

    if parsed.scheme == "https":
        context = ssl.create_default_context()

        connection = http.client.HTTPSConnection(
            host,
            port,
            timeout=timeout,
            context=context,
        )
    else:
        connection = http.client.HTTPConnection(
            host,
            port,
            timeout=timeout,
        )

    connection.auto_open = 0

    try:
        with socket.socket(family, socktype, proto) as sock:
            sock.settimeout(timeout)
            sock.connect(sockaddr)

            if parsed.scheme == "https":
                connection.sock = context.wrap_socket(
                    sock,
                    server_hostname=host,
                )
            else:
                connection.sock = sock

            connection.request(
                "GET",
                path,
                headers={"User-Agent": user_agent},
            )

            with connection.getresponse() as response:
                return response.status

    finally:
        connection.close()


def check_site(url, timeout, user_agent):
    try:
        parsed = urlsplit(normalize_url(url))

        port = parsed.port or (
            443 if parsed.scheme == "https" else 80
        )

        record = resolve_address(parsed.hostname, port)

        code = request_status(
            parsed,
            record,
            timeout,
            user_agent,
        )

        return "up" if 200 <= code < 400 else "down"

    except (OSError, ValueError, http.client.HTTPException):
        return "down"
