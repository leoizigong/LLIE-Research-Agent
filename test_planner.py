import json
import os
import unittest
from unittest.mock import MagicMock, patch

import agent
import planner


class ModelTests(unittest.TestCase):
    def setUp(self):
        env=patch.dict(os.environ,{'DEEPSEEK_API_KEY':'fixture-only','LLIE_API_BASE':'http://127.0.0.1:18087/v1'})
        env.start()
        self.addCleanup(env.stop)
        self.cfg=agent.read(agent.HERE/'replay.json')

    def mock_api(self,local=False,choice=1):
        api=planner.ChatPlanner('deepseek-flash',deepseek=not local)
        api.client=MagicMock()
        response=api.client.open.return_value.__enter__.return_value
        response.read.return_value=json.dumps({'choices':[{'message':{'content':json.dumps({'choice':choice})}}]}).encode()
        return api

    def test_official_api(self):
        api=self.mock_api()
        with patch.object(agent,'search',return_value=[]):
            result=agent.collect(self.cfg,1,2,api=api)
        request=api.client.open.call_args.args[0]
        self.assertEqual(request.full_url,'https://api.deepseek.com/chat/completions')
        self.assertEqual(request.get_header('Authorization'),'Bearer fixture-only')
        body=json.loads(request.data)
        self.assertEqual(body['response_format']['type'],'json_object')
        self.assertEqual(body['thinking']['type'],'disabled')
        self.assertNotIn('fixture-only',json.dumps(result))
        self.assertNotIn('fixture-only',agent.report(result,[]))
        self.assertIn('DeepSeek API',agent.report(result,[]))

    def test_no_local_auth(self):
        api=self.mock_api(local=True)
        api.select({'candidates':[{'id':1}]})
        self.assertNotIn('Authorization',api.client.open.call_args.args[0].headers)

    def test_local_only(self):
        os.environ['LLIE_API_BASE']='https://example.org/v1'
        with self.assertRaises(ValueError):
            planner.ChatPlanner('model')

    def test_missing_key(self):
        os.environ.pop('DEEPSEEK_API_KEY')
        with self.assertRaises(ValueError):
            planner.ChatPlanner('deepseek-flash',deepseek=True)

    def test_invalid_id(self):
        for idx in (0,999,'1',True):
            with self.assertRaises(RuntimeError),patch.object(agent,'search') as search:
                agent.collect(self.cfg,1,2,api=self.mock_api(choice=idx))
            search.assert_not_called()

    def test_redact(self):
        api=self.mock_api()
        api.client.open.side_effect=RuntimeError('fixture-only')
        with self.assertRaises(RuntimeError) as e:
            agent.collect(self.cfg,1,2,api=api)
        self.assertNotIn('fixture-only',str(e.exception))

    def test_demo(self):
        data=agent.read(agent.HERE/'deepseek-demo/search.json')
        self.assertEqual(len(data['docs']),44)
        self.assertEqual(len(data['steps']),4)
        for h in data['steps']:
            d=h['decision']
            self.assertEqual(d['provider'],'local')
            selected=d['candidates'][d['choice']-1]
            self.assertEqual((selected['topic'],selected['term']),(h['topic'],h['term']))
            self.assertGreaterEqual(h['score'],h['added'])

    def test_truncated(self):
        api=self.mock_api()
        api.client.open.return_value.__enter__.return_value.read.return_value=json.dumps(
            {'choices':[{'finish_reason':'length'}]}).encode()
        with self.assertRaises(ValueError):
            api.select({'candidates':[{'id':1}]})

    def test_feedback(self):
        api=self.mock_api()
        rows=[('Diffusion models for image editing','https://example.com','2025','DDIM inversion feature caching')]
        with patch.object(agent,'search',return_value=rows),patch.object(agent.time,'sleep'):
            r=agent.collect(self.cfg,3,1,api=api)
        first,second,third=r['steps']
        self.assertEqual(first['score'],3)
        self.assertTrue(any(c['action']=='improve' for c in second['decision']['candidates']))
        self.assertTrue(any(c['action']=='debug' for c in third['decision']['candidates']))
        req=api.client.open.call_args.args[0]
        ctx=json.loads(json.loads(req.data)['messages'][1]['content'])
        self.assertEqual(ctx['history'][0]['score'],3)
        self.assertEqual(len(ctx['history']),2)
        self.assertIn(rows[0][0],ctx['titles'])


if __name__=='__main__':
    unittest.main()
