import sys, os, unittest, math, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
import core, coupon_analysis as c
class ProjectTests(unittest.TestCase):
    def test_log_ratio(self):
        self.assertAlmostEqual(core.pct(core.statistic([(("s",),[math.log(100)],[math.log(120)])])),20)
    def test_strata_require_overlap(self):
        from datetime import date
        rows=[{"seller_alias":"a","date":date(2026,1,1),"discounted":True},
              {"seller_alias":"a","date":date(2026,2,1),"discounted":False},
              {"seller_alias":"b","date":date(2026,1,1),"discounted":True}]
        self.assertEqual(len(core.group_rows(rows,"quarter")),1)
        self.assertEqual(len(core.group_rows(rows,"month")),0)
    def test_subtypes(self):
        self.assertEqual(c.subtype({"coupon_try":1,"other_try":0}),"coupon_only")
        self.assertEqual(c.subtype({"coupon_try":1,"other_try":1}),"coupon_and_other")
        self.assertEqual(c.subtype({"coupon_try":0,"other_try":1}),"other_only")
        self.assertEqual(c.subtype({"coupon_try":0,"other_try":0}),"no_discount")
    def test_summary(self):
        r=json.loads((ROOT/"results"/"summary.json").read_text());p=r["primary_coupon_any_vs_no_coupon"]
        self.assertEqual(r["source_audit"]["orders"],287)
        self.assertEqual(p["audit"]["primary_n"],236)
        self.assertEqual(p["descriptive"]["exposed"]["n"],181)
        self.assertEqual(p["descriptive"]["comparison"]["n"],55)
        self.assertEqual(sum(v["n"] for v in r["subtypes"].values()),236)
        q=p["stratified"]["quarter"]
        self.assertEqual((q["n"],q["n_exposed"],q["n_comparison"],q["strata"]),(103,71,32,16))
        self.assertAlmostEqual(q["gross_pct"],17.374855127787292)
        self.assertAlmostEqual(q["net_pct"],-9.915733635781507)
        self.assertEqual(p["seller_cluster_sign_flip_p"],.03125)
        strict=r["strict_coupon_only_vs_no_discount"]
        self.assertEqual(strict["audit"]["primary_n"],165)
        self.assertEqual(strict["seller_cluster_sign_flip_p"],.125)
    def test_public_data_schema(self):
        from public_data import load_public, FIELDS
        rows,edges,manifest=load_public()
        self.assertEqual(len(rows),240)
        self.assertEqual(len(core.primary(rows)),236)
        self.assertEqual(len(edges),232)
        self.assertEqual(sum(v["n"] for v in manifest["market_aggregate_by_subtype"].values()),47)
        self.assertNotIn("timestamp",FIELDS)
        self.assertNotIn("merchant",FIELDS)
    def test_independent_public_recomputation(self):
        expected=json.loads((ROOT/"results"/"summary.json").read_text())
        observed=c.run_public()
        def compare(a,b):
            if isinstance(a,dict):
                self.assertEqual(a.keys(),b.keys())
                for k in a:compare(a[k],b[k])
            elif isinstance(a,list):
                self.assertEqual(len(a),len(b))
                for x,y in zip(a,b):compare(x,y)
            elif isinstance(a,float):
                self.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-10),(a,b))
            else:self.assertEqual(a,b)
        compare(expected,observed)
    def test_private_source_if_present(self):
        p=Path(os.environ.get("DSA210_PRIVATE_INPUT",str(c.DEFAULT)))
        if not p.is_file():self.skipTest("Private source is not publicly shipped")
        raw,rr=c.load_receipts(p);self.assertEqual(len(rr),287)
        p_rows=core.primary(rr)
        self.assertEqual(len(p_rows),236)
        self.assertEqual(sum(r["discounted"] for r in p_rows),181)
        g=core.group_rows(p_rows,"quarter")
        self.assertEqual(len(g),16)
        self.assertAlmostEqual(core.pct(core.statistic(core.arms(g,core.gross))),17.374855127787292)
        self.assertTrue(all(x["status"]=="verified" for x in c.validate_companions(p,raw).values()))
if __name__=="__main__":unittest.main()
