from src.document_loader import load_document, split_text
from src.embedding import retrieve_documents


# 知识库文件路径
KNOWLEDGE_BASE_PATH = "data/knowledge_base.txt"


def load_knowledge_base():
    """
    加载知识库并切分文本。
    """

    document = load_document(KNOWLEDGE_BASE_PATH)

    chunks = split_text(
        document,
        chunk_size=180,
        chunk_overlap=30
    )

    return chunks


def search_knowledge(query, top_k=3):
    """
    根据用户问题检索知识库。
    """

    documents = load_knowledge_base()

    results = retrieve_documents(
        query=query,
        documents=documents,
        top_k=top_k
    )

    return results


if __name__ == "__main__":

    query = "Pandas 如何处理缺失值？"

    results = search_knowledge(
        query=query,
        top_k=3
    )

    print(f"\n用户问题：{query}")
    print("\n===== RAG 检索结果 =====")

    for result in results:
        print(f"\n排名：{result['rank']}")
        print(f"相似度：{result['score']:.4f}")
        print(f"内容：{result['content']}")