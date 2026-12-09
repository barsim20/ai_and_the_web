# Code that the Flask app and the Streamlit app both use
import ipaddress
import socket
from urllib.parse import urlparse

from whoosh import index
from whoosh.qparser import MultifieldParser


def check_url(url):
    # returns an error text or None if the url is ok
    parts = urlparse(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return "Please enter a full URL starting with http:// or https://"
    try:
        infos = socket.getaddrinfo(parts.hostname, None)
    except socket.gaierror:
        return "Could not find that server."
    # do not let people make our server crawl internal addresses
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            return "This address is not allowed."
    return None


def search_index(q, index_dir="indexdir"):
    # returns (list of hits, total number of results)
    hits = []
    total = 0
    if q and index.exists_in(index_dir):
        ix = index.open_dir(index_dir)
        with ix.searcher() as searcher:
            # title counts more because of the boost in the schema
            parser = MultifieldParser(["title", "content"], ix.schema)
            results = searcher.search(parser.parse(q), limit=20)
            total = len(results)
            for r in results:
                teaser = r.highlights("content", top=2)
                if not teaser:
                    teaser = r["content"][:200] + "..."
                hits.append({"url": r["url"], "title": r["title"], "teaser": teaser})
    return hits, total
