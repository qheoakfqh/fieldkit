"""국가법령정보센터에서 현행 법령 본문을 받아 apps/law.html 을 다시 만든다.
사용: python3 tools/law_build.py  (저장소 루트에서)"""
import re, json, sys, time, subprocess, urllib.parse, pathlib
from bs4 import BeautifulSoup
ROOT=pathlib.Path(__file__).resolve().parent.parent
LAWS=[("산업안전보건법","산안법","act"),("산업안전보건기준에관한규칙","안전보건기준규칙","rule")]
def get(url,data=None):
    for i in range(4):
        cmd=["curl","-s","-L","-m","90",url]+(["-X","POST","-d",data] if data else [])
        r=subprocess.run(cmd,capture_output=True)
        if r.returncode==0 and len(r.stdout)>1000: return r.stdout.decode("utf-8","ignore")
        time.sleep(4)
    raise SystemExit("받기 실패: "+url)
def val(s,k):
    m=re.search(r'id="%s"[^>]*value="([^"]*)"'%k,s); return m.group(1) if m else ""
def clean(t): return re.sub(r"[ \t ]+"," ",t).strip()
def parse(htm):
    soup=BeautifulSoup(htm,"html.parser"); out=[]
    for g in soup.select("div.pgroup"):
        gt=g.select_one("p.gtit")
        if gt: out.append({"h":clean(gt.get_text(" "))}); continue
        lc=g.select_one("div.lawcon")
        if not lc: continue
        lines=[]
        for p in lc.find_all("p"):
            for inp in p.select("input"): inp.decompose()
            t=clean(p.get_text(" "))
            if t: lines.append(t)
        if not lines: continue
        m=re.match(r"(제\d+조(?:의\d+)?)\s*(\([^)]*\))?\s*(.*)",lines[0])
        if not m: continue
        out.append({"n":m.group(1),"t":(m.group(2) or "").strip("()"),"b":"\n".join(([m.group(3)] if m.group(3) else [])+lines[1:])})
    return out
data=[]
for name,short,kind in LAWS:
    page=get("https://www.law.go.kr/"+urllib.parse.quote("법령/"+name))
    ls,lid,ancYd,ancNo=val(page,"lsiSeq"),val(page,"lsId"),val(page,"ancYd"),val(page,"ancNo")
    ef=re.search(r"efYd = '(\d+)'",page).group(1)
    title=re.search(r"<title>([^&<]*)",page).group(1).strip()
    body=get("https://www.law.go.kr/LSW/lsInfoR.do",f"lsiSeq={ls}&lsId={lid}&efYd={ef}&chrClsCd=010202&ancYnChk=0&ancYd={ancYd}&ancNo={ancNo}")
    items=parse(body)
    n=sum(1 for x in items if "n" in x)
    print(title,"시행",ef,"공포",ancYd,ancNo,"조문",n)
    if n<50: raise SystemExit("조문 수가 너무 적음 — 중단")
    data.append({"name":title,"short":short,"kind":kind,"efYd":ef,"ancYd":ancYd,"ancNo":ancNo,"lsiSeq":ls,"items":items})
src=(ROOT/"tools"/"law_src.html").read_text(encoding="utf-8")
(ROOT/"apps"/"law.html").write_text(src.replace("/*LAW_DATA*/",json.dumps(data,ensure_ascii=False,separators=(",",":"))),encoding="utf-8")
print("저장:",ROOT/"apps"/"law.html")
