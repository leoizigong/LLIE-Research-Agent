"""脱网验证检索、证据冲突处理与计时记录核对。"""
import csv
import json
from pathlib import Path

import unittest

from unittest.mock import patch

import tempfile
import shutil
import agent
import analyze
import study

ROOT=Path(__file__).resolve().parent


class Discovery(unittest.TestCase):
    def test_dedup(self):
        sample=[("Low-Light Image Enhancement","https://example.com", "2026","ddim inversion"),
                ("Low light image enhancement","https://example.org", "2026","attention injection")]
        with patch.object(agent,"search",return_value=sample):
            d=agent.collect(agent.read(ROOT/"topic.json"),1,3)["docs"]
        self.assertEqual(len(d),1)
        self.assertIn("反演",d[0]["hits"])
        self.assertIn("注意力替换",d[0]["hits"])

    def test_fail(self):
        with patch.object(agent,"search",side_effect=TimeoutError),patch.object(agent.time,"sleep"):
            r=agent.collect(agent.read(ROOT/"topic.json"),1,3)
        self.assertIn("不能得出查新结论",agent.report(r,[]))

    def test_planner(self):
        cfg=agent.read(ROOT/"topic.json")
        cfg["seeds"]=[]
        topic,word,_=agent.plan(cfg,{"a":{"hits":{"反演":[]}}},[])
        self.assertEqual(word,"attention injection")
        self.assertNotEqual(agent.plan(cfg,{},[dict(topic=topic,term=word,added=0)])[0],topic)

    def test_snapshots(self):
        runs=[(p,agent.read(ROOT/p/"search.json")) for p in ("efficiency","evidence")]
        self.assertEqual(len(analyze.rank(runs)),187)

    def test_total(self):
        runs=[(p,agent.read(ROOT/p/"search.json")) for p,*_ in study.BRANCHES]
        self.assertEqual(len(analyze.rank(runs)),210)
        self.assertEqual(sum(len(r["steps"]) for _,r in runs),26)

    def test_objection(self):
        cards=agent.read(ROOT/"sources.json")
        self.assertIn('尚未确认',study.risk(cards))
        cards[0][-1]='YYYY'
        self.assertIn('暂停创新主张',study.risk(cards))

    def test_unknown_cannot_mean_no(self):
        with self.assertRaises(ValueError):
            study.risk([["","","","","","","Y"]])

    def test_metrics(self):
        pairs=study.paired()
        text,ok=study.experiment(pairs)
        self.assertTrue(ok)
        self.assertIn("4.06%",text)
        self.assertIn("115/115",text)
        next(iter(pairs.values()))["projected"]["sha256"]="0"*64
        text,ok=study.experiment(pairs)
        self.assertFalse(ok)
        self.assertIn("撤回",text)

    def test_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/'samples'
            shutil.copytree(ROOT/'samples',dest)
            v=dest/'v1.csv'
            v.write_text('\n'.join(v.read_text().splitlines()[:-1]))
            with self.assertRaises(ValueError):
                study.paired(dest)

    def test_local_links(self):
        import re
        for path in [ROOT/"review.md",ROOT/"README.md"]:
            for link in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding='utf8')):
                if not link.startswith(('http','#')):
                    self.assertTrue((ROOT/link.split('#')[0]).exists(),link)


if __name__=="__main__":
    unittest.main(verbosity=2)
