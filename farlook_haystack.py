import os
import re
from datetime import date
from urllib.parse import urlsplit

from farlook import Farlook
from haystack import Document, component


@component
class FarlookSearch:
    @component.output_types(documents=list[Document])
    def run(self, query: str, max_results: int = 3):
        return {
            "documents": [
                Document(
                    content=row["content"],
                    meta={"title": row["title"], "url": row["url"]},
                )
                for row in _search(query, max_results)
            ]
        }


@component
class FarlookExtract:
    @component.output_types(documents=list[Document])
    def run(self, url: str):
        return {
            "documents": [
                Document(content=row["content"]["markdown"], meta={"url": row["url"]})
                for row in _extract(url)
            ]
        }


def _web():
    return Farlook(os.environ["FARLOOK_API_KEY"], "https://farlook.dev")


def _search(query: str, max_results: int = 3):
    if not query.strip():
        raise ValueError("A public query is required")
    if type(max_results) is not int or not 1 <= max_results <= 10:
        raise ValueError("max_results must be an integer from 1 to 10")
    return _web().search(query.strip(), max_results=max_results)["results"]


def _extract(url: str):
    url = _public_url(url)
    return _web().extract(url, formats=["markdown"])["data"]


def _public_url(url: str) -> str:
    value = url.strip()
    parsed = urlsplit(value)
    if (
        parsed.scheme not in ("https", "http")
        or not parsed.hostname
        or parsed.username is not None
    ):
        raise ValueError("Use a public HTTP(S) URL without credentials")
    return value


def _cutoff(value: str):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("Use a YYYY-MM-DD date")
    return date.fromisoformat(value)


def _timeline(url: str) -> list[str]:
    url = _public_url(url)
    return _web().rewind(url, formats=["timeline"])["timeline"]


def _compare(url: str, start: str, end: str) -> dict[str, str]:
    url = _public_url(url)
    if _cutoff(start) >= _cutoff(end):
        raise ValueError("The second cutoff must be later than the first")
    page = _web().rewind(url, snapshot_as_of=start, compare_as_of=end, formats=["diff"])
    return {key: page[key] for key in ("url", "from", "to", "diff")}


@component
class FarlookTimeline:
    @component.output_types(captures=list[str])
    def run(self, url: str):
        return {"captures": _timeline(url)}


@component
class FarlookCompare:
    @component.output_types(documents=list[Document])
    def run(self, url: str, start: str, end: str):
        page = _compare(url, start, end)
        return {"documents": [Document(content=page.pop("diff"), meta=page)]}
