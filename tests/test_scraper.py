import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scraper import is_social_media_url, looks_like_article  # noqa: E402


def test_social_media_urls_are_detected():
    assert is_social_media_url("https://twitter.com/someone")
    assert is_social_media_url("https://www.facebook.com/page")
    assert is_social_media_url("https://m.youtube.com/watch?v=1")


def test_lookalike_domains_are_not_social_media():
    # Substring matching would wrongly flag these.
    assert not is_social_media_url("https://notfacebook.com.example.org/")
    assert not is_social_media_url("https://thehimalayantimes.com/x.com-story")


def test_article_urls():
    assert looks_like_article("https://thehimalayantimes.com/nepal/man-found-dead-after-suspected-hit-and-run")


def test_menu_pages_are_not_articles():
    assert not looks_like_article("https://thehimalayantimes.com/nepal")
    assert not looks_like_article("https://thehimalayantimes.com/morearticles/nepal/gandaki-province-news-today")
    assert not looks_like_article("https://thehimalayantimes.com/photo-gallery")
