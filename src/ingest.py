"""把 docs/ 資料夾裡的手冊讀進向量庫。

用法：
    python -m src.ingest                # 入庫 docs/ 下所有支援格式的檔案
    python -m src.ingest --reset        # 先清空 collection 再重新入庫

特色：
- ID 用「檔名::段號」產生，重覆執行會 upsert（更新而非重覆），
  所以可以安全地反覆跑。
"""
import argparse

from src import config
from src.chunking import chunk_text
from src.loaders import load_document
from src.vectorstore import get_collection


def iter_doc_files():
    """走訪 docs/ 下所有支援的檔案。"""
    for path in sorted(config.DOCS_DIR.rglob("*")):
        if path.is_file() and path.suffix.lower() in config.SUPPORTED_EXTENSIONS:
            yield path


def ingest(reset: bool = False, batch_size: int = 64):
    config.DOCS_DIR.mkdir(parents=True, exist_ok=True)
    collection = get_collection()

    if reset:
        # 砍掉重練：刪除整個 collection 再重建
        client = collection._client
        client.delete_collection(config.COLLECTION_NAME)
        collection = get_collection()
        print(f"已重置 collection：{config.COLLECTION_NAME}")

    files = list(iter_doc_files())
    if not files:
        print(f"⚠️  在 {config.DOCS_DIR} 找不到任何支援的檔案 "
              f"（{', '.join(sorted(config.SUPPORTED_EXTENSIONS))}）。")
        return

    total_chunks = 0
    for path in files:
        rel_name = path.relative_to(config.DOCS_DIR).as_posix()
        try:
            text = load_document(path)
        except Exception as e:  # 單一檔案壞掉不該中斷整批
            print(f"✗ 讀取失敗：{rel_name} → {e}")
            continue

        chunks = chunk_text(text)
        if not chunks:
            print(f"– 略過（無文字內容）：{rel_name}")
            continue

        # 分批 upsert，記憶體比較友善
        docs, metas, ids = [], [], []
        for i, chunk in enumerate(chunks):
            docs.append(chunk)
            metas.append({"source": rel_name, "chunk": i})
            ids.append(f"{rel_name}::{i}")
            if len(docs) >= batch_size:
                collection.upsert(documents=docs, metadatas=metas, ids=ids)
                docs, metas, ids = [], [], []
        if docs:
            collection.upsert(documents=docs, metadatas=metas, ids=ids)

        total_chunks += len(chunks)
        print(f"✓ {rel_name}：{len(chunks)} 段")

    print(f"\n完成：{len(files)} 個檔案，共存入 {total_chunks} 段，"
          f"collection 目前 {collection.count()} 筆。")


def main():
    parser = argparse.ArgumentParser(description="把手冊入庫到 ChromaDB 向量庫")
    parser.add_argument("--reset", action="store_true",
                        help="入庫前先清空 collection")
    args = parser.parse_args()
    ingest(reset=args.reset)


if __name__ == "__main__":
    main()
