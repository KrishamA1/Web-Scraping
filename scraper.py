"""News article scraper.

Collects article links from a news page, then visits each article and
extracts its heading, author, publication date, category and text.
Results are saved to two CSV files.

The default selectors match The Himalayan Times (thehimalayantimes.com).
For another site, change the SELECTORS dictionary.

Usage:
    python scraper.py https://thehimalayantimes.com/nepal --limit 20
"""

import argparse
import csv
import time
from urllib import robotparser
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

USER_AGENT = "Mozilla/5.0 (compatible; StudentNewsScraper/1.0; educational project)"
SOCIAL_MEDIA_DOMAINS = ("twitter.com", "x.com", "facebook.com", "whatsapp.com", "instagram.com",
                        "linkedin.com", "youtube.com", "tiktok.com", "t.me")

# CSS selectors for the article fields (The Himalayan Times layout, checked December 2026).
# Websites change their HTML, so these may need updating.
SELECTORS = {
    "heading": "h1.alith_post_title",
    "author": "div.article_author_name",
    "date": "div.article_date",
    "content": "div.post-content",
}


def is_social_media_url(url):
    host = urlparse(url).netloc.lower()
    return any(host == d or host.endswith("." + d) for d in SOCIAL_MEDIA_DOMAINS)


def looks_like_article(url):
    """Article URLs look like /<section>/<long-hyphenated-slug>; menu pages do not."""
    parts = [p for p in urlparse(url).path.split("/") if p]
    return (len(parts) == 2
            and parts[0].lower() not in ("morearticles", "tag", "author", "search")
            and parts[1].count("-") >= 3)


class Scraper:
    def __init__(self, delay=1.0, timeout=15):
        self.session = requests.Session()
        self.session.headers["User-Agent"] = USER_AGENT
        self.delay = delay
        self.timeout = timeout
        self._robots = {}

    def allowed(self, url):
        """Respect the site's robots.txt."""
        parts = urlparse(url)
        base = f"{parts.scheme}://{parts.netloc}"
        if base not in self._robots:
            rp = robotparser.RobotFileParser(base + "/robots.txt")
            try:
                rp.read()
            except Exception:
                rp = None  # robots.txt unreachable: treat as allowed
            self._robots[base] = rp
        rp = self._robots[base]
        return rp is None or rp.can_fetch(USER_AGENT, url)

    def get_soup(self, url):
        if not self.allowed(url):
            print(f"  skipped (robots.txt disallows): {url}")
            return None
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            print(f"  failed: {url} ({exc})")
            return None
        finally:
            time.sleep(self.delay)  # be polite to the server
        return BeautifulSoup(response.text, "html.parser")

    def extract_links(self, page_url):
        """Return unique absolute links on the page that stay on the same site."""
        soup = self.get_soup(page_url)
        if soup is None:
            return []
        site = urlparse(page_url).netloc
        links = []
        for a in soup.find_all("a", href=True):
            link = urljoin(page_url, a["href"]).split("#")[0]
            if (urlparse(link).scheme in ("http", "https")
                    and urlparse(link).netloc == site
                    and not is_social_media_url(link)
                    and link not in links):
                links.append(link)
        return links

    def extract_article(self, url):
        soup = self.get_soup(url)
        if soup is None:
            return None

        def text_of(selector, separator=""):
            el = soup.select_one(selector)
            return el.get_text(separator=separator, strip=True) if el else ""

        heading = text_of(SELECTORS["heading"])
        content = text_of(SELECTORS["content"], separator=" ")
        if not heading or not content:
            return None  # not an article page (section index, tag page, ...)

        path_parts = [p for p in urlparse(url).path.split("/") if p]
        return {
            "heading": heading,
            "author": text_of(SELECTORS["author"]).removeprefix("By ").strip(),
            "published": text_of(SELECTORS["date"]).removeprefix("Published:").strip(),
            "category": path_parts[0] if path_parts else "",
            "url": url,
            "content": content,
        }


def save_csv(rows, path, fieldnames):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description="Scrape news article links and metadata to CSV")
    parser.add_argument("url", help="page to collect article links from")
    parser.add_argument("--limit", type=int, default=20, help="maximum articles to visit (default 20)")
    parser.add_argument("--delay", type=float, default=1.0, help="seconds between requests (default 1)")
    parser.add_argument("--links-csv", default="links.csv")
    parser.add_argument("--articles-csv", default="articles.csv")
    args = parser.parse_args()

    scraper = Scraper(delay=args.delay)

    print(f"Collecting links from {args.url}")
    links = scraper.extract_links(args.url)
    save_csv([{"link": l} for l in links], args.links_csv, ["link"])
    print(f"Saved {len(links)} links to {args.links_csv}")

    to_visit = [l for l in links if looks_like_article(l)][: args.limit]
    print(f"{len(to_visit)} of them look like articles; visiting those")

    articles = []
    for i, link in enumerate(to_visit, 1):
        print(f"[{i}/{len(to_visit)}] {link}")
        article = scraper.extract_article(link)
        if article:
            articles.append(article)

    save_csv(articles, args.articles_csv, ["heading", "author", "published", "category", "url", "content"])
    print(f"Saved {len(articles)} articles to {args.articles_csv}")


if __name__ == "__main__":
    main()
