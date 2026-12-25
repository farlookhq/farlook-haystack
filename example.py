from farlook_haystack import FarlookExtract, FarlookSearch
from haystack import Pipeline

pipeline = Pipeline()
pipeline.add_component("web", FarlookSearch())
docs = pipeline.run({"web": {"query": "Python venv"}})["web"]["documents"]
if docs:
    print(FarlookExtract().run(docs[0].meta["url"])["documents"])
