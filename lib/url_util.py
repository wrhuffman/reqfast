from urllib.parse import urljoin, urlparse, urlunparse

from bs4 import BeautifulSoup


def remove_base_url(url):
    # Parse the URL into components
    parsed_url = urlparse(url)

    # Check if the URL is absolute
    if parsed_url.scheme and parsed_url.netloc:
        # Reconstruct the URL without the scheme and netloc
        return urlunparse(
            (
                "",
                "",
                parsed_url.path,
                parsed_url.params,
                parsed_url.query,
                parsed_url.fragment,
            )
        )
    else:
        # URL is relative, return as is
        return url


def add_base_url(url, base_url):
    if not (
        url.startswith("http://")
        or url.startswith("https://")
        or url.startswith("www.")
    ):
        url = urljoin(base_url, url)
    return url


def guess_base_url(url):
    parsed = urlparse(url)
    base_url = f"{parsed.scheme}://{parsed.netloc}/"
    return base_url


def get_base_url(html, url):

    # Parse the HTML string using BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")

    # Attempt to get base URL from <base> tag
    base_tag = soup.find("base")
    if base_tag and base_tag.has_attr("href"):
        base_url = base_tag["href"]
    else:
        base_url = guess_base_url(url)

    return base_url
