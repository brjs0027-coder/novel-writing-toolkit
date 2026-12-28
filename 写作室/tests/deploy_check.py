"""Read-only deployment checks, service and Edge. Run python -B tests/deploy_check.py."""
from contextlib import ExitStack
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'tests'))

class CheckTests(unittest.TestCase):
    def setUp(self):
        temp=Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.dict(os.environ,XINGJIAN_DATA=str(temp/'data'),
                          HOME=str(temp),USERPROFILE=str(temp),XINGJIAN_TOOLKIT=str(temp/'none')))
        self.enterContext(patch.dict(sys.modules))
        self.enterContext(patch.object(Path,'home',return_value=temp))
        import model
        self.enterContext(patch.object(model,'run',side_effect=AssertionError('No inference')))
        self.detect={'codex':'codex-fixture','agy':'agy-fixture'}
        self.enterContext(patch.object(model,'locate',side_effect=lambda n,*a:self.detect.get(n)))
        self.net=self.enterContext(patch('http.client.HTTPConnection'))
        self.net.return_value.getresponse.return_value.__enter__.return_value.status=200
        import deployment, engine, store, service
        self.deployment,self.engine,self.api=deployment,engine,service.api
        self.assertEqual(model.DATA,temp/'data')
        self.path=model.DATA/'host.json'
        store.init()
        engine.HOST=model.agent('codex','')
        self.assertFalse(self.path.exists())

    def reply(self,data,status=200):
        response=self.net.return_value.getresponse.return_value.__enter__.return_value
        response.status=status
        response.read.return_value=data

    def test_current_check_is_read_only_and_skips_ollama_for_a_cli(self):
        opts=dict(currentOnly=True)
        first=self.api('deployment',opts)
        self.assertNotIn('choices',first)
        self.assertNotIn('exe',first['current'])
        self.assertTrue(first['check']['ready'])
        del self.detect['codex']
        self.assertEqual(self.api('deployment',opts)['check']['status'],'missing')
        self.detect['codex']='another-path'
        self.assertEqual(self.api('deployment',opts)['check']['status'],'changed')
        self.assertEqual(self.engine.HOST['exe'],'codex-fixture')
        with self.assertRaisesRegex(ValueError,'电脑'):self.api('deployment',opts,False)
        self.net.assert_not_called()
        self.assertFalse(self.path.exists())

    def test_model_disappearance_supports_latest_alias_without_silent_switch(self):
        self.engine.HOST=self.deployment.model.agent('ollama','writer')
        self.reply(b'{"models":[{"name":"writer:latest"},{"name":"writer:latest"},{"name":"bad value"}]}')
        state=self.api('deployment',{})
        self.assertTrue(state['check']['ready'])
        self.assertEqual(next(i for i in state['choices'] if i['host']=='ollama')['models'],['writer:latest'])
        self.net.assert_called_once_with('127.0.0.1',11434,timeout=.7)
        self.net.return_value.request.assert_called_once_with('GET','/api/tags',headers={'Connection':'close','Accept':'application/json'})
        self.reply(b'{"models":[{"name":"another:1"}]}')
        state=self.api('deployment',{})
        self.assertEqual(state['check']['status'],'model_missing')
        self.assertFalse(state['check']['ready'])
        self.assertTrue(next(i for i in state['choices'] if i['host']=='ollama')['ready'])
        with self.assertRaisesRegex(ValueError,'不在本机'):
            self.api('setDeployment',dict(host='ollama',model='writer'))
        self.assertFalse(self.path.exists())

    def test_local_service_errors_are_distinct_and_redirects_ignored(self):
        self.engine.HOST=self.deployment.model.agent('ollama','writer')
        for code,body,issue in ((200,b'{"models":[]}','empty'),(200,b'{}','invalid'),
                             (301,b'{"models":[]}','invalid'),(200,b'invalid json','invalid'),
                             (200,b' '*1048577,'invalid')):
            with self.subTest(status=code,reason=issue):
                self.reply(body,code)
                self.assertEqual(self.api('deployment',{'currentOnly':True})['check']['status'],issue)
        for error,issue in ((TimeoutError,'timeout'),(ConnectionRefusedError,'offline')):
            self.net.return_value.request.side_effect=error()
            self.assertEqual(self.api('deployment',{'currentOnly':True})['check']['status'],issue)
        self.assertEqual(self.net.call_count,7)
        self.assertEqual(self.net.return_value.close.call_count,7)
        self.assertFalse(self.path.exists())

    def test_conflicting_switch_does_not_change_binding(self):
        from store import Conflict
        with self.assertRaisesRegex(Conflict,'其他窗口'):
            self.api('setDeployment',dict(host='antigravity',model='',expected=['claude','']))
        self.assertEqual(self.engine.HOST['host'],'codex')
        self.assertFalse(self.path.exists())


def verify_window():
    from deploy_ui import fixture
    with sync_playwright() as pw,ExitStack() as stack:
        browser=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--enable-unsafe-swiftshader'])
        stack.callback(browser.close)
        url,_,data,_,calls,switches,_=stack.enter_context(fixture())
        import deployment
        key=data/'host.json'
        before=key.read_bytes()
        page=browser.new_page(viewport={'width':1260,'height':820},service_workers='block')
        page.set_default_timeout(6000)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url)
        page.wait_for_function("()=>!!H&&!!C&&live?.loaded()")
        page.click('#hostSwitch')
        page.locator('#hosts button[data-host=codex]').wait_for()
        assert '命令行入口已找到' in page.inner_text('#deployStatus')
        assert page.is_disabled('#bindClient')
        page.click('[data-host=antigravity]')
        page.fill('#modelName','draft-123')
        page.click('#recheckHost')
        page.wait_for_function("()=>!$('recheckHost').disabled")
        assert page.input_value('#modelName')=='draft-123'
        page.click('[data-host=ollama]')
        assert page.input_value('#modelName')=='test-local:7b'
        deployment.models.return_value=['other:7b']
        page.click('#recheckHost')
        page.wait_for_function("()=>!$('recheckHost').disabled")
        assert page.input_value('#modelName')=='' and page.is_disabled('#bindClient')
        page.click('#recheckHost')
        page.wait_for_function("()=>!$('recheckHost').disabled")
        assert page.input_value('#modelName')=='' and page.is_disabled('#bindClient')
        page.select_option('#modelName','other:7b')
        assert not page.is_disabled('#bindClient')
        deployment.models.side_effect=deployment._ProbeError('offline')
        page.click('#recheckHost')
        page.wait_for_function("()=>!$('recheckHost').disabled")
        assert page.is_disabled('#bindClient') and '未连接' in page.inner_text('[data-host=ollama]')
        for lang in ['zh','en','ja']:
            page.click('#dialog [data-act=close]')
            page.select_option('#languageSwitch select',lang)
            page.click('#hostSwitch')
            page.locator('[data-host=ollama]').wait_for()
            page.set_viewport_size({'width':320,'height':640})
            page.click('[data-host=ollama]')
            assert page.evaluate("()=>['panel','deploySheet','hosts'].every(id=>$(id).scrollWidth<=$(id).clientWidth+1)")
            page.set_viewport_size({'width':1260,'height':820})
        assert not errors,errors
        assert not calls and not switches and key.read_bytes()==before
        print('PASS recheck without side effects, draft preservation, missing tag, three languages at 320px')

if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(CheckTests)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():sys.exit(1)
    verify_window()
