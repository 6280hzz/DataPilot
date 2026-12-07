
from pathlib import Path


def load_document(file_path):
    """
    读取 UTF-8 文本文件。
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"文档不存在：{file_path}")

    return path.read_text(encoding="utf-8")


def split_long_paragraph(paragraph, chunk_size, chunk_overlap):
    """
    对超过指定长度的段落进行切分。
    相邻文本块保留一定的字符重叠。
    """
    chunks = []
    start = 0

    while start < len(paragraph):
        end = start + chunk_size

        chunk = paragraph[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - chunk_overlap

    return chunks


def split_text(text, chunk_size=300, chunk_overlap=50):
    """
    先按章节切分，再按段落组合文本。

    切分策略：
    1. 识别章节标题，避免不同章节混合。
    2. 将知识库总标题合并到第一章。
    3. 优先按照段落边界组合文本。
    4. 超长段落使用固定长度切分。
    5. 相邻文本块保留一定的字符重叠。
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size 必须大于 0")

    if chunk_overlap < 0:
        raise ValueError("chunk_overlap 不能小于 0")

    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap 必须小于 chunk_size")

    # 知识库章节标题
    chapter_titles = [
        "第一章：CSV 文件读取",
        "第二章：缺失值处理",
        "第三章：数据统计分析",
        "第四章：数据可视化",
    ]

    chunks = []
    sections = []
    current_section = ""
    preamble = ""
    first_chapter_found = False

    # ==============================
    # 1. 按章节切分
    # ==============================

    for line in text.splitlines():

        if line.strip() in chapter_titles:

        # 第一次遇到章节标题时，保存知识库总标题
            if not first_chapter_found:
                preamble = current_section.strip()
                first_chapter_found = True

            elif current_section.strip():
                sections.append(current_section.strip())

        # 开始新章节
            current_section = line

        else:
            current_section += "\n" + line

    # 保存最后一个章节
    if current_section.strip():
        sections.append(current_section.strip())

    # 将知识库总标题合并到第一章
    if preamble and sections:
        sections[0] = preamble + "\n\n" + sections[0]

    # ==============================
    # 2. 按段落切分
    # ==============================

    for section in sections:

        paragraphs = section.split("\n\n")

        current_chunk = ""
        previous_chunk = ""

        for paragraph in paragraphs:

            paragraph = paragraph.strip()

            if not paragraph:
                continue

            # ==============================
            # 3. 处理超长段落
            # ==============================

            if len(paragraph) > chunk_size:

                if current_chunk:
                    chunks.append(current_chunk)
                    current_chunk = ""

                long_chunks = split_long_paragraph(
                    paragraph,
                    chunk_size,
                    chunk_overlap
                )

                chunks.extend(long_chunks)

                previous_chunk = long_chunks[-1]

                continue

            # 当前没有文本块
            if not current_chunk:
                current_chunk = paragraph
                continue

            # 尝试合并新段落
            combined = current_chunk + "\n\n" + paragraph

            if len(combined) <= chunk_size:

                current_chunk = combined

            else:

                # 保存当前文本块
                chunks.append(current_chunk)
                previous_chunk = current_chunk

                # 保留上一块末尾作为重叠内容
                current_chunk = paragraph

        # 保存当前章节最后一个文本块
        if current_chunk:
            chunks.append(current_chunk)

    return chunks


if __name__ == "__main__":

    # ==============================
    # 1. 加载知识库
    # ==============================

    document = load_document("data/knowledge_base.txt")

    # ==============================
    # 2. 切分知识库
    # ==============================

    chunks = split_text(
        document,
        chunk_size=180,
        chunk_overlap=30
    )

    print(f"文档总字符数：{len(document)}")
    print(f"切分后的文本块数量：{len(chunks)}")

    for index, chunk in enumerate(chunks, start=1):

        print(f"\n===== Chunk {index} =====")
        print(chunk)

    # ==============================
    # 3. 测试超长段落切分
    # ==============================

    print("\n===== 超长段落切分测试 =====")

    test_text = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    test_chunks = split_long_paragraph(
        test_text,
        chunk_size=10,
        chunk_overlap=3
    )

    for index, chunk in enumerate(test_chunks, start=1):
        print(f"Chunk {index}: {chunk}")

    # ==============================
    # 4. 测试普通段落切分
    # ==============================

    print("\n===== 普通段落切分测试 =====")

    test_text = (
        "第一段内容是关于 CSV 文件读取的知识。\n\n"
        "第二段内容是关于 Pandas 数据处理的知识。\n\n"
        "第三段内容是关于数据可视化的知识。"
    )

    test_chunks = split_text(
        test_text,
        chunk_size=45,
        chunk_overlap=10
    )

    for index, chunk in enumerate(test_chunks, start=1):

        print(f"\nChunk {index}:")
        print(chunk)
