"""Generate an Nginx trust list from Cloudflare's official CIDRs."""

from ipaddress import ip_network
from urllib.request import Request, urlopen


def trust_list():
    networks = []
    for version in (4, 6):
        request = Request(
            f"https://www.cloudflare.com/ips-v{version}",
            headers={"User-Agent": "CardLens/1.0 (Nginx proxy configuration)"},
        )
        with urlopen(request, timeout=10) as response:
            entries = [
                ip_network(row.strip())
                for row in response.read(8192).decode("ascii").splitlines()
                if row.strip()
            ]
        if not entries or any(
            n.version != version
            or not n.is_global
            or n.prefixlen < (8 if version == 4 else 16)
            for n in entries
        ):
            raise ValueError("Unexpected Cloudflare address range")
        networks.extend(entries)
    return "".join(f"set_real_ip_from {n};\n" for n in networks)


if __name__ == "__main__":
    print(trust_list(), end="")
