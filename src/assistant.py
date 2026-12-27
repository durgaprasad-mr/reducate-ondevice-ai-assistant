"""On-device syllabus QA: TF-IDF retrieval + local SLM (llama.cpp GGUF or Ollama).
No paid API, no cloud model. Extractive fallback is clearly labelled."""
import argparse, json, math, os, re, time, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

STOP=set("the a an and or of to in is are for with on by as at from be this that it its what which who whom name list two how does do did can could should would must syllabus document programme program course courses semester".split())
def tokens(s): return [t for t in re.findall(r"[a-z0-9]+",s.lower()) if t not in STOP and len(t)>1]

class Index:
    def __init__(self,pages,chunk_words=180,overlap=40):
        self.chunks=[]
        for pno,text in enumerate(pages,1):
            words=re.sub(r"\s+"," ",text).split()
            step=max(1,chunk_words-overlap)
            for i in range(0,max(1,len(words)),step):
                chunk=" ".join(words[i:i+chunk_words])
                if len(chunk)>80: self.chunks.append({"page":pno,"text":chunk})
                if i+chunk_words>=len(words): break
        self.df=Counter(); self.tf=[]
        for c in self.chunks:
            tf=Counter(tokens(c["text"])); self.tf.append(tf)
            for t in tf: self.df[t]+=1
        self.N=len(self.chunks)
    def search(self,q,k=4):
        qt=Counter(tokens(q)); scores=[]
        for idx,tf in enumerate(self.tf):
            s=0.0
            for t,c in qt.items():
                if t in tf:
                    idf=math.log((self.N+1)/(self.df[t]+1))+1
                    s+=c*(1+math.log(tf[t]))*idf*idf
            # phrase bonus
            if q.lower()[:40] in self.chunks[idx]["text"].lower(): s+=5
            scores.append((s,idx))
        scores.sort(reverse=True)
        out=[]; seen=set()
        for s,i in scores:
            pg=self.chunks[i]["page"]
            if s>0 and pg not in seen:
                seen.add(pg); out.append({**self.chunks[i],"score":round(s,3)})
            if len(out)>=k: break
        return out

def load_pages(pdf):
    from pypdf import PdfReader
    return [(p.extract_text() or "") for p in PdfReader(str(pdf)).pages]

PROMPT="""You are a syllabus assistant. Answer ONLY from the passages below.
If the passages do not contain the answer, reply exactly: NOT_IN_DOCUMENT
Be concise (2-4 sentences). Cite pages like [p.44].

Passages:
{ctx}

Question: {q}
Answer:"""

class LocalModel:
    """llama.cpp GGUF if MODEL_PATH set/exists, else Ollama localhost, else None."""
    def __init__(self,model_path=None,ollama_model="qwen2.5:1.5b"):
        self.kind=None; self.llm=None; self.ollama_model=ollama_model
        mp=model_path or os.environ.get("MODEL_PATH","models/qwen2.5-0.5b-instruct-q4_k_m.gguf")
        if Path(mp).exists():
            from llama_cpp import Llama
            self.llm=Llama(model_path=str(mp),n_ctx=1536,n_threads=4,verbose=False)
            self.kind=f"llama.cpp GGUF {Path(mp).name}"
        else:
            try:
                urllib.request.urlopen("http://localhost:11434/api/tags",timeout=2)
                self.kind=f"Ollama {ollama_model}"
            except Exception: pass
    def generate(self,prompt):
        if self.llm:
            out=self.llm.create_chat_completion(
                messages=[{"role":"system","content":"Answer only from the passages. Be concise. Cite pages."},
                          {"role":"user","content":prompt}],
                max_tokens=110,temperature=0.1)
            return out["choices"][0]["message"]["content"].strip()
        if self.kind and self.kind.startswith("Ollama"):
            req=urllib.request.Request("http://localhost:11434/api/generate",
                data=json.dumps({"model":self.ollama_model,"prompt":prompt,"stream":False,
                "options":{"temperature":0.1,"num_predict":180}}).encode(),
                headers={"Content-Type":"application/json"})
            with urllib.request.urlopen(req,timeout=180) as r:
                return json.loads(r.read())["response"].strip()
        return None

def answer(index,model,q,k=4,threshold=2.0):
    t0=time.time(); hits=index.search(q,k)
    if not hits or hits[0]["score"]<threshold:
        return {"answer":"NOT_IN_DOCUMENT","citations":[],"hits":hits,"mode":"retrieval-gate",
                "seconds":round(time.time()-t0,3)}
    ctx="\n\n".join(f"[p.{h['page']}] {h['text'][:750]}" for h in hits)
    gen=model.generate(PROMPT.format(ctx=ctx,q=q)) if model else None
    if gen:
        mode=model.kind
        ans=gen
    else:
        mode="EXTRACTIVE_FALLBACK (no local model found)"
        ans=hits[0]["text"][:600]
    return {"answer":ans,"citations":sorted({h["page"] for h in hits}),"hits":hits,
            "mode":mode,"seconds":round(time.time()-t0,3)}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--pdf",default="data/syllabus.pdf")
    ap.add_argument("--model",default=None)
    ap.add_argument("--chunk-words",type=int,default=320)
    ap.add_argument("--top-k",type=int,default=2)
    ap.add_argument("question",nargs="+")
    a=ap.parse_args()
    idx=Index(load_pages(a.pdf),chunk_words=a.chunk_words)
    model=LocalModel(a.model)
    r=answer(idx,model," ".join(a.question),k=a.top_k)
    print(r["answer"]); print("\nCitations:",r["citations"],"| mode:",r["mode"],"|",r["seconds"],"s")
    for h in r["hits"]: print(f"  [p.{h['page']}] score={h['score']} {h['text'][:160]}...")
if __name__=="__main__": main()
