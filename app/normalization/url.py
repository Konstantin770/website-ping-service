import ipaddress
import re
from urllib.parse import urlsplit, urlunsplit


class InvalidURLError(ValueError):
    pass


def normalize_url(value: str) -> str:
    value = value.strip()

    if not value:
        raise InvalidURLError("Введите адрес сайта")

    if "\\" in value or any(
        char.isspace() or ord(char) < 32 or ord(char) == 127
        for char in value
    ):
        raise InvalidURLError("Некорректный адрес сайта")

    if "://" not in value:
        value = "https://" + value

    try:
        parsed = urlsplit(value)
        port = parsed.port
        host = parsed.hostname
    except ValueError:
        raise InvalidURLError("Некорректный адрес сайта")

    scheme = parsed.scheme.lower()

    if scheme not in ("http", "https"):
        raise InvalidURLError("Разрешены только HTTP и HTTPS")

    if not host:
        raise InvalidURLError("Домен не указан")

    if parsed.username is not None or parsed.password is not None:
        raise InvalidURLError("Адрес не должен содержать логин или пароль")

    authority_pattern = (
        r"\[[^\]]+\](?::[0-9]+)?"
        if parsed.netloc.startswith("[")
        else r"[^:]+(?::[0-9]+)?"
    )

    if not re.fullmatch(authority_pattern, parsed.netloc):
        raise InvalidURLError("Некорректный адрес или порт")

    if port == 0:
        raise InvalidURLError("Некорректный порт")

    host = host.lower().rstrip(".")

    try:
        host = host.encode("idna").decode("ascii").lower()
    except UnicodeError:
        raise InvalidURLError("Некорректное доменное имя")

    if "%" in host:
        raise InvalidURLError("Некорректный адрес")

    if (
        host == "localhost"
        or host.endswith(".localhost")
        or host.endswith(".local")
        or host.endswith(".internal")
    ):
        raise InvalidURLError("Локальные адреса запрещены")

    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        address = None

    if address is not None:
        mapped = getattr(address, "ipv4_mapped", None)
        checked = mapped or address

        if (
            not checked.is_global
            or checked.is_multicast
            or checked.is_reserved
        ):
            raise InvalidURLError("Непубличные IP-адреса запрещены")

        host = str(address)

        if address.version == 6:
            host = f"[{host}]"

    else:
        labels = host.split(".")

        if (
            len(host) > 253
            or len(labels) < 2
            or any(
                not re.fullmatch(
                    r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?",
                    label
                )
                for label in labels
            )
            or labels[-1].isdigit()
            or re.fullmatch(r"0x[0-9a-f]+", labels[-1])
        ):
            raise InvalidURLError("Некорректное доменное имя")

    if scheme == "http" and port == 80:
        port = None

    if scheme == "https" and port == 443:
        port = None

    netloc = host

    if port is not None:
        netloc = f"{host}:{port}"

    path = parsed.path.rstrip("/")

    return urlunsplit(
        (scheme, netloc, path, parsed.query, "")
    )
