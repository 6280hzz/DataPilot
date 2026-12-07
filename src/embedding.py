from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


# 1. 加载中文 Embedding 模型
model = SentenceTransformer("BAAI/bge-small-zh-v1.5")


# 2. 文本向量化
def encode_texts(texts):
    """
    将文本列表转换为向量。
    """
    return model.encode(texts)


# 3. 语义检索
def retrieve_documents(query, documents, top_k=3):
    """
    根据用户问题，从知识库中检索最相关的文档。
    """

    if not documents:
        return []

    if top_k <= 0:
        raise ValueError("top_k 必须大于 0")

    # 将知识库转换成向量
    document_embeddings = encode_texts(documents)

    # 将用户问题转换成向量
    query_embedding = encode_texts([query])

    # 计算余弦相似度
    similarities = cosine_similarity(
        query_embedding,
        document_embeddings
    )[0]

    # 获取相似度最高的文档
    top_indices = similarities.argsort()[::-1][:top_k]

    results = []

    for rank, index in enumerate(top_indices, start=1):
        results.append({
            "rank": rank,
            "score": float(similarities[index]),
            "content": documents[index]
        })

    return results


# 4. 测试检索功能
if __name__ == "__main__":

    documents = [
        "Pandas 可以使用 fillna() 方法填充 CSV 数据中的缺失值。",
        "dropna() 方法可以删除包含缺失值的行或列。",
        "Matplotlib 可以用于绘制柱状图和折线图。",
        "Python 可以使用 Pandas 读取 CSV 文件。",
        "机器学习模型需要通过训练数据学习规律。",
        "数据分析前应该检查数据中的缺失值和异常值。"
    ]

    query = "如何处理数据表中的空值？"

    results = retrieve_documents(
        query=query,
        documents=documents,
        top_k=3
    )

    print(f"\n用户问题：{query}")
    print("\n===== 最相关的知识 =====")

    for result in results:
        print(f"\n排名：{result['rank']}")
        print(f"相似度：{result['score']:.4f}")
        print(f"内容：{result['content']}")