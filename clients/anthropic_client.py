import os
import json
import time
from typing import Type, Union, Optional, List
from collections import deque
from pprint import pprint
from datetime import datetime, timedelta
from threading import Lock

from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

from anthropic import Anthropic, AsyncAnthropic
from pydantic import BaseModel

from config import ANTHROPIC_API_KEY


class RequestInfo(BaseModel):
    timestamp: datetime
    token_count: int
    model: str


class AsyncAnthropicClient:
    def __init__(self):
        api_key = ANTHROPIC_API_KEY
        self.anthropic = AsyncAnthropic(api_key=api_key)

        if not api_key:
            raise ValueError("API key is required to use the AsyncAnthropicClient.")

        self.request_lock = Lock()
        self.requests = []

        # Rate limits for each model, 0.85 as fudge factor because of uncertainty of token count
        self.rate_limits = {
            "claude-3-opus-20240229": {"rpm": 2000, "tpm": 80000 * 0.85},
            "claude-3-5-sonnet-20240620": {"rpm": 2000, "tpm": 160000 * 0.85},
            "claude-3-sonnet-20240229": {"rpm": 2000, "tpm": 160000 * 0.85},
            "claude-3-haiku-20240307": {"rpm": 2000, "tpm": 200000 * 0.85},
        }

    def _calculate_wait_time(self, token_count: int, model: str) -> float:
        with self.request_lock:
            current_time = datetime.now()
            one_minute_ago = current_time - timedelta(minutes=1)
            self.requests = [
                req for req in self.requests if req.timestamp > one_minute_ago
            ]

            model_requests = [req for req in self.requests if req.model == model]
            total_tokens_last_minute = sum(req.token_count for req in model_requests)
            remaining_tokens = self.rate_limits[model]["tpm"] - total_tokens_last_minute

            if (
                remaining_tokens >= token_count
                and len(model_requests) < self.rate_limits[model]["rpm"]
            ):
                return 0
            else:
                wait_time_tokens = 0
                total_tokens = 0
                for req in model_requests:
                    total_tokens += req.token_count
                    if total_tokens + token_count > self.rate_limits[model]["tpm"]:
                        wait_until_tokens = req.timestamp + timedelta(seconds=60)
                        wait_time_tokens = max(
                            0, (wait_until_tokens - current_time).total_seconds()
                        )
                        break

                wait_time_requests = 0
                if len(model_requests) >= self.rate_limits[model]["rpm"]:
                    oldest_request = model_requests[0]
                    wait_until_requests = oldest_request.timestamp + timedelta(
                        seconds=60
                    )
                    wait_time_requests = max(
                        0, (wait_until_requests - current_time).total_seconds()
                    )

                return max(wait_time_tokens, wait_time_requests)

    async def count_tokens(self, text: str) -> int:
        """
        Count tokens using Claude's message API
        """
        try:
            message = await self.anthropic.messages.create(
                messages=[{"role": "user", "content": text}],
                model="claude-3-haiku-20240307",
                max_tokens=0,
            )
            return message.usage.input_tokens
        except Exception as e:
            # Fallback method if token counting fails
            # Rough estimate: ~4 characters per token
            return len(text) // 4

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        retry=retry_if_exception_type((ValueError, json.JSONDecodeError)),
    )
    async def prompt(
        self,
        text: str,
        model: str = "claude-3-haiku-20240307",
        max_tokens: int = 1024,
        temperature: float = 0,
        json_mode: bool = False,
        datamodel: Type[BaseModel] = None,
    ) -> Union[str, dict, BaseModel]:
        if model == "haiku":
            model = "claude-3-haiku-20240307"
        elif model == "sonnet":
            model = "claude-3-5-sonnet-20240620"
        elif model == "opus":
            model = "claude-3-opus-20240229"

        if model not in self.rate_limits:
            raise ValueError(f"Unsupported model: {model}")

        input_tokens = await self.count_tokens(text)
        estimated_output_tokens = max_tokens  # Worst-case scenario
        total_tokens = input_tokens + estimated_output_tokens

        wait_time = self._calculate_wait_time(total_tokens, model)
        if wait_time > 0:
            time.sleep(wait_time)

        if json_mode or datamodel:
            text = (
                text
                + "\nYour response must begin with { and end with }. In general your response must be correctly formulated so that it can be parsed into a valid JSON dictionary. Make sure to include a comma where appropriate so the JSON is parsed correctly. Also double quote any string values."
            )

        message = await self.anthropic.messages.create(
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": text}],
            model=model,
            temperature=temperature,
        )

        with self.request_lock:
            self.requests.append(
                RequestInfo(
                    timestamp=datetime.now(),
                    token_count=message.usage.input_tokens
                    + message.usage.output_tokens,
                    model=model,
                )
            )

        haiku_cost = (
            0.25 * message.usage.input_tokens / 1000000
            + 1.25 * message.usage.output_tokens / 1000000
        )

        sonnet_cost = (
            3.0 * message.usage.input_tokens / 1000000
            + 15 * message.usage.output_tokens / 1000000
        )

        opus_cost = (
            15.0 * message.usage.input_tokens / 1000000
            + 75 * message.usage.output_tokens / 1000000
        )

        # print(
        #     f"Input tokens: {message.usage.input_tokens}, Output tokens: {message.usage.output_tokens}, Haiku: ${haiku_cost:.6f}, Sonnet: ${sonnet_cost:.4f}, Opus: ${opus_cost:.4f}"
        # )

        response = message.content[0].text

        if json_mode or datamodel:
            response = response.replace("{{", "{").replace("}}", "}")
            response = self.parse_json(response)

        if datamodel:
            response = datamodel(**response)

        return response

    def parse_json(self, text: str) -> Union[BaseModel, dict]:
        try:
            start_index = text.index("{")
            end_index = text.rindex("}") + 1
            json_str = text[start_index:end_index]
            json_dict = json.loads(json_str)
            return json_dict
        except (ValueError, json.JSONDecodeError) as e:
            print(text)
            raise ValueError(f"Error parsing JSON from text: {e}")


class AnthropicClient:
    def __init__(self):
        api_key = ANTHROPIC_API_KEY
        self.anthropic = Anthropic(api_key=api_key)

        if not api_key:
            raise ValueError("API key is required to use the AnthropicClient.")

        self.request_lock = Lock()
        self.requests = []

        # Rate limits for each model, 0.85 as fudge factor because of uncertainty of token count
        self.rate_limits = {
            "claude-3-opus-20240229": {"rpm": 2000, "tpm": 80000 * 0.85},
            "claude-3-5-sonnet-20240620": {"rpm": 2000, "tpm": 160000 * 0.85},
            "claude-3-sonnet-20240229": {"rpm": 2000, "tpm": 160000 * 0.85},
            "claude-3-haiku-20240307": {"rpm": 2000, "tpm": 200000 * 0.85},
        }

    def _calculate_wait_time(self, token_count: int, model: str) -> float:
        with self.request_lock:
            current_time = datetime.now()
            one_minute_ago = current_time - timedelta(minutes=1)
            self.requests = [
                req for req in self.requests if req.timestamp > one_minute_ago
            ]

            model_requests = [req for req in self.requests if req.model == model]
            total_tokens_last_minute = sum(req.token_count for req in model_requests)
            remaining_tokens = self.rate_limits[model]["tpm"] - total_tokens_last_minute

            if (
                remaining_tokens >= token_count
                and len(model_requests) < self.rate_limits[model]["rpm"]
            ):
                return 0
            else:
                wait_time_tokens = 0
                total_tokens = 0
                for req in model_requests:
                    total_tokens += req.token_count
                    if total_tokens + token_count > self.rate_limits[model]["tpm"]:
                        wait_until_tokens = req.timestamp + timedelta(seconds=60)
                        wait_time_tokens = max(
                            0, (wait_until_tokens - current_time).total_seconds()
                        )
                        break

                wait_time_requests = 0
                if len(model_requests) >= self.rate_limits[model]["rpm"]:
                    oldest_request = model_requests[0]
                    wait_until_requests = oldest_request.timestamp + timedelta(
                        seconds=60
                    )
                    wait_time_requests = max(
                        0, (wait_until_requests - current_time).total_seconds()
                    )

                return max(wait_time_tokens, wait_time_requests)

    def count_tokens(self, text: str) -> int:
        """
        Count tokens using Claude's message API
        """
        try:
            message = self.anthropic.messages.create(
                messages=[{"role": "user", "content": text}],
                model="claude-3-haiku-20240307",
                max_tokens=0,
            )
            return message.usage.input_tokens
        except Exception as e:
            # Fallback method if token counting fails
            # Rough estimate: ~4 characters per token
            return len(text) // 4

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        retry=retry_if_exception_type((ValueError, json.JSONDecodeError)),
    )
    def prompt(
        self,
        text: str,
        model: str = "claude-3-haiku-20240307",
        max_tokens: int = 1024,
        temperature: float = 0,
        json_mode: bool = False,
        datamodel: Type[BaseModel] = None,
    ) -> Union[str, dict, BaseModel]:
        if model == "haiku":
            model = "claude-3-haiku-20240307"
        elif model == "sonnet":
            model = "claude-3-5-sonnet-20240620"
        elif model == "opus":
            model = "claude-3-opus-20240229"

        if model not in self.rate_limits:
            raise ValueError(f"Unsupported model: {model}")

        input_tokens = self.count_tokens(text)
        estimated_output_tokens = max_tokens  # Worst-case scenario
        total_tokens = input_tokens + estimated_output_tokens

        wait_time = self._calculate_wait_time(total_tokens, model)
        if wait_time > 0:
            time.sleep(wait_time)

        if json_mode or datamodel:
            text = (
                text
                + "\nYour response must begin with { and end with }. In general your response must be correctly formulated so that it can be parsed into a valid JSON dictionary. Make sure to include a comma where appropriate so the JSON is parsed correctly. Also double quote any string values."
            )

        message = self.anthropic.messages.create(
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": text}],
            model=model,
            temperature=temperature,
        )

        with self.request_lock:
            self.requests.append(
                RequestInfo(
                    timestamp=datetime.now(),
                    token_count=message.usage.input_tokens
                    + message.usage.output_tokens,
                    model=model,
                )
            )

        haiku_cost = (
            0.25 * message.usage.input_tokens / 1000000
            + 1.25 * message.usage.output_tokens / 1000000
        )

        sonnet_cost = (
            3.0 * message.usage.input_tokens / 1000000
            + 15 * message.usage.output_tokens / 1000000
        )

        opus_cost = (
            15.0 * message.usage.input_tokens / 1000000
            + 75 * message.usage.output_tokens / 1000000
        )

        # print(
        #     f"Input tokens: {message.usage.input_tokens}, Output tokens: {message.usage.output_tokens}, Haiku: ${haiku_cost:.6f}, Sonnet: ${sonnet_cost:.4f}, Opus: ${opus_cost:.4f}"
        # )

        response = message.content[0].text

        if json_mode or datamodel:
            response = response.replace("{{", "{").replace("}}", "}")
            response = self.parse_json(response)

        if datamodel:
            response = datamodel(**response)

        return response

    def parse_json(self, text: str) -> Union[BaseModel, dict]:
        try:
            start_index = text.index("{")
            end_index = text.rindex("}") + 1
            json_str = text[start_index:end_index]
            json_dict = json.loads(json_str)
            return json_dict
        except (ValueError, json.JSONDecodeError) as e:
            print(text)
            raise ValueError(f"Error parsing JSON from text: {e}")
