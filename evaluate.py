"""Small synthetic scenario checks; optional recorded live model exploration."""
import argparse
import copy
import json
import time
from pathlib import Path
from domain import CASES,POLICIES,classify,evidence_for,retrieve,validate_assessment


def scenarios():
    rows=[(copy.deepcopy(CASES[0]),'notification_timeout'),(copy.deepcopy(CASES[1]),'identity_pending'),
          (copy.deepcopy(CASES[2]),'notification_delivered'),(copy.deepcopy(CASES[3]),'insufficient_evidence')]
    conflict=copy.deepcopy(CASES[0]);conflict['id']='EVAL-005';conflict['facts']['receipt']='SIM-existing';rows.append((conflict,'notification_delivered'))
    no_attempt=copy.deepcopy(CASES[0]);no_attempt['id']='EVAL-006';no_attempt['facts']['attempts']=0;rows.append((no_attempt,'insufficient_evidence'))
    return rows


def run(live=False):
    if live:
        from server import model_call
    results=[]
    for case,expected in scenarios():
        ev=evidence_for(case);label,action,pid=classify(case)
        policies=retrieve(' '.join(str(v) for v in case['facts'].values())+' '+label.replace('_',' '))
        if not any(p['id']==pid for p in policies):policies=[next(p for p in POLICIES if p['id']==pid)]+policies[:1]
        row=dict(case=case['id'],expected=expected,deterministic=label,rule_pass=label==expected,action=action)
        if live:
            start=time.monotonic();raw=None
            try:
                raw=model_call(case,ev,policies);parsed=json.loads(raw);row['raw_finding']=parsed.get('finding')
                row['accepted']=validate_assessment(parsed,case,ev,policies);row['status']='validated'
            except Exception as e:
                row['status']='rejected';row['error']=str(e)
            row['raw']=raw;row['latency_s']=round(time.monotonic()-start,3)
        results.append(row);print(json.dumps({k:v for k,v in row.items() if k not in {'raw','accepted'}},ensure_ascii=True),flush=True)
    return {'scope':'Six hand-authored synthetic development scenarios. Not independently labelled, production traffic or a general accuracy estimate.',
            'live':live,'results':results}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--live',action='store_true');args=parser.parse_args()
    report=run(args.live);p=Path('evidence');p.mkdir(exist_ok=True)
    (p/('live-scenarios.json' if args.live else 'scenario-checks.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
    raise SystemExit(0 if all(r['rule_pass'] for r in report['results']) else 1)
