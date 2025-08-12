"""
Additional utilities for interacting with OpenAI API and handling dataframes.
"""

from pprint import pprint
import os
import json
import random
import time
from typing import List, Optional, Union, AsyncGenerator

import openai
import tiktoken
from tenacity import (
    retry,
    retry_if_not_exception_type,
    stop_after_attempt,
    wait_random_exponential,
)

from config import OPENAI_API_KEY

from openai import AsyncOpenAI
from typing import Optional, Union, List


class AsyncOpenAIClient:
    """
    Async version of the OpenAI client for non-blocking API calls.
    """

    def __init__(self) -> None:
        self._openai_api_key = OPENAI_API_KEY
        self.client = AsyncOpenAI(api_key=self._openai_api_key)

    def count_tokens(self, text: str, model: str = "gpt-4") -> int:
        """
        Counts the number of tokens in the input text using the specified language model.
        """
        encoding = tiktoken.encoding_for_model(model)
        tokens = encoding.encode(text)
        return len(tokens)

    async def prompt_stream(
        self,
        prompt: str,
        model: str = "gpt-4o-mini",
        system_prompt: str = "You are a helpful assistant.",
        temperature: float = 0.0,
        max_tokens: int = 256,
        n: int = 1,
        stop: Optional[Union[str, List[str]]] = None,
        presence_penalty: float = 0,
        frequency_penalty: float = 0.1,
    ) -> AsyncGenerator[str, None]:
        """
        Stream responses from the OpenAI chat completion API.
        """
        messages = [
            {"role": "system", "content": f"{system_prompt}"},
            {"role": "user", "content": prompt},
        ]

        stream = await self.client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            n=n,
            stop=stop,
            presence_penalty=presence_penalty,
            frequency_penalty=frequency_penalty,
            stream=True,
            timeout=90,
        )

        async for chunk in stream:
            if chunk.choices[0].delta.content is not None:
                yield chunk.choices[0].delta.content

    async def prompt(
        self,
        prompt: str,
        model: str = "gpt-4o-mini",
        system_prompt: str = "You are a helpful assistant.",
        temperature: float = 0.0,
        max_tokens: int = 256,
        n: int = 1,
        stop: Optional[Union[str, List[str]]] = None,
        presence_penalty: float = 0,
        frequency_penalty: float = 0.1,
        json_mode: bool = False,
    ) -> Optional[str]:
        """
        Async version of the OpenAI chat completion API call.
        """
        if json_mode and "1106" in model:
            response_format = {"type": "json_object"}
        else:
            response_format = None

        messages = [
            {"role": "system", "content": f"{system_prompt}"},
            {"role": "user", "content": prompt},
        ]

        response = await self.client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            n=n,
            stop=stop,
            presence_penalty=presence_penalty,
            frequency_penalty=frequency_penalty,
            response_format=response_format,
            timeout=90,
        )

        answer = response.choices[0].message.content

        if json_mode:
            if "1106" in model:
                answer = json.loads(answer)
            else:
                answer = self.parse_json(answer)

        return answer

    def parse_json(self, text: str) -> dict:
        try:
            start_index = text.index("{")
            end_index = text.rindex("}") + 1
            json_str = text[start_index:end_index]
            return json.loads(json_str)
        except (ValueError, json.JSONDecodeError) as e:
            print(text)
            raise ValueError(f"Error parsing JSON from text: {e}")


class OpenAIClient:
    """
    Original synchronous version of the OpenAI client.
    """

    _openai_api_key: str
    # _openai_api_org: str

    def __init__(
        self,
    ) -> None:
        # self._openai_api_org = os.getenv("OPENAI_API_ORG")
        self._openai_api_key = OPENAI_API_KEY
        self.client = openai.OpenAI(api_key=self._openai_api_key)

    # def format_dataframe_for_llm(self, df: pd.DataFrame) -> str:
    #     """
    #     Formats a string representation of a dataframe for input into llms.
    #     Adds numbers to columns, tokens denoting ends of lines, and replaces blanks with -

    #     Inputs:
    #         df (pd.DataFrame): DataFrame to be formatted.

    #     Returns:
    #         str: String representation of the table with alterations for easier
    #             understanding by llm.
    #     """
    #     table_text = ""  # col_header

    #     cols = df.columns

    #     for _, row in df.iterrows():
    #         row_text = (
    #             ", ".join(
    #                 [
    #                     f"{cols[ci]}: {value if value != '' else '-'}"
    #                     for ci, value in enumerate(row)
    #                 ]
    #             )
    #             + " END ROW\n"
    #         )
    #         table_text += row_text

    #     return table_text

    def count_tokens(self, text: str, model: str = "gpt-4") -> int:
        """
        Counts the number of tokens in the input text using the specified language model.

        Args:
            text (str): The input text for which token count is to be determined.

        Returns:
            int: The total number of tokens in the input text.
        """

        encoding = tiktoken.encoding_for_model(model)

        tokens = encoding.encode(text)

        return len(tokens)

    # @retry(
    #     wait=wait_random_exponential(min=3, max=30),
    #     stop=stop_after_attempt(6),
    #     retry=retry_if_not_exception_type(openai.BadRequestError),
    # )
    def prompt(
        self,
        prompt: str,
        model: str = None,
        system_prompt: str = "You are a helpful assistant.",
        temperature: float = 0.0,
        max_tokens: int = 256,
        n: int = 1,
        stop: Optional[Union[str, List[str]]] = None,
        presence_penalty: float = 0,
        frequency_penalty: float = 0.1,
        json_mode=False,
    ) -> Optional[str]:
        """
        Queries the OpenAI Chat API and returns the generated text.

        Args:
            prompt (str): The user's input prompt.
            model (str): The OpenAI model to use (default is "gpt-3.5-turbo").
            system_prompt (str): The system prompt for context (default is "You are
                a helpful assistant.").
            temperature (float): Controls the randomness of the output (default is 0.0).
            max_tokens (int): Controls the maximum number of tokens in the generated
                text (default is 256).
            n (int): Number of completions to generate (default is 1).
            stop (Union[str, List[str]]): Token(s) at which to stop generation (default is None).
            presence_penalty (float): Controls penalty for introducing new topics (default is 0).
            frequency_penalty (float): Controls penalty for frequently used words (default is 0.1).

        Returns:
            Optional[str]: The generated text, or None if an error occurs.
        """
        # openai.organization = self._openai_api_org
        openai.api_key = self._openai_api_key

        if json_mode and "1106" in model:
            response_format = {"type": "json_object"}
        else:
            response_format = openai._types.NOT_GIVEN

        messages = [
            {"role": "system", "content": f"{system_prompt}"},
            {"role": "user", "content": prompt},
        ]
        timeout_seconds = 90

        response = openai.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            n=n,
            stop=stop,
            presence_penalty=presence_penalty,
            frequency_penalty=frequency_penalty,
            response_format=response_format,
            timeout=timeout_seconds,  # Set the timeout for OpenAI API request
        )

        # Extract best answer from chat completion response.
        answer = response.choices[0].message.content

        # Deserialize answer to python object if needed.
        if json_mode:
            if "1106" in model:
                answer = json.loads(answer)
            else:
                answer = self.parse_json(answer)

        return answer

    def parse_json(self, text: str) -> dict:
        try:
            start_index = text.index("{")
            end_index = text.rindex("}") + 1
            json_str = text[start_index:end_index]
            json_dict = json.loads(json_str)
            return json_dict
        except (ValueError, json.JSONDecodeError) as e:
            print(text)
            raise ValueError(f"Error parsing JSON from text: {e}")

    def transcribe_audio(self, audio_path: str) -> str:
        """
        Transcribes audio file using OpenAI Whisper API.

        Args:
            audio_path (str): Path to the audio file to transcribe

        Returns:
            str: Transcribed text
        """
        print("Transcribing audio with Whisper...")
        with open(audio_path, "rb") as audio_file:
            transcript = self.client.audio.transcriptions.create(
                model="whisper-1", file=audio_file
            )
        print("Transcription complete.")
        return transcript.text


# client = OpenAIClient()

# response = client.prompt(
#     "List advantages of England over France in the 100 years war. First think through your response in a section titled: thinking. Then formulate the second part of your response in a JSON dict with appropriate fields.",
#     model="gpt-4o-mini",
#     max_tokens=1000,
#     json_mode=True,
# )

# pprint(response)
