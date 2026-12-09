# Streamlit frontend for the search engine.
# Deploy with this file as the main file. The crawler is still the separate
# program 03_crawler.py, we just start it as a subprocess when the user asks.
import re
import shutil
import subprocess
import sys
from pathlib import Path

import streamlit as st
from whoosh import index

from helpers import check_url, search_index

HERE = Path(__file__).parent  # so it works no matter where streamlit is started
INDEX_DIR = HERE / "indexdir"
TMP_DIR = HERE / "indexdir_new"
DEFAULT_URL = "http://info.cern.ch/hypertext/WWW/TheProject.html"
MAX_PAGES = 50

st.set_page_config(page_title="Mini Search", page_icon="🔎")


def crawl(url):
    # crawl into a temp folder first and swap it in at the end
    shutil.rmtree(TMP_DIR, ignore_errors=True)
    try:
        subprocess.run(
            [sys.executable, str(HERE / "03_crawler.py"), url, str(MAX_PAGES), str(TMP_DIR)],
            check=True, timeout=300, capture_output=True, cwd=HERE,
        )
    except Exception as e:
        shutil.rmtree(TMP_DIR, ignore_errors=True)
        return "Crawling failed: " + str(e)
    shutil.rmtree(INDEX_DIR, ignore_errors=True)
    TMP_DIR.rename(INDEX_DIR)
    return None


st.title("🔎 Mini Search")

# sidebar: crawl your own site
with st.sidebar:
    st.header("Search your own site")
    url = st.text_input("URL", placeholder="https://example.com/")
    if st.button("Crawl it"):
        error = check_url(url.strip())
        if error:
            st.error(error)
        else:
            with st.spinner("Crawling (max " + str(MAX_PAGES) + " pages)..."):
                error = crawl(url.strip())
            if error:
                st.error(error)
            else:
                st.success("Done, you can search now.")
    st.caption("Crawling replaces the current index.")

# no index yet (the server starts empty), offer the demo site
if not index.exists_in(str(INDEX_DIR)):
    st.info("The index is empty. Crawl the demo site or use the sidebar to crawl your own.")
    if st.button("Crawl the CERN demo site"):
        with st.spinner("Crawling..."):
            error = crawl(DEFAULT_URL)
        if error:
            st.error(error)
        else:
            st.rerun()
    st.stop()

q = st.text_input("Search", placeholder="search the site...")
if q.strip():
    hits, total = search_index(q.strip(), str(INDEX_DIR))
    st.caption(str(total) + " result(s) for \"" + q + "\"")
    for h in hits:
        # whoosh gives <b class="match ..."> around the words, make them <mark>
        teaser = re.sub(r'<b class="match[^"]*">(.*?)</b>', r"<mark>\1</mark>", h["teaser"])
        st.markdown("#### [" + h["title"].replace("[", "(").replace("]", ")") + "](" + h["url"] + ")")
        st.caption(h["url"])
        st.markdown(teaser, unsafe_allow_html=True)
    if not hits:
        st.write("Nothing found. Try other words.")
