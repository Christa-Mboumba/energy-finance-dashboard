"""ETL SQLite, contrôles, export et génération de projets Power BI.
Python >= 3.10 ; aucune dépendance externe.
"""
import csv, json, sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parent

TEXT={"periode","site","action","energie"}
INT={"id","kwh_reference","kwh_reel","heures_arret","interventions"}
MEASURES={
 "CAPEX EUR":("SUM(Reporting[capex_eur])","#,0 €"),
 "OPEX EUR":("SUM(Reporting[opex_eur])","#,0 €"),
 "Budget OPEX EUR":("SUM(Reporting[budget_opex_eur])","#,0 €"),
 "Ecart budget EUR":("[OPEX EUR]-[Budget OPEX EUR]","#,0 €"),
 "Emissions tCO2e":("SUM(Reporting[co2_t])","#,0.00"),
 "CO2e evite t":("SUM(Reporting[co2_evite_t])","#,0.00"),
 "Economies EUR":("SUM(Reporting[economie_eur])","#,0 €"),
 "Arret heures":("SUM(Reporting[heures_arret])","#,0"),
}
def dump(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")
def powerbi(folder, cols, number):
    p=folder/"powerbi"; model=p/"Portfolio.SemanticModel"; report=p/"Portfolio.Report"; definition=report/"definition"
    measures=dict(MEASURES)
    if number==2:
        measures["Retour simple ans"]=("IF([Economies EUR]>0,DIVIDE([CAPEX EUR],[Economies EUR]))","0.0")
    ds="EnergyPortfolio%02d"%number
    query='let\n    Source = Odbc.Query("dsn='+ds+'", "SELECT * FROM reporting")\nin\n    Source'
    (folder/"query.pq").write_text(query,encoding="utf-8")
    (folder/"measures.dax").write_text("\n\n".join(k+" = "+v[0] for k,v in measures.items()),encoding="utf-8")
    dump(p/"Portfolio.pbip",{"version":"1.0","artifacts":[{"report":{"path":"Portfolio.Report"}}],"settings":{"enableAutoRecovery":True}})
    dump(model/"definition.pbism",{"version":"1.0","settings":{}})
    columns=[{"name":c,"sourceColumn":c,"dataType":"string" if c in TEXT else "int64" if c in INT else "double","summarizeBy":"none" if c in TEXT or c in {"id","facteur_kg_kwh","prix_eur_kwh"} else "sum"} for c in cols]
    dump(model/"model.bim",{"name":"Portfolio","compatibilityLevel":1550,"model":{"culture":"fr-FR","defaultPowerBIDataSourceVersion":"powerBI_V3","tables":[{"name":"Reporting","columns":columns,"measures":[{"name":k,"expression":v[0],"formatString":v[1]} for k,v in measures.items()],"partitions":[{"name":"Reporting","mode":"import","source":{"type":"m","expression":query.splitlines()}}]}]}})
    dump(report/"definition.pbir",{"version":"4.0","datasetReference":{"byPath":{"path":"../Portfolio.SemanticModel"}}})
    base="https://developer.microsoft.com/json-schemas/fabric/item/report/definition/"
    dump(definition/"version.json",{"$schema":base+"versionMetadata/1.0.0/schema.json","version":"2.0.0"})
    dump(definition/"report.json",{"$schema":base+"report/2.0.0/schema.json","themeCollection":{}})
    dump(definition/"pages/pages.json",{"$schema":base+"pagesMetadata/1.0.0/schema.json","pageOrder":["Overview"],"activePageName":"Overview"})
    page=definition/"pages/Overview"
    dump(page/"page.json",{"$schema":base+"page/1.0.0/schema.json","name":"Overview","displayName":"Finance et carbone","displayOption":"FitToPage","height":720,"width":1280})
    def proj(kind,field):
        return {"field":{kind:{"Expression":{"SourceRef":{"Entity":"Reporting"}},"Property":field}},"queryRef":"Reporting."+field,"nativeQueryRef":field}
    specs=[("Capex","action","CAPEX EUR"),("Opex","site","OPEX EUR"),("Carbon","energie","Emissions tCO2e"),("Savings","action","Economies EUR")]
    if number==3: specs[-1]=("Maintenance","site","Arret heures")
    if number==2: specs[-1]=("Payback","action","Retour simple ans")
    for i,(name,category,measure) in enumerate(specs):
        dump(page/"visuals"/name/"visual.json",{"$schema":base+"visualContainer/2.0.0/schema.json","name":name,"position":{"x":20+(i%2)*630,"y":20+(i//2)*350,"z":i*1000,"width":610,"height":330,"tabOrder":i*1000},"visual":{"visualType":"clusteredBarChart","query":{"queryState":{"Category":{"projections":[proj("Column",category)]},"Y":{"projections":[proj("Measure",measure)]}}}}})
def build(folder,number):
    with (folder/"data.csv").open(encoding="utf-8",newline="") as f:
        reader=csv.DictReader(f); cols=list(reader.fieldnames); rows=list(reader)
    assert rows and len({r["id"] for r in rows})==len(rows),"IDs dupliqués"
    db=folder/"energy.sqlite"
    if db.exists(): db.unlink()
    with sqlite3.connect(db) as con:
        con.executescript((ROOT/"schema.sql").read_text(encoding="utf-8"))
        con.executemany("INSERT INTO activite ("+",".join(cols)+") VALUES ("+",".join("?" for _ in cols)+")",[[r[c] for c in cols] for r in rows])
        assert con.execute("PRAGMA integrity_check").fetchone()[0]=="ok"
        assert not con.execute("SELECT COUNT(*) FROM activite a JOIN facteurs f USING(energie) WHERE ABS(a.facteur_kg_kwh-f.kg_co2e_kwh)>0.000001").fetchone()[0],"Facteurs divergents"
        cur=con.execute("SELECT * FROM reporting ORDER BY id"); outcols=[x[0] for x in cur.description]; result=[dict(zip(outcols,r)) for r in cur]
        assert len(result)==len(rows)
        for r in result:
            assert abs(r["co2_t"]-r["kwh_reel"]*r["facteur_kg_kwh"]/1000)<1e-8
            assert abs(r["opex_eur"]-(r["kwh_reel"]*r["prix_eur_kwh"]+r["opex_hors_energie_eur"]))<1e-8
        with (folder/"reporting.csv").open("w",encoding="utf-8",newline="") as f:
            w=csv.DictWriter(f,fieldnames=outcols); w.writeheader(); w.writerows(result)
        path=folder/"data.js"; raw=path.read_text(encoding="utf-8")
        meta=json.loads(raw.removeprefix("window.PORTFOLIO=").strip().removesuffix(";")); meta["rows"]=result
        path.write_text("window.PORTFOLIO="+json.dumps(meta,ensure_ascii=False)+";\n",encoding="utf-8")
        powerbi(folder,outcols,number)
        print(folder.name,len(result),"lignes ; contrôles OK ; CAPEX",round(sum(r["capex_eur"] for r in result),2),"EUR")
if __name__=="__main__":
    build(ROOT,1)

if __name__ == '__main__':
    from advanced_build import build_advanced
    build_advanced(ROOT/'energy.sqlite')
