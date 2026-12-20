"""Задание 1. Парсинг (Requests + BeautifulSoup) ."""
import argparse
import json
import re
from collections import Counter

import requests
from bs4 import BeautifulSoup

URL = "https://afisha.relax.by/theatre/minsk/"

SELECTORS = {
    "card": "div[class*='card'], article, li[class*='item']",
    "title": "h2, h3, a[class*='title'], [class*='title']",
    "date": "time, [class*='date'], [class*='schedule']",
    "venue": "[class*='place'], [class*='venue'], [class*='location']",
}

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                         "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
           "Accept-Language": "ru-RU,ru;q=0.9"}


def load_html(path=None):
    if path:
        with open(path, encoding="utf-8") as f:
            return f.read()
    resp = requests.get(URL, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    return resp.text


def first_text(node, selector):
    el = node.select_one(selector)
    return el.get_text(" ", strip=True) if el else None


CUR = r"(?:₽|руб\.?|р\.|BYN|Br|byn)"


def parse_price(text):
    found = re.findall(r"(\d+(?:[.,]\d+)?(?:\s\d{3})*)\s*" + CUR, text)
    nums = []
    for n in found:
        n = n.replace("\u00a0", "").replace(" ", "").replace(",", ".")
        nums.append(float(n))
    return min(nums) if nums else None


def parse_age(text):
    m = re.search(r"\b(\d{1,2})\s*\+", text)
    return f"{m.group(1)}+" if m else None


def parse_events(html):
    soup = BeautifulSoup(html, "html.parser")
    events = []
    for card in soup.select(SELECTORS["card"]):
        text = card.get_text(" ", strip=True)
        price = parse_price(text)
        title = first_text(card, SELECTORS["title"])
        if not title or price is None:
            continue
        events.append({
            "title": title,
            "datetime": first_text(card, SELECTORS["date"]),
            "venue": first_text(card, SELECTORS["venue"]),
            "price": price,
            "age": parse_age(text),
        })
    unique = {(e["title"], e["datetime"], e["venue"]): e for e in events}
    return list(unique.values())


def analyze(events):
    prices = [e["price"] for e in events]
    venues = Counter(e["venue"] for e in events if e["venue"])
    cheapest = min(events, key=lambda e: e["price"])
    priciest = max(events, key=lambda e: e["price"])
    top_venue, top_count = venues.most_common(1)[0] if venues else ("нет данных", 0)
    return {
        "events_count": len(events),
        "min_price": min(prices),
        "max_price": max(prices),
        "avg_price": round(sum(prices) / len(prices), 2),
        "busiest_venue": top_venue,
        "busiest_venue_events": top_count,
        "cheapest_event": cheapest,
        "most_expensive_event": priciest,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", help="путь к сохранённому html")
    args = ap.parse_args()

    events = parse_events(load_html(args.file))
    if not events:
        raise SystemExit("Событий не найдено. Проверьте SELECTORS или используйте --file.")

    stats = analyze(events)
    print(f"Найдено событий: {stats['events_count']}")
    print(f"Мин. цена: {stats['min_price']} BYN")
    print(f"Макс. цена: {stats['max_price']} BYN")
    print(f"Средняя цена: {stats['avg_price']} BYN")
    print(f"Самая загруженная площадка: {stats['busiest_venue']} ({stats['busiest_venue_events']} событий)")
    c, p = stats["cheapest_event"], stats["most_expensive_event"]
    print(f"Самый дешёвый: {c['title']} - {c['price']} BYN")
    print(f"Самый дорогой: {p['title']} - {p['price']} BYN")

    with open("result.json", "w", encoding="utf-8") as f:
        json.dump({"events": events, "stats": stats}, f, ensure_ascii=False, indent=2)
    print("Результат сохранён в result.json")


if __name__ == "__main__":
    main()
