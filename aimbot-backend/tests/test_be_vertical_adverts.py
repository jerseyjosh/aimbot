"""Long vertical adverts in the Bailiwick Express email.

They belong in the news column when there is only one. When there are two or
more and the issue has a sports section, the last one moves into the sports
column instead, so each advert still appears exactly once.
"""
from aimbot.email_renderer import EmailRenderer

SPORTS_STORIES = "<!-- SPORTS STORIES -->"
SPORTS_FOOTER = "<!-- SPORTS FOOTER -->"


def advert(n: int) -> dict:
    return {"url": f"https://ads.example/{n}", "image_url": f"https://ads.example/vertical-{n}.jpg"}


def be_data(vertical_adverts: list[dict], sports_stories: list[dict]) -> dict:
    return {
        "top_image": {},
        "tides": "",
        "weather": "",
        "date": "1 January 2026",
        "news_stories": [],
        "spon_con_stories": [],
        "horizontal_adverts": [],
        "vertical_adverts": vertical_adverts,
        "opinion_stories": [],
        "sports_stories": sports_stories,
        "business_stories": [],
        "connect_image_url": "",
        "community_stories": [],
        "podcast_stories": [],
        "family_notices": [],
        "job_listings": [],
    }


def render(vertical_adverts, sports_stories):
    renderer = EmailRenderer(template_name="be_template.html")
    return renderer.render(be_data(vertical_adverts, sports_stories))


def assert_once(html: str, ad: dict):
    assert html.count(ad["image_url"]) == 1, f"{ad['image_url']} rendered {html.count(ad['image_url'])} times"


def test_no_vertical_adverts():
    html = render([], [{"headline": "sports"}])
    assert "ads.example/vertical-" not in html


def test_single_advert_stays_in_news_column():
    news, sports = advert(1), [{"headline": "sports"}]
    html = render([news], sports)

    assert_once(html, news)
    assert html.index(news["image_url"]) < html.index(SPORTS_STORIES)


def test_two_adverts_put_the_last_in_the_sports_column():
    first, second = advert(1), advert(2)
    html = render([first, second], [{"headline": "sports"}])

    assert_once(html, first)
    assert_once(html, second)
    assert html.index(first["image_url"]) < html.index(SPORTS_STORIES)
    assert html.index(SPORTS_STORIES) < html.index(second["image_url"]) < html.index(SPORTS_FOOTER)


def test_three_adverts_keep_the_extras_in_the_news_column():
    first, second, third = advert(1), advert(2), advert(3)
    html = render([first, second, third], [{"headline": "sports"}])

    for ad in (first, second, third):
        assert_once(html, ad)
    assert html.index(second["image_url"]) < html.index(SPORTS_STORIES)
    assert html.index(SPORTS_STORIES) < html.index(third["image_url"]) < html.index(SPORTS_FOOTER)


def test_no_sports_section_keeps_every_advert_in_the_news_column():
    first, second = advert(1), advert(2)
    html = render([first, second], [])

    assert_once(html, first)
    assert_once(html, second)
    assert SPORTS_STORIES not in html
    assert SPORTS_FOOTER not in html
