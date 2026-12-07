from types import SimpleNamespace
from src import rag
import src.agent as agent
import src.llm as llm
import src.session as session



def test_load_knowledge_base(monkeypatch):
    """测试知识库加载和文本切分流程。"""

    def mock_load_document(file_path):
        assert file_path == rag.KNOWLEDGE_BASE_PATH
        return "测试知识库内容"

    def mock_split_text(text, chunk_size, chunk_overlap):
        assert text == "测试知识库内容"
        assert chunk_size == 180
        assert chunk_overlap == 30

        return ["知识块1", "知识块2"]

    monkeypatch.setattr(rag, "load_document", mock_load_document)
    monkeypatch.setattr(rag, "split_text", mock_split_text)

    chunks = rag.load_knowledge_base()

    assert chunks == ["知识块1", "知识块2"]


def test_search_knowledge(monkeypatch):
    """测试 RAG 语义检索流程。"""

    documents = ["知识块1", "知识块2"]

    expected_results = [
        {
            "rank": 1,
            "score": 0.9,
            "content": "知识块1"
        }
    ]

    def mock_load_knowledge_base():
        return documents

    def mock_retrieve_documents(query, documents, top_k):
        assert query == "如何处理缺失值？"
        assert documents == ["知识块1", "知识块2"]
        assert top_k == 2

        return expected_results

    monkeypatch.setattr(
        rag,
        "load_knowledge_base",
        mock_load_knowledge_base
    )

    monkeypatch.setattr(
        rag,
        "retrieve_documents",
        mock_retrieve_documents
    )

    results = rag.search_knowledge(
        query="如何处理缺失值？",
        top_k=2
    )

    assert results == expected_results


def test_rag_agent_integration(monkeypatch):
    """测试 RAG 检索结果能否注入 Agent 消息。"""

    user_question = "Pandas 如何处理缺失值？"

    knowledge_results = [
        {
            "rank": 1,
            "score": 0.9,
            "content": "Pandas 可以使用 fillna() 方法填充缺失值。"
        },
        {
            "rank": 2,
            "score": 0.8,
            "content": "dropna() 方法可以删除包含缺失值的行。"
        }
    ]

    search_calls = []

    def fake_search_knowledge(query, top_k=3):
        search_calls.append(query)

        assert query == user_question
        assert top_k == 3

        return knowledge_results

    def fake_chat(messages, tools=None):
        # 获取本轮用户消息
        user_message = messages[-1]["content"]

        # 验证检索知识已经注入
        assert "fillna()" in user_message
        assert "dropna()" in user_message

        # 验证原始问题仍然保留
        assert user_question in user_message

        return SimpleNamespace(
            tool_calls=[],
            content="可以使用 fillna() 填充缺失值。"
        )

    monkeypatch.setattr(
        rag,
        "search_knowledge",
        fake_search_knowledge
    )

    monkeypatch.setattr(
        llm,
        "chat",
        fake_chat
    )

    agent.reset_conversation()

    try:
        result = agent.run_agent(user_question)

        assert result == "可以使用 fillna() 填充缺失值。"

        # 确保每轮用户问题只检索一次
        assert len(search_calls) == 1

    finally:
        agent.reset_conversation()