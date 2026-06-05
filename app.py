"""Flask 網頁介面：在瀏覽器輸入問題，回傳最相關的手冊片段。

啟動：
    python app.py
然後開瀏覽器到 http://127.0.0.1:5000
"""
from flask import Flask, jsonify, render_template, request

from src import config
from src import retriever

app = Flask(__name__)


@app.route("/")
def index():
    """首頁：搜尋介面。"""
    try:
        doc_count = retriever.count()
    except Exception:
        doc_count = 0
    return render_template(
        "index.html",
        doc_count=doc_count,
        default_top_k=config.DEFAULT_TOP_K,
        collection=config.COLLECTION_NAME,
    )


@app.route("/api/search")
def api_search():
    """檢索 API，回傳 JSON。給前端 fetch 使用。"""
    query = request.args.get("q", "").strip()
    try:
        top_k = int(request.args.get("k", config.DEFAULT_TOP_K))
    except ValueError:
        top_k = config.DEFAULT_TOP_K
    top_k = max(1, min(top_k, 20))  # 限制範圍

    if not query:
        return jsonify({"query": query, "results": [], "error": "請輸入查詢內容"})

    try:
        results = retriever.search(query, top_k=top_k)
    except Exception as e:
        return jsonify({"query": query, "results": [], "error": str(e)}), 500

    return jsonify({"query": query, "results": results})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
