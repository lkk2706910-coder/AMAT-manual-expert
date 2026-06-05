"""集中管理設定。可用環境變數覆寫，方便不同機器 / 部署調整。"""
import os
from pathlib import Path

# 專案根目錄（src/ 的上一層）
BASE_DIR = Path(__file__).resolve().parent.parent

# 放手冊原始檔的資料夾
DOCS_DIR = Path(os.getenv("DOCS_DIR", BASE_DIR / "docs"))

# 向量庫持久化路徑（存在本機磁碟）
DB_DIR = Path(os.getenv("DB_DIR", BASE_DIR / "my_kb"))

# Collection 名稱
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "amat_manuals")

# Embedding 模型（bge-m3 支援中英文，適合中文手冊）
EMBED_MODEL = os.getenv("EMBED_MODEL", "BAAI/bge-m3")

# 切分參數（字元數）
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "80"))

# 預設檢索回傳筆數
DEFAULT_TOP_K = int(os.getenv("DEFAULT_TOP_K", "5"))

# 支援的副檔名
SUPPORTED_EXTENSIONS = {".txt", ".md", ".pdf", ".docx"}
