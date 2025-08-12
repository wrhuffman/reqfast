import os
from typing import Optional, Union, Any, Tuple
from pprint import pprint
import time
from threading import Lock
from datetime import datetime, timedelta
import math

from tenacity import retry, stop_after_attempt, wait_exponential
from pydantic import BaseModel
import numpy as np
import voyageai
from voyageai.object.embeddings import EmbeddingsObject
from clients.anthropic_client import AnthropicClient
from lib.basic_util import group_list
from config import VOYAGE_API_KEY


class RequestInfo(BaseModel):
    timestamp: datetime
    token_count: int


class VoyageClient:
    def __init__(self):
        self.client = voyageai.Client(api_key=VOYAGE_API_KEY, max_retries=1, timeout=20)
        self.requests_per_minute = 300
        self.max_tokens_per_minute = 1000000
        self.request_lock = Lock()
        self.requests: list[RequestInfo] = []
        self.anthropic_client = AnthropicClient()

    def _calculate_wait_time(self, token_count: int) -> float:
        with self.request_lock:
            current_time = datetime.now()
            one_minute_ago = current_time - timedelta(minutes=1)
            self.requests = [
                req for req in self.requests if req.timestamp > one_minute_ago
            ]

            total_tokens_last_minute = sum(req.token_count for req in self.requests)
            remaining_tokens = self.max_tokens_per_minute - total_tokens_last_minute

            if (
                remaining_tokens >= token_count
                and len(self.requests) < self.requests_per_minute
            ):
                return 0
            else:
                wait_time_tokens = 0
                total_tokens = 0
                for req in self.requests:
                    total_tokens += req.token_count
                    if total_tokens + token_count > self.max_tokens_per_minute:
                        wait_until_tokens = req.timestamp + timedelta(seconds=60)
                        wait_time_tokens = max(
                            0, (wait_until_tokens - current_time).total_seconds()
                        )
                        break

                wait_time_requests = 0
                if len(self.requests) >= self.requests_per_minute:
                    oldest_request = self.requests[0]
                    wait_until_requests = oldest_request.timestamp + timedelta(
                        seconds=60
                    )
                    wait_time_requests = max(
                        0, (wait_until_requests - current_time).total_seconds()
                    )

                return max(wait_time_tokens, wait_time_requests)

    def count_tokens(
        self, text_or_texts: Union[str, list[str]], model: str = "voyage-finance-2"
    ) -> int:
        if isinstance(text_or_texts, str):
            texts = [text_or_texts]
        else:
            texts = text_or_texts
        total_tokens = self.client.count_tokens(texts, model=model)
        return total_tokens

    @retry(
        stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    def embed(
        self, text_or_texts: Union[str, list[str]], model: str = "voyage-finance-2"
    ) -> Union[list[float], list[list[float]]]:
        """
        Generate embeddings for text input.

        Args:
            text_or_texts (str | list[str]): Input text or list of texts.

        Returns:
            list[float]: 1D list of floats for a single input string.
            list[list[float]]: 2D list of floats for multiple input strings.
                First dimension corresponds to input string index,
                second dimension represents the embedding values.
        """

        if isinstance(text_or_texts, str):
            texts = [text_or_texts]
        else:
            texts = text_or_texts

        # Truncate to first 2000 chars
        # TODO - Add summarize step.
        texts = [t[:2000] for t in texts]

        # Batch texts into groups of at most 110000 tokens (voyage has a 120000 token limit).
        batches: list[list[str]] = []
        batch: list[str] = []
        tokens_in_batch = 0
        limit = 110000
        for t in texts:
            N_tokens = self.anthropic_client.count_tokens(t)
            if tokens_in_batch + N_tokens > limit:
                batches.append(list(batch))
                batch = [t]
                tokens_in_batch = N_tokens
            else:
                batch.append(t)
                tokens_in_batch += N_tokens
        batches.append(list(batch))

        # Embed batches.
        embeddings: list[list[float]] = []
        for batch in batches:

            total_tokens = self.count_tokens(batch, model)
            wait_time = self._calculate_wait_time(total_tokens) + 0.1
            time.sleep(wait_time)

            with self.request_lock:
                self.requests.append(
                    RequestInfo(timestamp=datetime.now(), token_count=total_tokens)
                )

            result = self.client.embed(batch, model=model)

            embeddings.extend(result.embeddings)

        # If input was a string, return a 1D list of floats.
        if isinstance(text_or_texts, str):
            return embeddings[0]

        return embeddings

    def rerank(
        self,
        query: str,
        documents: list[str],
        model: str = "rerank-2",
        top_n: Optional[int] = None,
    ) -> list[tuple[str, float]]:
        """
        Rerank documents based on their relevance to the query.

        Args:
            query (str): The search query
            documents (list[str]): List of documents to rerank
            model (str): Model to use for reranking, defaults to rerank-2
            top_n (Optional[int]): Number of top results to return. If None, returns all results

        Returns:
            list[tuple[str, float]]: List of (document, score) tuples sorted by relevance score
        """
        if not documents:
            return []

        # Truncate documents to first 2000 chars
        documents = [doc[:2000] for doc in documents]

        # Add small delay for rate limiting
        time.sleep(0.1)

        # Get reranking scores
        results = self.client.rerank(query=query, documents=documents, model=model)

        # Create list of (document, score) tuples using the correct attribute
        scored_docs = [
            (result.document, result.relevance_score) for result in results.results
        ]

        # Sort by score in descending order
        scored_docs.sort(key=lambda x: x[1], reverse=True)

        # Return top_n results if specified
        if top_n is not None:
            scored_docs = scored_docs[:top_n]

        return scored_docs


# voyage_client = VoyageClient()

# text = ["This is a test"]

# embedding = voyage_client.embed(text)

# # print(type(embedding), type(embedding[0]), type(embedding[0][0]))

# print(len(embedding))
