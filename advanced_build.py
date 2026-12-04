"""Charge les données fictives complémentaires dans la base existante et exporte les vues."""
import csv,json,sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def build_advanced(db_path):
    payload=json.loads((ROOT/"data/advanced.json").read_text(encoding="utf-8"))
    with sqlite3.connect(db_path) as db:
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript("DROP VIEW IF EXISTS performance_reporting; DROP TABLE IF EXISTS performance_extra; DROP TABLE IF EXISTS action_plan;"+(ROOT/"advanced.sql").read_text(encoding="utf-8"))
        for table,rows in [("performance_extra",payload["extra"]),("action_plan",payload["plan"])]:
            if not rows: continue
            keys=list(rows[0]); db.executemany("INSERT INTO "+table+" ("+",".join(keys)+") VALUES ("+",".join("?" for _ in keys)+")",[[r[k] for k in keys] for r in rows])
            assert db.execute("SELECT COUNT(*) FROM "+table).fetchone()[0]==len(rows)
        if payload["extra"]:
            assert db.execute("SELECT COUNT(*) FROM performance_reporting").fetchone()[0]==len(payload["extra"])
        if payload["kind"]=="finance":
            assert db.execute("SELECT COUNT(*) FROM performance_reporting WHERE heating_kwh>kwh_reel OR received_records>expected_records").fetchone()[0]==0
        if payload["kind"]=="cvc":
            assert db.execute("SELECT COUNT(*) FROM performance_reporting WHERE downtime_h>scheduled_h OR repair_h>downtime_h OR failures>interventions OR preventive_on_time>preventive_due").fetchone()[0]==0
        for table in (["performance_reporting"] if payload["extra"] else [])+["action_plan"]:
            cur=db.execute("SELECT * FROM "+table)
            with (ROOT/"data"/(table+".csv")).open("w",encoding="utf-8-sig",newline="") as f:
                w=csv.writer(f);w.writerow([c[0] for c in cur.description]);w.writerows(cur)
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
        assert db.execute("PRAGMA integrity_check").fetchone()[0]=="ok"
    (ROOT/"advanced-data.js").write_text("window.ADVANCED="+json.dumps(payload,ensure_ascii=False)+";\n",encoding="utf-8")
    print("Performance avancée :",len(payload["extra"]),"mesures complémentaires,",len(payload["plan"]),"actions")
