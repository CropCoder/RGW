import datetime as dt
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import update_literature as rgw

class TestIntake(unittest.TestCase):
    def setUp(self):
        self.today = dt.date(2026,12,29)
        self.old = {k:"" for k in rgw.FIELDS}
        self.old.update(pmid="11",title="Curated",published="2026-11-01",
                        summary_en="Original",summary_zh="已核验",review_status="abstract_reviewed")
        self.data={"updated_at":"2026-11-03","query":"old","articles":[self.old]}
    def test_merge_no_overwrite(self):
        duplicate = dict(self.old, summary_en="overwrite",review_status="pending_review")
        new = dict(duplicate,pmid="12",published="2026-12-01")
        result,count=rgw.merge(self.data,[duplicate,new,new],self.today)
        self.assertEqual(count,1)
        self.assertEqual(result["articles"][1], self.old)
        same,n=rgw.merge(result,[new],self.today)
        self.assertEqual(n,0)
        self.assertEqual(same,result)
    def test_metadata_date_precisions(self):
        self.assertEqual(rgw.published_date("2026 Nov"),"2026-11")
        self.assertEqual(rgw.published_date("2026 Oct 31"),"2026-10-31")
        self.assertEqual(rgw.published_date("2026"),"2026")
        a=rgw.metadata("22",{"title":"Wheat <i>powdery mildew</i>","pubdate":"2026 Dec 2",
                            "source":"Test journal","authors":[{"name":"Researcher A"}]})
        self.assertEqual(a["review_status"],"pending_review")
        self.assertEqual(a["summary_en"],"")
        self.assertEqual(a["topic"],"Powdery mildew")
    def test_incomplete_search_fails(self):
        class C:
            def get(self,*a,**kw):
                return {"esearchresult":{"count":"2","idlist":["1"]}}
        with self.assertRaises(ValueError):
            rgw.search(C(),84,self.today)
    def test_success_and_noop_and_failure_preserve_file(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"literature.json"
            path.write_text(json.dumps(self.data),encoding="utf-8")
            rsp={"esearchresult":{"count":"2","idlist":["11","12"]}}
            meta={"result":{"uids":["12"],"12":{"title":"Stem rust resistance",
                  "pubdate":"2026 Dec 2","source":"Test journal","authors":[]}}}
            with patch.object(rgw.Eutils,"get",side_effect=[rsp,meta]):
                self.assertEqual(rgw.run(path,84,"test@example.org"),1)
            contents=path.read_bytes()
            with patch.object(rgw.Eutils,"get",side_effect=[rsp]):
                self.assertEqual(rgw.run(path,84,"test@example.org"),0)
            self.assertEqual(path.read_bytes(),contents)
            with patch.object(rgw.Eutils,"get",side_effect=[RuntimeError("unavailable")]):
                with self.assertRaises(RuntimeError):
                    rgw.run(path,84,"test@example.org")
            self.assertEqual(path.read_bytes(),contents)

if __name__=="__main__":
    unittest.main()

