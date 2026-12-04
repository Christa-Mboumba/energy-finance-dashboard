"""Tests SQL sur le cas fictif ; python -m unittest discover -s tests -v."""
import csv, sqlite3, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class FinanceTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript((ROOT/"schema.sql").read_text(encoding="utf-8"))
        with (ROOT/"data.csv").open(encoding="utf-8",newline="") as f:
            reader=csv.DictReader(f); cols=reader.fieldnames
            self.db.executemany("INSERT INTO activite ("+",".join(cols)+") VALUES ("+",".join("?" for _ in cols)+")",[[r[c] for c in cols] for r in reader])
    def test_population(self):
        self.assertEqual(self.db.execute("SELECT COUNT(*),COUNT(DISTINCT site),COUNT(DISTINCT periode) FROM reporting").fetchone(),(288,12,24))
    def test_totals(self):
        actual=self.db.execute("SELECT SUM(capex_eur),SUM(opex_eur),SUM(budget_opex_eur),SUM(co2_t),SUM(co2_evite_t),SUM(economie_eur) FROM reporting").fetchone()
        for a,b in zip(actual,(573322,1192395.085,1232202.85,532.439379,23.130255,37436.745)):
            self.assertAlmostEqual(a,b,places=5)
    def test_factors(self):
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM activite a JOIN facteurs f USING(energie) WHERE ABS(a.facteur_kg_kwh-f.kg_co2e_kwh)>0.000001").fetchone()[0],0)
        self.assertEqual(self.db.execute("PRAGMA integrity_check").fetchone()[0],"ok")
