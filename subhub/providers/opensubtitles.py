import requests
BASE="https://api.opensubtitles.com/api/v1"
class OpenSubtitles:
    name="OpenSubtitles"
    def __init__(self,key,agent="SUBHUB v1.0"): self.key=key.strip(); self.agent=agent.strip() or "SUBHUB v1.0"
    def headers(self): return {"Api-Key":self.key,"User-Agent":self.agent,"Accept":"application/json"}
    def search(self,m,lang):
        if not self.key: return []
        p={"languages":lang,"type":m["type"]}
        if m.get("imdb_id"): p["imdb_id"]=m["imdb_id"].replace("tt","")
        elif m.get("tmdb_id"): p["tmdb_id"]=m["tmdb_id"]
        else: p["query"]=m["title"]
        if m["type"]=="tv": p.update(season_number=m["season"],episode_number=m["episode"])
        r=requests.get(BASE+"/subtitles",params=p,headers=self.headers(),timeout=35); r.raise_for_status()
        out=[]
        for x in r.json().get("data",[]):
            a=x.get("attributes",{})
            for f in a.get("files",[]):
                fn=f.get("file_name") or a.get("release") or "subtitle"
                out.append({"provider":self.name,"name":fn,"language":a.get("language") or lang,
                 "format":fn.rsplit(".",1)[-1] if "." in fn else "","fps":"","release":a.get("release") or "",
                 "hearing_impaired":a.get("hearing_impaired",False),"file_id":f.get("file_id")})
        return out
    def download(self,item,dest):
        r=requests.post(BASE+"/download",json={"file_id":item["file_id"]},headers={**self.headers(),"Content-Type":"application/json"},timeout=35)
        r.raise_for_status(); link=r.json().get("link")
        if not link: raise RuntimeError("OpenSubtitles no devolvió enlace; comprueba cuota y cuenta.")
        d=requests.get(link,timeout=60); d.raise_for_status(); dest.write_bytes(d.content)
