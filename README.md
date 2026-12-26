# News Article Scraper

A Python scraper that collects article links from a news page and extracts each article's **heading, author, publication date, category and text** into CSV files.

It is written to be a **polite, responsible scraper**:
- it checks `robots.txt` before every request
- it waits between requests (1 second by default)
- it sends an honest User-Agent
- it skips social-media links and links to other sites

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![Requests](https://img.shields.io/badge/Requests-2CA5E0) ![BeautifulSoup](https://img.shields.io/badge/BeautifulSoup-4B8BBE) ![pytest](https://img.shields.io/badge/pytest-0A9EDC?logo=pytest&logoColor=white)

## Quick start

```bash
pip install -r requirements.txt
python scraper.py https://thehimalayantimes.com/nepal --limit 20
```

Example run:

```
Collecting links from https://thehimalayantimes.com/nepal
Saved 68 links to links.csv
4 of them look like articles; visiting those
[1/4] https://thehimalayantimes.com/nepal/nepal-moves-to-reopen-solar-power-licensing-and-ppa-process
...
Saved 4 articles to articles.csv
```

`articles.csv` columns: `heading, author, published, category, url, content`.

### Options

| Option | Default | Meaning |
|---|---|---|
| `--limit` | 20 | Maximum number of articles to visit |
| `--delay` | 1.0 | Seconds to wait between requests |
| `--links-csv` | `links.csv` | Where to save all links found |
| `--articles-csv` | `articles.csv` | Where to save article data |

## How it works

1. **Collect links:** download the start page, turn relative links into absolute ones with `urljoin`, and keep only unique links on the same site.
2. **Filter:** drop social-media domains (matched on the real hostname, so `notfacebook.com` is not caught by mistake). Keep only links shaped like articles, `/<section>/<long-slug>`, so menu pages are skipped.
3. **Extract:** for each article, read the fields with CSS selectors and take the category from the URL path.
4. **Save:** write both result sets to CSV.

The selectors in `SELECTORS` match The Himalayan Times as of December 2026. To scrape a different site, change those four selectors.

## Tests

```bash
pip install pytest
pytest
```

The tests cover social-media detection (including look-alike domains) and the article-URL filter.

## Files

| File | What it is |
|---|---|
| `scraper.py` | The command-line scraper |
| `100.ipynb` | Original notebook, with an explanation of each step |
| `tests/` | Unit tests |

## Limitations and next steps

- Pages that load content with JavaScript need a browser tool such as Selenium or Playwright (see my [Automated PDF Downloader](https://github.com/KrishamA1/Automated-PDF-Downloader)).
- Requests are made one at a time. `asyncio` and `aiohttp` could fetch several pages at once, with a limit on how many run in parallel so the site isn't overloaded.

## Responsible use

Only scrape sites whose terms allow it, keep the request rate low, and don't republish copyrighted article text. This project is for learning.
