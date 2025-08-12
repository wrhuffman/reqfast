import os
import re


def get_tags(text: str, tag: str) -> list[str]:
    pattern = f"<{tag}>(.*?)</{tag}>"
    matches = re.findall(pattern, text, re.DOTALL)
    return [match.strip() for match in matches]
