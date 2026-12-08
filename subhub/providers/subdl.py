import requests
from urllib.parse import urljoin
API="https://api.subdl.com/api/v1/subtitles"; DL="https://dl.subdl.com"
class SubDL:
    name="SubDL"
    def __init__(self,key): self.key=key.strip()
    def search(self,m,lang):
        if not self.key: return []
        p={"api_key":self.key,"type":m["type"],"languages":lang.upper(),"subs_per_page":30,"unpack":1,"releases":1}
        if m.get("imdb_id"): p["imdb_id"]=m["imdb_id"]
        elif m.get("tmdb_id"): p["tmdb_id"]=m["tmdb_id"]
        else: p["film_name"]=m["title"]
        if m["type"]=="tv": p.update(season_number=m["season"],episode_number=m["episode"])
        r=requests.get(API,params=p,timeout=35); r.raise_for_status(); data=r.json(); out=[]
        for s in data.get("subtitles",[]):
            for f in s.get("unpack_files",[]):
                if m["type"]=="tv" and (f.get("season")!=m["season"] or f.get("episode")!=m["episode"]): continue
                out.append({"provider":self.name,"name":f.get("name") or s.get("name") or "subtitle",
                 "language":f.get("language") or lang,"format":f.get("format") or "",
                 "fps":s.get("fps") or "","release":f.get("release_name") or s.get("release_name") or "",
                 "hearing_impaired":f.get("hi",s.get("hi",False)),
                 "download_url":urljoin(DL,f.get("url") or ""),"download_kind":"direct"})
            if not s.get("unpack_files") and s.get("url"):
                out.append({"provider":self.name,"name":s.get("name") or "Season archive","language":lang,
                 "format":"ZIP","fps":s.get("fps") or "","release":s.get("release_name") or "",
                 "hearing_impaired":s.get("hi",False),"download_url":urljoin(DL,s["url"]),"download_kind":"archive"})
        return out
    def download(self,item,dest):
        r=requests.get(item["download_url"],timeout=60); r.raise_for_status(); dest.write_bytes(r.content)
