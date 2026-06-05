# AMAT 手冊檢索系統（Manual Retrieval System）

基於 **ChromaDB + bge-m3** 的半導體設備手冊語意檢索系統，附 **HTML 網頁介面**。
支援 `.txt` / `.md` / `.pdf` / `.docx` 多格式手冊入庫。

> 目前為**純檢索模式**：輸入問題後回傳最相關的手冊片段。
> 架構已預留 AI 問答（RAG）的接點，之後把檢索結果餵給 LLM 即可產生答案，前端不用改。

---

## 架構

```
docs/            放手冊原始檔（.txt/.md/.pdf/.docx）
my_kb/           ChromaDB 持久化向量庫（自動產生，不進版控）
src/
  config.py      集中設定（路徑、模型、切分參數，可用環境變數覆寫）
  loaders.py     多格式文件 → 純文字
  chunking.py    文字切分（固定字數 + 重疊，盡量在自然斷點收尾）
  vectorstore.py 封裝 ChromaDB client / collection / embedding
  ingest.py      入庫腳本
  retriever.py   檢索查詢
app.py           Flask 網頁介面
templates/       HTML 樣板
static/          CSS
```

資料流：`手冊檔 → loaders → chunking → bge-m3 embedding → ChromaDB`，
查詢時 `問題 → embedding → 向量相似度檢索 → 回傳片段`。

---

## 安裝

```bash
pip install -r requirements.txt
```

> 第一次執行會自動下載 bge-m3 模型（約 2GB），需要網路；之後會用本機快取。

---

## 使用步驟

### 1. 放入手冊
把手冊檔丟進 `docs/` 資料夾（支援 `.txt` / `.md` / `.pdf` / `.docx`，可放子資料夾）。

### 2. 入庫（建立向量庫）
```bash
python -m src.ingest          # 增量入庫，可重覆執行（同檔會更新而非重覆）
python -m src.ingest --reset  # 清空後重建
```

### 3. 啟動網頁介面
```bash
python app.py
```
開瀏覽器到 <http://127.0.0.1:5000>，輸入問題即可檢索。

例如：`AX8407 ozone generator 故障模式`

---

## 設定（環境變數）

| 變數 | 預設 | 說明 |
|------|------|------|
| `DOCS_DIR` | `./docs` | 手冊資料夾 |
| `DB_DIR` | `./my_kb` | 向量庫路徑 |
| `COLLECTION_NAME` | `amat_manuals` | collection 名稱 |
| `EMBED_MODEL` | `BAAI/bge-m3` | embedding 模型 |
| `CHUNK_SIZE` | `500` | 每段字元數 |
| `CHUNK_OVERLAP` | `80` | 段落重疊字元數 |
| `DEFAULT_TOP_K` | `5` | 預設回傳筆數 |

---

## 之後要加 AI 問答（RAG）

只要在 `src/retriever.py` 拿到的片段上，新增一個 `answer(query)`：
把 `search(query)` 回傳的 `text` 串成 context，連同問題送給 LLM
（Claude / OpenAI / Ollama 皆可），再把答案回傳給 `app.py` 顯示即可。
檢索層與前端都不需要改動。
