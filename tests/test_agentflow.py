import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"));import agentflow

class AgentFlowTests(unittest.TestCase):
 def plan(self):return {"name":"flow","tasks":[{"id":"inspect","title":"Inspect","depends_on":[],"status":"todo"},{"id":"publish","title":"Publish","depends_on":["inspect"],"status":"todo","approval_required":True}]}
 def test_order_and_dependency_ready(self):
  p=self.plan();self.assertEqual(agentflow.order(p),["inspect","publish"]);self.assertEqual(agentflow.next_task(p)["task_id"],"inspect")
 def test_approval_is_a_hard_gate(self):
  p=self.plan();p["tasks"][0].update(status="done",evidence="tests passed")
  self.assertEqual(agentflow.next_task(p)["kind"],"approval_required")
  with self.assertRaisesRegex(ValueError,"approval"):agentflow.complete(p,"publish","released")
  agentflow.complete(p,"publish","user approved release",approved=True)
  self.assertEqual(p["tasks"][1]["status"],"done")
 def test_dependency_cycle_is_rejected(self):
  p=self.plan();p["tasks"][0]["depends_on"]=["publish"]
  self.assertTrue(any("cycle" in e for e in agentflow.validate(p)))
 def test_done_requires_evidence_and_unknown_dependency_fails(self):
  p=self.plan();p["tasks"][0]["status"]="done";self.assertTrue(any("evidence" in e for e in agentflow.validate(p)))
  p=self.plan();p["tasks"][1]["depends_on"]=["missing"];self.assertTrue(agentflow.validate(p))
 def test_three_examples_and_cli_validation(self):
  self.assertEqual(len(list((ROOT/"examples").glob("*.json"))),3)
  p=ROOT/"examples/feature.json";r=subprocess.run([sys.executable,str(ROOT/"scripts/agentflow.py"),"validate",str(p)],capture_output=True,text=True)
  self.assertEqual(r.returncode,0,r.stdout+r.stderr)

if __name__=="__main__":unittest.main()
