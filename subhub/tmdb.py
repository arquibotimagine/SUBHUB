import requests
BASE="https://api.themoviedb.org/3"
class TMDB:
    def __init__(self,token): self.token=token.strip()
    def get(self,path,params=None):
        if not self.token: raise RuntimeError("Configura TMDB Read Access Token en Ajustes.")
        r=requests.get(BASE+path,params=params or {},headers={"Authorization":f"Bearer {self.token}","accept":"application/json"},timeout=25)
        r.raise_for_status(); return r.json()
    def search(self,q,kind):
        return self.get("/search/tv" if kind=="tv" else "/search/movie",{"query":q,"include_adult":"false","language":"es-ES"}).get("results",[])
    def details(self,i,kind): return self.get(f"/{kind}/{i}",{"language":"es-ES"})
    def external_ids(self,i,kind): return self.get(f"/{kind}/{i}/external_ids")
