import csv,json,resource,statistics,sys
sys.path.insert(0,"src")
from assistant import Index,LocalModel,answer,load_pages

def run(chunk_words,top_k,model,questions,pages):
    idx=Index(pages,chunk_words=chunk_words)
    rows=[]
    for q in questions:
        r=answer(idx,model,q["question"],k=top_k)
        ans=r["answer"].lower()
        if q["difficulty"]=="not_in_document":
            correct="not_in_document" in ans; halluc=not correct
        else:
            hits=sum(1 for kw in q["keywords"] if kw.lower() in ans)
            correct=hits>=max(1,len(q["keywords"])//2)
            halluc=("not_in_document" not in ans) and hits==0
        rows.append({**q,"answer":r["answer"],"citations":r["citations"],"mode":r["mode"],
                     "seconds":r["seconds"],"correct":correct,"hallucination":halluc,
                     "top_pages":[h["page"] for h in r["hits"]]})
    n=len(rows)
    return rows,{"chunk_words":chunk_words,"top_k":top_k,
        "accuracy":round(sum(r["correct"] for r in rows)/n,3),
        "avg_seconds":round(statistics.mean(r["seconds"] for r in rows),3),
        "hallucination_rate":round(sum(r["hallucination"] for r in rows)/n,3),
        "peak_memory_mb":round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1)}

if __name__=="__main__":
    pages=load_pages("data/syllabus.pdf")
    qs=json.load(open("eval/questions.json"))
    model=LocalModel()
    print("model:",model.kind)
    base_rows,base=run(320,2,model,qs,pages)      # before: big chunks, top-2
    rows,after=run(180,4,model,qs,pages)          # after: smaller chunks, top-4
    print("BEFORE",base); print("AFTER",after)
    json.dump({"before":base,"after":after,"rows":rows},open("eval/results.json","w"),indent=1)
    with open("eval/evaluation.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["id","difficulty","question","expected","answer","citations","correct","hallucination","seconds","mode"])
        for r in rows: w.writerow([r["id"],r["difficulty"],r["question"],r["expected"],r["answer"],r["citations"],r["correct"],r["hallucination"],r["seconds"],r["mode"]])
