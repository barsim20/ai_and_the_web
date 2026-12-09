# Flask frontend. Only reads the index that 03_crawler.py wrote.
# For "add your own URL" the app starts 03_crawler.py as its own process.
import os
import shutil
import subprocess
import sys
import threading

from flask import Flask, request, render_template, redirect, url_for
from helpers import check_url, search_index

app = Flask(__name__)

MAX_PAGES = 50  # limit for user URLs
status = {"state": "idle", "msg": ""}


def run_crawler(url):
    # crawl into a temp folder, so searching still works while we crawl
    tmp = "indexdir_new"
    shutil.rmtree(tmp, ignore_errors=True)
    try:
        subprocess.run(
            [sys.executable, "03_crawler.py", url, str(MAX_PAGES), tmp],
            check=True, timeout=600, capture_output=True,
        )
        shutil.rmtree("indexdir", ignore_errors=True)
        os.rename(tmp, "indexdir")
        status["state"] = "done"
        status["msg"] = "Finished crawling " + url
    except Exception as e:
        shutil.rmtree(tmp, ignore_errors=True)
        status["state"] = "error"
        status["msg"] = "Crawling failed: " + str(e)


@app.route("/")
def start():
    return render_template("start.html", status=status)


@app.route("/crawl", methods=["POST"])
def crawl():
    url = request.form.get("url", "").strip()
    if status["state"] == "running":
        status["msg"] = "Already crawling, please wait."
        return redirect(url_for("start"))
    error = check_url(url)
    if error:
        status["state"] = "error"
        status["msg"] = error
        return redirect(url_for("start"))
    status["state"] = "running"
    status["msg"] = "Crawling " + url + " (max " + str(MAX_PAGES) + " pages)..."
    threading.Thread(target=run_crawler, args=(url,)).start()
    return redirect(url_for("start"))


@app.route("/search")
def search():
    q = request.args.get("q", "").strip()
    hits, total = search_index(q)
    return render_template("results.html", q=q, hits=hits, total=total, status=status)


if __name__ == "__main__":
    app.run(debug=True)
