import traceback
from pprint import pprint

import html2text
import requests

# from playwright.sync_api import sync_playwright

from lib.html_util import extract_text, remove_non_content

# from html2text import HTML2Text
# from unstructured.cleaners.core import group_broken_paragraphs
# from unstructured.partition.auto import partition
# from langchain.text_splitter import RecursiveCharacterTextSplitter
# from langchain.document_loaders import AsyncHtmlLoader, AsyncChromiumLoader
# from langchain.document_transformers import Html2TextTransformer


def request_content(url):

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    try:
        response = requests.get(
            url, headers=headers
        )  # verify=False, allow_redirects=True
        response.raise_for_status()  # This will raise an HTTPError if the HTTP request returned an unsuccessful status code

        print(f"Successfully scraped {url}")
        html = str(response.text)
        return html

    except requests.RequestException as e:
        error_report = f"An error occurred while trying to fetch {url}: {e}"
        print(error_report)
        return None


def download_text_content(url):
    html = request_content(url)
    html = remove_non_content(html)
    text = extract_text(html)
    return text


# def request_content_with_playwright(url):
#     """
#     Retrieve all links from the given URL using playwright.

#     Parameters:
#     - url (str): The URL to extract links from.

#     Returns:
#     - list: A list of (href, display_text) tuples representing the links.
#     """
#     with sync_playwright() as playwright:
#         browser = playwright.chromium.launch()
#         context = browser.new_context(
#             user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
#         )
#         page = context.new_page()
#         page.goto(url)

#         # Get page content
#         page_content = page.content()
#         browser.close()

#         return page_content


# def download_text(webpages, task: WebSearchTask):

#     for webpage in webpages:
#         url = webpage["url"]

#         task.submit_log(f"Downloading {url}...")

#         webpage["content"] = {
#             "full_page": {
#                 "text": extract_text(request_content(url), ignore_links=True)
#             }
#         }

#     return webpages

# urls = [webpage["url"] for webpage in webpages]

# # Now we asynchronously grab the text for every url

# # Taken from:
# # https://python.langchain.com/docs/use_cases/web_scraping

# for url in urls:
#     task.submit_log(f"Downloading content for {url}...")

# loader = AsyncHtmlLoader(urls)
# docs = loader.load()

# # loader = WebBaseLoader("https://lilianweng.github.io/posts/2023-06-23-agent/") # What is the difference between all these?
# # docs = loader.load()

# # loader = AsyncChromiumLoader(urls) # Does this use playwright? What does this do compared to AsyncHtmlLoader?
# # docs = loader.load()

# html2text = Html2TextTransformer()
# docs = html2text.transform_documents(docs)

# for url in urls:
#     task.submit_log(f"Content for {url} transformed to text.")

# # Now we add the text obtained from each url into the corresponding webpage dict under "text"
# for doc in docs:
#     url = doc.metadata["source"]
#     text = doc.page_content

#     for webpage in webpages:
#         if webpage["url"] == url:
#             webpage["content"] = {"full_page": {"text": text}}

#     task.submit_completed_site(url)

# return webpages
