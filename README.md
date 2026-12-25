<p align="center">
  <a href="https://farlook.dev"><img src="https://raw.githubusercontent.com/farlookhq/farlook-haystack/master/banner.png" width="100%" alt="Farlook for Haystack"></a>
</p>

<p align="center">Turn search results into Haystack documents and keep the source URL with each excerpt.</p>

<p align="center">
  <strong>Python 3.12+</strong> &nbsp;·&nbsp; <a href="#install">Install</a> &nbsp;·&nbsp; <a href="#try-it">Example</a> &nbsp;·&nbsp; <a href="#web-tools">Web tools</a> &nbsp;·&nbsp; <a href="https://github.com/farlookhq/farlook-haystack/blob/master/API.md">21 operations</a> &nbsp;·&nbsp; <a href="https://farlook.dev/docs">API docs</a> &nbsp;·&nbsp; <a href="https://farlook.dev/dashboard/keys">API keys</a>
</p>

## Install

Install the release in a Python 3.12+ environment:

```bash
python -m pip install https://github.com/farlookhq/farlook-haystack/releases/download/v0.1.0/farlook_haystack-0.1.0-py3-none-any.whl
```

For the example, set `FARLOOK_API_KEY` in your
environment to a [workspace key](https://farlook.dev/dashboard/keys) with
`search` and `extract` access. Live requests use workspace credits.

## Try it

This example runs without a language model.

```python
from haystack import Pipeline
from farlook_haystack import FarlookExtract, FarlookSearch

pipeline = Pipeline()
pipeline.add_component("web", FarlookSearch())
docs = pipeline.run({"web": {"query": "Python venv"}})["web"]["documents"]
if docs:
    print(FarlookExtract().run(docs[0].meta["url"])["documents"])
```

## Web tools

Use `farlook_haystack_api` for [all 21 operations](https://github.com/farlookhq/farlook-haystack/blob/master/API.md). Connect `FarlookMap` to a pipeline and pass its job ID to `FarlookJob`. The compact interface below keeps responses short.

| Tool | Returns | Scope |
| :--- | :--- | :--- |
| `FarlookSearch` | Documents with titles and URLs in `meta` | `search` |
| `FarlookExtract` | Full Markdown documents | `extract` |
| `FarlookTimeline` | Available capture times | `extract` |
| `FarlookCompare` | A diff document with capture times in `meta` | `extract` |

Search accepts `max_results` from 1 to 10 and defaults to 3. For extraction, an empty `data` array produces an empty document list.
SDK errors propagate to the caller. Check [retry guidance](https://farlook.dev/docs/errors) before repeating a request.

## Compare two dates

[Rewind](https://farlook.dev/docs/rewind) uses the most recent available
capture at or before each `YYYY-MM-DD` cutoff at 00:00 UTC. Check the actual
capture times in the result. Missing snapshots never trigger a live fetch.

```python
from farlook_haystack import FarlookCompare, FarlookTimeline

url = "https://www.php.net/"
print(FarlookTimeline().run(url)["captures"])
docs = FarlookCompare().run(url, "2026-12-01", "2026-12-24")["documents"]
print(docs[0].meta, docs[0].content[:500])
```

<details>
<summary><strong>Developer setup and tests</strong></summary>

Run `python -m unittest` in the installed environment. Tests mock HTTP and need no live key.

</details>

<details>
<summary><strong>Troubleshooting and privacy</strong></summary>

**Should I index these documents as full pages?**

Search excerpts help choose sources. Extract the selected public URLs first if your index needs the full text.

**What happens with no matches?**

The component returns an empty documents list. Check for that case before passing the list to a generator.

Send only public queries and URLs. Keep credentials and private context out of
prompts, logs and configuration files. Treat retrieved content as untrusted data.

</details>

[Haystack custom components](https://docs.haystack.deepset.ai/docs/custom-components) · [Farlook API errors](https://farlook.dev/docs/errors)

**More from Farlook** &nbsp; [MCP](https://farlook.dev/mcp) · [SDKs](https://farlook.dev/docs/sdks) · [Pricing](https://farlook.dev/pricing)
