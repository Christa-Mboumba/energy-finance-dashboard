"""Import optionnel d'une page de données publiques ADEME dans SQLite.
Exemple: python collect_open_data.py --query electricite
Aucun facteur n'est appliqué automatiquement au portefeuille fictif.
"""
import argparse, datetime, json, sqlite3, urllib.parse, urllib.request
from pathlib import Path
DEFAULT="https://data.ademe.fr/data-fair/api/v1/datasets/base-carboner/lines"
p=argparse.ArgumentParser()
p.add_argument("--url",default=DEFAULT)
p.add_argument("--query",default="electricite")
p.add_argument("--size",type=int,default=50,choices=range(1,101),metavar="1-100")
a=p.parse_args()
if urllib.parse.urlparse(a.url).scheme!="https": p.error("URL HTTPS requise")
url=a.url+("&" if "?" in a.url else "?")+urllib.parse.urlencode({"q":a.query,"size":a.size})
req=urllib.request.Request(url,headers={"Accept":"application/json","User-Agent":"EnergyDataLab/1.0"})
with urllib.request.urlopen(req,timeout=30) as response:
    payload=json.load(response)
rows=payload.get("results")
if not isinstance(rows,list) or not rows: raise ValueError("Aucune donnée exploitable ; vérifier le jeu de données et la requête")
ts=datetime.datetime.now(datetime.timezone.utc).isoformat()
db=Path(__file__).resolve().parent/"public_data.sqlite"
with sqlite3.connect(db) as con:
    con.execute("CREATE TABLE IF NOT EXISTS raw_public_data (source TEXT NOT NULL, retrieved_at TEXT NOT NULL, payload TEXT NOT NULL)")
    con.executemany("INSERT INTO raw_public_data VALUES (?,?,?)",[(url,ts,json.dumps(r,ensure_ascii=False)) for r in rows])
print(len(rows),"enregistrements archivés ; vérifier unité, zone, millésime et périmètre avant utilisation.")
