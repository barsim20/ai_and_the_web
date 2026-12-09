# Task 2 - Mini Search Engine

A small search engine with the four parts: crawler, index, query parser/search, and a web frontend.
Demo site: the CERN "World Wide Web" project pages (http://info.cern.ch/hypertext/WWW/TheProject.html).

## Files

- `03_crawler.py`: standalone crawler. Builds the index. Does not need Flask.
- `app.py`: Flask frontend. Only reads the index, never crawls.
- `templates/`, `static/style.css`: the HTML pages and the design.
- `requirements.txt`: flask, whoosh, beautifulsoup4, requests.
- `01_getpage.py`: first experiment (download one page).

## How to run

```
pip install -r requirements.txt
python 03_crawler.py                      # crawls the CERN site (max 200 pages), creates ./indexdir
python 03_crawler.py <start_url> <max>    # or another site
python app.py                             # open http://127.0.0.1:5000
```

The crawler and the app are two separate programs. Run the crawler first, then (any time later) the app.

## The four components

1. **Crawler** (`03_crawler.py`): starts at the start URL and keeps an agenda (list of URLs to do)
   and a `visited` set. For every page it downloads the HTML with `requests` and parses it with BeautifulSoup.
   Links are made absolute, the `#fragment` is cut off, and only links on the same server are added.
   Pages that are not status 200 or not `text/html` are skipped. Errors (timeouts etc.) are caught
   with try/except so one broken link does not stop the crawl. There is a small pause between requests
   and a limit for the number of pages.
2. **Index**: first a simple dictionary `word -> set of URLs` (week 1). Then a Whoosh index in `indexdir`
   with the fields `url`, `title` and `content` (title and content are stored, so we can show them later).
   `<script>` and `<style>` are removed before the text is indexed.
3. **Query parser and search**: `MultifieldParser` from Whoosh searches in title and content.
   Several words are combined with AND by default. The old dictionary version is still there as
   `search(words)` in the crawler (intersection of the URL sets).
4. **Frontend** (`app.py`): `/` shows the search form, `/search?q=...` shows the results as links
   with title, URL and a teaser text.

## Extras

- **Search engine extra:** stemming (`StemmingAnalyzer`), so "searching" also finds "search".
  Matches in the title count double (`field_boost=2.0`).
- **UI improvement:** result teasers show the search words highlighted, number of results, search box
  stays on the results page, simple clean design with CSS.

- **Own URL:** on the start page you can type any URL. The app then starts `03_crawler.py` as a separate
  process (max 50 pages) into a temp folder and swaps it in when it is finished, so searching still works
  meanwhile. This replaces the old index. Only http/https URLs are accepted and addresses that point to
  private/local networks are refused.

## Known problems

- The index is rebuilt from scratch on every crawler run.
- No robots.txt handling.
- Only one site per index.

## Who did what

Baran Simsek (main coding)
Claude -> help on understanding and translation to claude on the indexing logic.