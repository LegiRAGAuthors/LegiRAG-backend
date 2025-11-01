import cohere
from abc import ABC, abstractmethod
from typing import List, Dict


class BaseReranker(ABC):
    @abstractmethod
    def rerank(self, query: str, documents: List[str], top_k: int,score=0) -> List[str]:
        pass

class CohereReranker(BaseReranker):
    def __init__(self, api_key: str, model: str = "rerank-v3.5"):
        self.client = cohere.Client(api_key)
        self.model = model

    def rerank(self, query: str, documents: List[str], top_k: int,score=0) -> List[str]:
        response = self.client.rerank(
            model=self.model,
            query=query,
            documents=documents,
            top_n=top_k
        )
        print(response.results)
        # 先按得分过滤
        filtered_results = [r for r in response.results if r.relevance_score >= score]
        # 如果过滤后不足2条，则取分数最高的前2条
        if len(filtered_results) < 2:
            filtered_results = sorted(response.results, key=lambda x: x.relevance_score, reverse=True)[:2]
        # 用返回的 index 按顺序取原文
        reranked_docs = []
        for result in filtered_results:
            idx = result.index
            if 0 <= idx < len(documents):
                reranked_docs.append(documents[idx])
        return reranked_docs

from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch

class BGEReranker(BaseReranker):
    def __init__(self, model_name: str = "BAAI/bge-reranker-base"):
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
        self.model.eval()
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)

    def rerank(self, query: str, documents: List[str], top_k: int,score=0) -> List[str]:
        pairs = [[query, doc] for doc in documents]
        encoded = self.tokenizer(pairs, padding=True, truncation=True, return_tensors="pt", max_length=512)
        encoded = {k: v.to(self.device) for k, v in encoded.items()}

        with torch.no_grad():
            scores = self.model(**encoded).logits.squeeze(-1)

        sorted_indices = torch.argsort(scores, descending=True)
        return [documents[i] for i in sorted_indices[:top_k]]


COHERE_API_KEY = "fZ5QKQWvnNz535TvbijQPLsDOwUaXuxyxePzkXAz"
reranker_cohere = CohereReranker(COHERE_API_KEY)
# reranker_bge = BGEReranker()