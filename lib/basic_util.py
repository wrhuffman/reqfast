from time import time
import re
from functools import lru_cache


def tic():
    return time()


def toc(t):
    return time() - t


def mark_time(t: float, message):
    print(f"{message} in {toc(t):.2f} seconds.")


def group_list(lst, n):
    """
    Groups elements of a list (or str) into sublists of N elements each.

    Args:
    lst (Union[str, list]): The list to be grouped.
    n (int): The number of elements per group.

    Returns:
    list of input type: A new list where each sublist contains up to N elements from the original list.
                   The final sublist may have fewer than N elements if the original list's length
                   is not a multiple of N.

    Example:
    >>> group_list([1, 2, 3, 4, 5, 6, 7], 3)
    [[1, 2, 3], [4, 5, 6], [7]]
    """
    return [list(lst[i : i + n]) for i in range(0, len(lst), n)]


def remove_links_and_emails(text):
    # Remove URLs (http, https, www)
    text = re.sub(r"https?://\S+|www\.\S+", "", text)

    # Remove email addresses
    text = re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "", text)

    # Remove extra whitespace and newlines
    text = re.sub(r"\n\s*\n", "\n", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text
