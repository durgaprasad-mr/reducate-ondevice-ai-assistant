import sys; sys.path.insert(0,"src")
from assistant import Index,answer,tokens
PAGES=["Machine learning uses regression and classification. "*5,
       "Cloud architecture covers compute and storage services. "*5]
def test_tokens(): assert "machine" in tokens("Machine Learning!")
def test_retrieval_page():
    idx=Index(PAGES); hits=idx.search("machine learning regression")
    assert hits and hits[0]["page"]==1
def test_not_in_document_gate():
    idx=Index(PAGES); r=answer(idx,None,"quantum teleportation zebra xylophone")
    assert r["answer"]=="NOT_IN_DOCUMENT"
def test_citations_present():
    idx=Index(PAGES); r=answer(idx,None,"cloud architecture storage")
    assert 2 in r["citations"]
