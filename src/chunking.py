"""文字切分：固定字元數 + 重疊，並盡量不要切在字的正中間。"""
from src import config


def chunk_text(text: str, size: int = None, overlap: int = None):
    """將長文字切成有重疊的小段。

    - size：每段大致字元數
    - overlap：相鄰段落重疊的字元數（避免答案被切斷在邊界）

    會先把連續空白壓縮，並嘗試在換行 / 句號 / 空白處斷句，
    讓每一段語意較完整。
    """
    size = size or config.CHUNK_SIZE
    overlap = overlap or config.CHUNK_OVERLAP

    # 正規化空白：去掉多餘空行，但保留單一換行
    text = "\n".join(line.strip() for line in text.splitlines())
    text = text.strip()
    if not text:
        return []

    chunks = []
    start = 0
    n = len(text)
    # 斷句候選字元（優先在這些地方收尾，讓語意較完整）
    breakers = "\n。！？.!?；; "

    while start < n:
        end = min(start + size, n)
        # 還沒到結尾時，往回找一個自然斷點
        if end < n:
            window = text[start:end]
            cut = max(window.rfind(c) for c in breakers)
            # 只有斷點落在後半段才採用，避免切得太短
            if cut > size * 0.5:
                end = start + cut + 1

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end >= n:
            break
        # 下一段往前回退 overlap，製造重疊
        start = max(end - overlap, start + 1)

    return chunks
