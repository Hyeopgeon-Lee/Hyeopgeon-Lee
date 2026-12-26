from pathlib import Path
import html, json, subprocess
ROOT=Path(__file__).resolve().parents[1]
data=[
    ("apache/spark",61793,"Apache Spark","SQL optimizer · Correlated subqueries","spark.png"),
    ("apache/airflow",79758,"Apache Airflow","ADBC connection autocommit","airflow.svg"),
    ("apache/arrow",56370,"Apache Arrow","Flight RPC · IPC compression options","arrow.png"),
    ("pandas-dev/pandas",73220,"pandas","JSON · Floating-point dtype preservation","pandas.svg"),
    ("huggingface/sentence-transformers",4745,"Sentence Transformers","DDP · Loss-owned weight synchronization","sentence-transformers.png"),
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
    for repo,n,name,summary,logo in data:
        d=api(f"repos/{repo}/pulls/{n}")
        if d["user"]["login"].casefold()!="hyeopgeon-lee" or d["number"]!=n: raise ValueError("Unexpected PR identity")
        if d.get("merged"): state,color="Merged","#276749"
        elif d["state"]=="open" and d.get("draft"): state,color="Draft","#475569"
        elif d["state"]=="open": state,color="Under Review","#1D4ED8"
        elif d["state"]=="closed": state,color="Closed","#52525B"
        else: raise ValueError("Unexpected PR state")
        key=repo.rsplit("/",1)[-1]
        badges[key]=svg_badge(state,color)
        rows.append(f'| <img src="assets/logos/{key}-card.png" alt="{esc(name)}" width="105"> | **[{name} #{n}]({d["html_url"]})**<br>{summary} | [![{state}](assets/badges/{key}.svg)]({d["html_url"]}) |')
    prs=count("is:pr is:public author:Hyeopgeon-Lee")
    merged=count("is:pr is:public is:merged author:Hyeopgeon-Lee")
    commits=count("is:public author:Hyeopgeon-Lee","commits")
    assert merged<=prs and commits>=0
    # Only public search results, never private repo information.
    activity=f"""| Public pull requests | Merged public PRs | Public commits indexed by GitHub |
| :---: | :---: | :---: |
| **{prs:,}** | **{merged:,}** | **{commits:,}** |

[Public PR history](https://github.com/search?q=is%3Apr+is%3Apublic+author%3AHyeopgeon-Lee&type=pullrequests) · [Public commit history](https://github.com/search?q=author%3AHyeopgeon-Lee+is%3Apublic&type=commits)

Public search totals include personal repositories."""
    table="| Project | Contribution | Status |\n| :--- | :--- | :---: |\n"+"\n".join(rows)
    original=(ROOT/"README.md").read_text(encoding="utf-8")
    revised=section(original,"<!-- OSS:START -->","<!-- OSS:END -->",table)
    revised=section(revised,"<!-- ACTIVITY:START -->","<!-- ACTIVITY:END -->",activity)
    for key,value in badges.items(): (ROOT/"assets"/"badges"/f"{key}.svg").write_text(value)
    (ROOT/"README.md").write_text(revised,encoding="utf-8")
    print(f"Checked {len(rows)} upstream PRs; public PRs={prs}, merged={merged}, indexed commits={commits}.")
if __name__=="__main__": main()
