from pathlib import Path
import html, json, subprocess
import profile_cards
ROOT=Path(__file__).resolve().parents[1]
data=[
    ("apache/spark",61793,"Apache Spark","SQL optimizer","spark-card.png"),
    ("apache/airflow",79758,"Apache Airflow","ADBC connection handling","airflow-card.png"),
    ("apache/arrow",56370,"Apache Arrow","Flight IPC compression","arrow-card.png"),
    ("pandas-dev/pandas",73220,"pandas","JSON numeric dtypes","pandas-card.png"),
    ("huggingface/sentence-transformers",4745,"Sentence Transformers","DDP loss synchronization","sentence-transformers-card.png"),
    ("vllm-project/vllm",78164,"vLLM","MoE RMSNorm overflow","vllm-card.png"),
    ("triton-lang/triton",13435,"Triton","Gluon layout inference","triton-card.png"),
    # Official project logo: https://onnxruntime.ai/images/ONNX-Runtime-logo.png
    ("microsoft/onnxruntime",35078,"ONNX Runtime","CUDA Resize ROI cache","onnxruntime-card.png"),
]
def api(*args):
    return json.loads(subprocess.check_output(["gh","api",*args],text=True))
def count(q,kind="issues"):
    d=api("search/"+kind,"--method","GET","-f","q="+q,"-f","per_page=1")
    if d.get("incomplete_results"):
        raise RuntimeError("GitHub search returned incomplete results")
    return int(d["total_count"])
def esc(s): return html.escape(s,quote=True)
def svg_badge(label, color="#1E40AF"):
    w=max(78, 20+round(len(label)*7.25))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="28" role="img" aria-label="{esc(label)}"><rect x=".5" y=".5" width="{w-1}" height="27" rx="5" fill="{color}" stroke="#FFFFFF" stroke-opacity=".11"/><text x="{w/2}" y="18.6" text-anchor="middle" fill="#FFF" font-family="Verdana,Arial,sans-serif" font-size="11" font-weight="600">{esc(label)}</text></svg>\n'
def section(text, begin,end, body):
    if text.count(begin)!=1 or text.count(end)!=1: raise ValueError("section markers missing/duplicated")
    a,b=text.split(begin)
    _,c=b.split(end)
    return a+begin+"\n"+body.strip()+"\n"+end+c
def main():
    rows=[]
    badges={}
    cards={"profile-banner": profile_cards.hero}
    for repo,n,name,summary,logo in data:
        d=api(f"repos/{repo}/pulls/{n}")
        if d["user"]["login"].casefold()!="hyeopgeon-lee" or d["number"]!=n: raise ValueError("Unexpected PR identity")
        if d.get("merged"): state,color="Merged","#276749"
        elif d["state"]=="open" and d.get("draft"): state,color="Draft","#475569"
        elif d["state"]=="open": state,color="Open · Under Review","#1D4ED8"
        elif d["state"]=="closed": state,color="Closed","#52525B"
        else: raise ValueError("Unexpected PR state")
        key=repo.rsplit("/",1)[-1]
        badges[key]=svg_badge(state,color)
        url=f"https://github.com/{repo}/pull/{n}"
        if d["html_url"] != url: raise ValueError("Unexpected PR URL")
        cards[key] = profile_cards.card(name,summary,f"#{n}",logo,state,root=ROOT)
        alt=f"{name} #{n} — {state}: {summary}"
        rows.append(f'<a href="{url}"><img src="assets/cards/{key}.svg" width="300" alt="{esc(alt)}"></a>')
    prs=count("is:pr is:public author:Hyeopgeon-Lee")
    merged=count("is:pr is:public is:merged author:Hyeopgeon-Lee")
    commits=count("is:public author:Hyeopgeon-Lee","commits")
    assert merged<=prs and commits>=0
    # Only public search results, never private repo information.
    cards["activity-stats"]=profile_cards.stats(prs,merged,commits)
    activity=f'<img src="assets/cards/activity-stats.svg" width="620" alt="{prs:,} public PRs · {merged:,} merged PRs · {commits:,} indexed public commits. Includes personal repositories.">'
    contributions="<p>"+" ".join(rows)+"</p>"
    original=(ROOT/"README.md").read_text(encoding="utf-8")
    revised=section(original,"<!-- OSS:START -->","<!-- OSS:END -->",contributions)
    revised=section(revised,"<!-- ACTIVITY:START -->","<!-- ACTIVITY:END -->",activity)
    for key,value in badges.items(): (ROOT/"assets"/"badges"/f"{key}.svg").write_text(value)
    (ROOT/"assets"/"cards").mkdir(exist_ok=True)
    for key,value in cards.items(): (ROOT/"assets"/"cards"/f"{key}.svg").write_text(value,encoding="utf-8")
    (ROOT/"README.md").write_text(revised,encoding="utf-8")
    print(f"Checked {len(rows)} upstream PRs; public PRs={prs}, merged={merged}, indexed commits={commits}.")
if __name__=="__main__": main()
