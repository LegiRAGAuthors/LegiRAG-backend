import cohere
from abc import ABC, abstractmethod
from typing import List, Dict


class BaseReranker(ABC):
    @abstractmethod
    def rerank(self, query: str, documents: List[str], top_k: int) -> List[str]:
        pass

class CohereReranker(BaseReranker):
    def __init__(self, api_key: str, model: str = "rerank-v3.5"):
        self.client = cohere.Client(api_key)
        self.model = model

    def rerank(self, query: str, documents: List[str], top_k: int) -> List[str]:
        response = self.client.rerank(
            model=self.model,
            query=query,
            documents=documents,
            top_n=top_k
        )
        print(response.results)
        # 用返回的 index 按顺序取原文
        reranked_docs = []
        for result in response.results:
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

    def rerank(self, query: str, documents: List[str], top_k: int) -> List[str]:
        pairs = [[query, doc] for doc in documents]
        encoded = self.tokenizer(pairs, padding=True, truncation=True, return_tensors="pt", max_length=512)
        encoded = {k: v.to(self.device) for k, v in encoded.items()}

        with torch.no_grad():
            scores = self.model(**encoded).logits.squeeze(-1)

        sorted_indices = torch.argsort(scores, descending=True)
        return [documents[i] for i in sorted_indices[:top_k]]


COHERE_API_KEY = "R9YObIm9cAkVUbG2lezZFsR1sSJOMDTIcMMl2taH"
reranker_cohere = CohereReranker(COHERE_API_KEY)
# reranker_bge = BGEReranker()