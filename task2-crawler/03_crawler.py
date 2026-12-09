# Standalone crawler. Run it on its own, it writes the Whoosh index to "indexdir".
# The Flask app (app.py) only reads that index, it never crawls.
#
# usage: python 03_crawler.py [start_url] [max_pages] [index_dir]

import os
import sys
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urldefrag, urljoin, urlparse
import re
from whoosh.index import create_in
from whoosh.fields import Schema, TEXT, ID
from whoosh.analysis import StemmingAnalyzer

root = "http://info.cern.ch/hypertext/WWW/TheProject.html"
max_pages = 200
if len(sys.argv) > 1:
    root = sys.argv[1]
if len(sys.argv) > 2:
    max_pages = int(sys.argv[2])
index_dir = "indexdir"
if len(sys.argv) > 3:
    index_dir = sys.argv[3]

agenda = [root]  # what to crawl next
visited = set()
site = None

# simple week 1 index: word -> set of urls (kept for the simple search below)
index = {}

# Whoosh schema. The extra: StemmingAnalyzer, so "searching" also finds "search"
schema = Schema(
    url=ID(stored=True, unique=True),
    title=TEXT(stored=True, analyzer=StemmingAnalyzer(), field_boost=2.0),
    content=TEXT(stored=True, analyzer=StemmingAnalyzer()),
)
os.makedirs(index_dir, exist_ok=True)
ix = create_in(index_dir, schema)
writer = ix.writer()

while agenda and len(visited) < max_pages:
    url = agenda.pop(0)

    # skip pages we already did
    if url in visited:
        continue
    visited.add(url)

    try:
        r = requests.get(
            url,
            headers={"User-Agent": "AIWebPageCheck/1.0"},
            timeout=15,
        )
    except requests.exceptions.RequestException as e:
        print("Failed", url, e)
        continue

    print("Get", r.status_code, r.url)
    if r.status_code != 200 or "text/html" not in r.headers.get("Content-Type", ""):
        continue

    # the first page decides which server we stay on
    if site is None:
        site = urlparse(r.url).netloc

    soup = BeautifulSoup(r.content, "html.parser")

    # throw away script and style, we do not want that in the index
    for tag in soup(["script", "style"]):
        tag.decompose()

    if soup.title and soup.title.string:
        title = soup.title.string.strip()
    else:
        title = r.url
    text = " ".join(soup.get_text().split())

    # fill both indexes
    for word in re.findall(r"\w+", text.lower()):
        if word not in index:
            index[word] = set()
        index[word].add(r.url)
    writer.update_document(url=r.url, title=title, content=text)

    for link in soup.select("a[href]"):
        target, _ = urldefrag(urljoin(r.url, link["href"]))
        # only same server and not already visited or waiting
        if urlparse(target).netloc == site and target not in visited and target not in agenda:
            agenda.append(target)

    time.sleep(0.2)  # be a bit polite

writer.commit()
print("crawled", len(visited), "urls,", len(index), "different words")


# week 1 search on the dict: pages that contain all the words
def search(words):
    results = None
    for word in words:
        pages = index.get(word.lower(), set())
        if results is None:
            results = pages
        else:
            results = results & pages
    if results is None:
        return []
    return list(results)


if __name__ == "__main__":
    print("test search:", search(["world", "wide", "web"]))
