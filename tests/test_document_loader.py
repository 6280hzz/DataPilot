import pytest

from src.document_loader import (
    load_document,
    split_long_paragraph,
    split_text,
)


def test_load_document(tmp_path):
    file_path = tmp_path / "test.txt"
    file_path.write_text("DataPilot 测试文档", encoding="utf-8")

    result = load_document(file_path)

    assert result == "DataPilot 测试文档"


def test_load_document_file_not_found():
    with pytest.raises(FileNotFoundError):
        load_document("data/not_exists.txt")


def test_split_long_paragraph():
    result = split_long_paragraph(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        chunk_size=10,
        chunk_overlap=3
    )

    assert result == [
        "ABCDEFGHIJ",
        "HIJKLMNOPQ",
        "OPQRSTUVWX",
        "VWXYZ",
    ]




def test_split_text_empty():
    assert split_text("") == []


def test_split_text_invalid_chunk_size():
    with pytest.raises(ValueError):
        split_text("测试文本", chunk_size=0)


def test_split_text_paragraph_without_character_overlap():
    text = (
        "第一段内容是关于 CSV 文件读取的知识。\n\n"
        "第二段内容是关于 Pandas 数据处理的知识。\n\n"
        "第三段内容是关于数据可视化的知识。"
    )

    chunks = split_text(
        text,
        chunk_size=45,
        chunk_overlap=10
    )

    assert len(chunks) == 2

    assert chunks[0] == "第一段内容是关于 CSV 文件读取的知识。"

    assert chunks[1] == (
        "第二段内容是关于 Pandas 数据处理的知识。\n\n"
        "第三段内容是关于数据可视化的知识。"
    )