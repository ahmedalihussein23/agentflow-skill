#!/usr/bin/env python3
"""Validate and advance a dependency-aware workflow JSON without executing tasks."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

ID = re.compile(r"^[a-z][a-z0-9-]{0,49}$")
STATUSES = {"todo", "in_progress", "done", "blocked"}


def validate(plan: dict) -> list[str]:
    errors=[]
    if not isinstance(plan,dict) or not ID.fullmatch(str(plan.get("name",""))): return ["name must be a lowercase identifier"]
    tasks=plan.get("tasks")
    if not isinstance(tasks,list) or not tasks: return ["tasks must be a non-empty array"]
    ids=[]
    for task in tasks:
        if not isinstance(task,dict) or not ID.fullmatch(str(task.get("id",""))): errors.append("each task requires a lowercase id"); continue
        ids.append(task["id"])
        if not isinstance(task.get("title"),str) or not task["title"].strip(): errors.append(f"{task['id']}: title is required")
        if task.get("status") not in STATUSES: errors.append(f"{task['id']}: invalid status")
        if not isinstance(task.get("depends_on",[]),list): errors.append(f"{task['id']}: depends_on must be an array")
        if not isinstance(task.get("approval_required",False),bool) or not isinstance(task.get("approved",False),bool): errors.append(f"{task['id']}: approval flags must be booleans")
        if task.get("status")=="done" and not (isinstance(task.get("evidence"),str) and task["evidence"].strip()): errors.append(f"{task['id']}: done tasks require evidence")
    if len(ids)!=len(set(ids)): errors.append("task ids must be unique")
    known=set(ids)
    for task in tasks:
        if not isinstance(task,dict): continue
        for dep in task.get("depends_on",[]) if isinstance(task.get("depends_on",[]),list) else []:
            if dep not in known: errors.append(f"{task.get('id','?')}: unknown dependency {dep}")
    if errors:return errors
    by_id={t["id"]:t for t in tasks}
    marks={}
    order=[]
    def visit(node):
        if marks.get(node)==1: raise ValueError(f"dependency cycle at {node}")
        if marks.get(node)==2:return
        marks[node]=1
        for dep in by_id[node].get("depends_on",[]): visit(dep)
        marks[node]=2;order.append(node)
    try:
        for node in sorted(by_id):visit(node)
    except ValueError as exc:
        errors.append(str(exc))
    return errors


def order(plan: dict) -> list[str]:
    errors=validate(plan)
    if errors: raise ValueError("; ".join(errors))
    by_id={t["id"]:t for t in plan["tasks"]}; output=[];seen=set()
    def visit(n):
        if n in seen:return
        for dep in sorted(by_id[n].get("depends_on",[])):visit(dep)
        seen.add(n);output.append(n)
    for item in sorted(by_id):visit(item)
    return output


def next_task(plan: dict) -> dict | None:
    errors=validate(plan)
    if errors: raise ValueError("; ".join(errors))
    by_id={t["id"]:t for t in plan["tasks"]}
    for task_id in order(plan):
        task=by_id[task_id]
        if task.get("status") not in {"todo","in_progress"}:continue
        if all(by_id[d]["status"]=="done" for d in task.get("depends_on",[])):
            if task.get("approval_required") and not task.get("approved"):
                return {"kind":"approval_required","task_id":task_id,"title":task["title"]}
            return {"kind":"ready","task_id":task_id,"title":task["title"]}
    return None


def complete(plan: dict, task_id: str, evidence: str, approved: bool=False) -> dict:
    errors=validate(plan)
    if errors:raise ValueError("; ".join(errors))
    by_id={t["id"]:t for t in plan["tasks"]}
    if task_id not in by_id:raise ValueError(f"unknown task {task_id}")
    task=by_id[task_id]
    if any(by_id[d]["status"]!="done" for d in task.get("depends_on",[])):raise ValueError("dependencies must be done first")
    if task.get("approval_required") and not (task.get("approved") or approved):raise ValueError("human approval is required")
    if not isinstance(evidence,str) or not evidence.strip():raise ValueError("completion evidence is required")
    task["status"]="done";task["evidence"]=evidence.strip()
    return plan


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("command",choices=["validate","next","complete"]);parser.add_argument("plan",type=Path);parser.add_argument("task_id",nargs="?");parser.add_argument("--evidence");parser.add_argument("--approved",action="store_true");args=parser.parse_args()
    try: plan=json.loads(args.plan.read_text(encoding="utf-8"));errors=validate(plan)
    except (OSError,json.JSONDecodeError) as exc: print(f"ERROR: {exc}");return 2
    if args.command=="validate":
        if errors:print("\n".join(errors));return 1
        print(json.dumps({"valid":True,"order":order(plan)},indent=2));return 0
    if errors:print("\n".join(errors));return 1
    if args.command=="next":print(json.dumps(next_task(plan),indent=2));return 0
    if not args.task_id or not args.evidence:parser.error("complete requires task_id and --evidence")
    try: complete(plan,args.task_id,args.evidence,args.approved)
    except ValueError as exc:print(f"BLOCKED: {exc}");return 3
    args.plan.write_text(json.dumps(plan,indent=2)+"\n",encoding="utf-8");print(f"Completed {args.task_id}");return 0


if __name__=="__main__":raise SystemExit(main())
