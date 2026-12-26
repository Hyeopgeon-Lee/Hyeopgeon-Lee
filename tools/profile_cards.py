"""Light, mobile-friendly graphic cards, generated from verified public records."""
from pathlib import Path
import base64, html
ROOT=Path(__file__).resolve().parents[1]
def data(path):
    m='image/svg+xml' if path.suffix=='.svg' else 'image/png'
    return 'data:'+m+';base64,'+base64.b64encode(path.read_bytes()).decode()

def svg(w,h,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'

def tx(x,y,t,size,fill='#173C5A',weight=500,extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" font-family="Arial, Helvetica, sans-serif" {extra}>{html.escape(t)}</text>'

hero=svg(620,214,'''<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#F8FAFC"/><stop offset="1" stop-color="#E7F3F5"/></linearGradient><pattern id="p" width="23" height="23" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.8" fill="#158F89" opacity=".18"/></pattern></defs><rect width="620" height="214" rx="15" fill="url(#g)"/><rect x="395" width="225" height="214" fill="url(#p)" opacity=".75"/><path d="M 445 184 L 478 138 L 515 163 L 549 93 L 593 119" fill="none" opacity=".65" stroke="#168B85" stroke-width="2"/><path d="M 444 184 L 478 138 L 515 163 L 549 93 L 593 119 L 593 199 L 444 199 Z" fill="#5FC9BC" opacity=".06"/><g fill="#117E78"><circle cx="445" cy="184" r="3"/><circle cx="478" cy="138" r="3"/><circle cx="515" cy="163" r="3"/><circle cx="549" cy="93" r="4"/><circle cx="593" cy="119" r="3"/></g><rect x="28" y="27" width="5" height="17" rx="2.5" fill="#168B85"/>'''
    +tx(43,41,'PROFESSOR  /  SOFTWARE ENGINEER',14,'#146B70',700,'letter-spacing="1.8"')
    +tx(27,102,'Hyeopgeon Lee',49,'#123452',700,'letter-spacing="-1.8"')
    +tx(30,134,'AI  ·  DATA SYSTEMS  ·  CLOUD',18,'#48637B',600,'letter-spacing="1.1"')
    +'<rect x="29" y="159" width="229" height="30" rx="15" fill="#DDF0EE" stroke="#AEDAD4"/>'
    +tx(43,179,'OPEN SOURCE  /  RESEARCH',13,'#16665F',700,'letter-spacing=".8"'))

def stats(prs,merged,commits):
    return svg(620,130,'''<rect x=".5" y=".5" width="619" height="129" rx="12" fill="#F8FAFC" stroke="#D3E0E8"/><path d="M207 19V87M414 19V87" stroke="#D5E2E9"/><path d="M20 93 H600" stroke="#D5E2E9"/>'''
        +''.join(tx(x,56,v,36,'#173C5A',700,'text-anchor="middle"')+tx(x,79,l,16,'#1B796F',600,'text-anchor="middle"') for x,v,l in [(104,f'{prs:,}','PUBLIC PRs'),(310,f'{merged:,}','MERGED PRs'),(516,f'{commits:,}','PUBLIC COMMITS')])
        +tx(310,114,'Public activity · Includes personal repositories',16,'#586C7B',400,'text-anchor="middle"'))

def card(name,sub,id,logo,state="Open · Under Review", *, root=ROOT):
    palette = {"Open · Under Review": ("#E7F6F2", "#148B70", "#167065"), "Merged": ("#EDE9FC", "#7448B7", "#553695"), "Closed": ("#F1F3F5", "#68737D", "#49545D"), "Draft": ("#FFF4E1", "#B47A23", "#865516")}
    bg, dot, fg = palette[state]
    rendered = svg(300,104,'''<rect x=".5" y=".5" width="299" height="103" rx="10" fill="#FFFFFF" stroke="#C9DDE5"/><rect x="10" y="12" width="66" height="55" rx="8" fill="#fff"/><rect x="11" y="77" width="278" height="17" rx="4" fill="#E7F6F2"/>'''
        +f'<image href="{data(root/"assets/logos"/logo)}" x="12" y="14" width="62" height="51" preserveAspectRatio="xMidYMid meet"/>'
        +tx(86,32,name,15,'#173C5A',700)+tx(86,52,sub,12,'#3D566A',400)+tx(86,65,id,10,'#567384',600)
        +'<circle cx="22" cy="85.5" r="3" fill="#148B70"/>'+tx(31,89,state.upper(),10,'#167065',700,'letter-spacing=".5"')+tx(282,89,'VIEW PR',10,'#167065',700,'text-anchor="end"'))
    return rendered.replace("#E7F6F2",bg).replace("#148B70",dot).replace("#167065",fg)
