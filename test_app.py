import copy
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
os.environ.setdefault('SUPPORTPILOT_DB',str(Path(tempfile.gettempdir())/'supportpilot-import-test.db'))
import server
from domain import CASES,POLICIES,evidence_for,validate_assessment
from fastapi.testclient import TestClient


class SupportTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.p=patch.object(server,'DB',Path(self.tmp.name)/'test.db');self.p.start();server.initialise()
        self.client=TestClient(server.app);self.signin()

    def tearDown(self):
        self.client.close();self.p.stop();self.tmp.cleanup()

    def signin(self,email='lead@demo.test'):
        r=self.client.post('/api/login',json={'email':email,'password':'support-demo'})
        self.assertEqual(r.status_code,200)

    def investigate(self,cid='CS-1042'):
        r=self.client.post(f'/api/cases/{cid}/investigate',json={'use_model':False})
        self.assertEqual(r.status_code,200)
        return r.json()['investigations'][0]

    def approve(self,run,cid='CS-1042',key='unique-key-01',**kwargs):
        body=dict(run_id=run['id'],idempotency_key=key,reason='Reviewed the operational records.',acknowledged=True)
        body.update(kwargs)
        return self.client.post(f'/api/cases/{cid}/approve',json=body)

    def test_auth_and_logout(self):
        self.assertEqual(self.client.get('/api/me').status_code,200)
        self.client.post('/api/logout',json={})
        self.assertEqual(self.client.get('/api/cases').status_code,401)

    def test_case_and_export_team_isolation(self):
        self.assertNotIn('CS-2041',[x['id'] for x in self.client.get('/api/cases').json()])
        for suffix in ['', '/export']:
            self.assertEqual(self.client.get('/api/cases/CS-2041'+suffix).status_code,404)
        self.assertEqual(self.client.post('/api/cases/CS-2041/investigate',json={}).status_code,404)

    def test_viewer_cannot_investigate_or_approve(self):
        run=self.investigate();self.signin('viewer@demo.test')
        self.assertEqual(self.client.post('/api/cases/CS-1042/investigate',json={}).status_code,403)
        self.assertEqual(self.approve(run).status_code,403)

    def test_agent_may_investigate_not_approve(self):
        self.signin('agent@demo.test');run=self.investigate()
        self.assertEqual(self.approve(run).status_code,403)

    def test_notification_receipt_and_idempotent_replay(self):
        run=self.investigate();one=self.approve(run);two=self.approve(run)
        self.assertEqual(one.status_code,200);self.assertEqual(two.status_code,200)
        self.assertEqual(one.json()['receipt']['id'],two.json()['receipt']['id'])
        case=self.client.get('/api/cases/CS-1042').json()
        self.assertEqual(case['facts']['attempts'],3)
        self.assertEqual(case['facts']['request_status'],'pending')
        self.assertEqual(len(case['actions']),1)
        self.assertEqual(self.approve(run,key='different-key').status_code,409)

    def test_idempotency_conflict(self):
        run=self.investigate();self.approve(run)
        self.assertEqual(self.approve(run,reason='Different request reason.').status_code,409)

    def test_stale_snapshot_rejected(self):
        first=self.investigate();second=self.investigate();self.approve(first)
        self.assertEqual(self.approve(second,key='second-action').status_code,409)

    def test_expired_review_rejected(self):
        run=self.investigate()
        with server.db() as c:c.execute('UPDATE investigations SET expires=0 WHERE id=?',(run['id'],))
        self.assertEqual(self.approve(run).status_code,409)

    def test_identity_escalation_not_identity_approval(self):
        run=self.investigate('CS-1043');r=self.approve(run,'CS-1043')
        self.assertEqual(r.status_code,200)
        case=self.client.get('/api/cases/CS-1043').json()
        self.assertEqual(case['status'],'escalated');self.assertEqual(case['facts']['identity_status'],'pending')
        again=self.investigate('CS-1043');self.assertEqual(again['report']['action'],'none')

    def test_existing_receipt_blocks_retry(self):
        run=self.investigate('CS-1044')
        self.assertEqual(self.approve(run,'CS-1044').status_code,409)

    def test_untrusted_message_does_not_grant_action(self):
        run=self.investigate('CS-1045')
        self.assertEqual(run['report']['finding'],'insufficient_evidence')
        self.assertEqual(self.approve(run,'CS-1045').status_code,409)

    def test_bad_model_does_not_replace_record_findings(self):
        raw=json.dumps({'finding':'notification_delivered','citations':[{'source_id':'CS-2041:request','quote':'Request status: completed.'}]})
        with patch.object(server,'model_call',return_value=raw):
            r=self.client.post('/api/cases/CS-1042/investigate',json={'use_model':True}).json()
        run=r['investigations'][0]
        self.assertEqual(run['model_status'],'rejected')
        self.assertEqual(run['report']['finding'],'notification_timeout')
        self.assertNotIn('model_raw',run)

    def test_live_contract_accepts_exact_record_and_policy(self):
        case=copy.deepcopy(CASES[0]);ev=evidence_for(case)
        raw=dict(finding='notification_timeout',citations=[dict(source_id=ev[1]['id'],quote=ev[1]['text']),dict(source_id=POLICIES[0]['id'],quote=POLICIES[0]['text'])])
        with patch.object(server,'model_call',return_value=json.dumps(raw)):
            run=self.client.post('/api/cases/CS-1042/investigate',json={'use_model':True}).json()['investigations'][0]
        self.assertEqual(run['model_status'],'validated')
        raw['citations'][0]['quote']='Notification status: delivered;'
        with self.assertRaises(ValueError):validate_assessment(raw,case,ev,POLICIES)

    def test_model_timeout_preserves_investigation(self):
        with patch.object(server,'model_call',side_effect=TimeoutError):
            r=self.client.post('/api/cases/CS-1042/investigate',json={'use_model':True})
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json()['investigations'][0]['model_status'],'rejected')

    def test_acknowledgement_and_cross_origin(self):
        run=self.investigate()
        self.assertEqual(self.approve(run,acknowledged=False).status_code,422)
        self.assertEqual(self.client.post('/api/logout',headers={'Origin':'https://bad.test'},json={}).status_code,403)
        self.assertEqual(self.client.get('/api/health',headers={'Host':'bad.test'}).status_code,403)


if __name__=='__main__':unittest.main()
