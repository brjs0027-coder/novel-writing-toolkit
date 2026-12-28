"""Exercise automatic preferences, isolation, assistant scope and editing guards."""
import json,os,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from contextlib import ExitStack
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))


class Learning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        global store,habits,service,editor,engine,model,skill_catalog,voice_chat
        st=ExitStack()
        cls.addClassCleanup(st.close)
        tmp=Path(st.enter_context(tempfile.TemporaryDirectory()))
        st.enter_context(patch.dict(os.environ,XINGJIAN_DATA=str(tmp),XINGJIAN_TOOLKIT=str(tmp/'kit')))
        st.enter_context(patch.object(Path,'home',return_value=tmp))
        (tmp/'host.json').write_text('{"host":"ollama","model":"in-memory"}','utf8')
        import store,habits,service,editor,engine,model,skill_catalog,voice_chat
        assert store.DB.parent==tmp
        st.enter_context(patch.object(skill_catalog,'ROOT',tmp/'fake'))
        store.init()

    def setUp(self):
        self.b=service.api('new',{'title':'片段','body':'他把那把钥匙放回门垫下面。\n\n“你要不要先坐下，喝杯茶？”\n“请问，你能不能等一下？”'})
        self.q='你要不要先坐下，喝杯茶？'
        self.r='你还来干什么？'
        self.p='请问，你能不能等一下？'
        self.mock=self.enterContext(patch.object(model,'run',return_value=(json.dumps(dict(answer='反问比招呼更冷淡。',note='让她打断他。',original=self.q,replacement=self.r,habit='吵架时让人物打断对方。',why='矛盾还没解开。')),{})))

    def api(self,op,local=True,**extra):
        return service.api(op,dict(b=self.b,n=1,**extra),local)

    def save(self,body=None,notes=None,local=True):
        h=self.api('chapter')
        return self.api('save',local,body=h['body'] if body is None else body,notes=h['notes'] if notes is None else notes,rev=h['rev'],title=h['title'],withHabits=True)

    def draft(self):
        return self.api('chapter')['body']

    def pref(self,op,**data):
        return self.api('habitChange',rev=self.api('open')['book']['rev'],action=op,**data)

    def chat(self,scope='passage',query='她们还在吵架，这么客气对吗？',**overrides):
        h=self.api('chapter');quote=self.q if scope=='passage' else ''
        req=dict(b=self.b,n=1,rev=self.api('open')['book']['rev'],chapterRev=h['rev'],host=engine.binding(),
                 language='zh',expectedSkills=[],start=len(h['body'].split(quote,1)[0].encode('utf-16-le'))//2 if quote else 0,
                 quote=quote,scope=scope,question=query,history=[])
        return self.api('studioChat',False,**{k:v for k,v in {**req,**overrides}.items() if k not in ('n','b')})

    def test_auto_and_undo(self):
        result=self.save(self.draft().replace(self.q,self.r))
        self.assertEqual(1,result['habitStatus']['pending'])
        self.save(self.draft().replace(self.r,'回来干什么？'))
        self.assertEqual(self.api('habits')['used'],0)
        result=self.save(self.draft().replace(self.p,'站住！'),local=False)
        self.assertEqual(result['habitStatus']['used'],1)
        self.assertEqual(self.api('habits')['items'][0]['count'],2)
        self.mock.assert_not_called()
        self.assertEqual(self.api('open')['book']['cfg']['skills'],[])
        self.assertEqual(self.api('open')['prefs'],[])
        with store.db(True) as c:
            j=engine.submit(c,self.b,'review')
            prompt=editor.context(c,engine.job(c,j))
            self.assertIn(habits.RULES['dialogue'],prompt)
            self.assertNotIn(self.q,prompt)
            engine.control(c,j,'cancel')
        self.assertEqual(0,self.pref('mute',code='dialogue')['profile']['used'])
        self.assertEqual(1,self.pref('undo')['profile']['used'])
        self.pref('pin',code='dialogue',text='吵架时保留质问。')
        self.chat('chapter')
        self.assertIn('吵架时保留质问。',self.mock.call_args.args[1])
        self.pref('toggle',active=False)
        self.chat('chapter')
        self.assertNotIn('吵架时保留质问。',self.mock.call_args.args[1])
        with self.assertRaises(ValueError):self.chat('patterns')
        self.pref('toggle',active=True)
        self.assertEqual(1,self.api('habits')['used'])
        self.pref('clear',confirm=True)
        self.assertEqual([],self.api('habits')['items'])
        self.assertFalse(self.api('habits')['undo'])
        self.assertIn('站住！',self.draft())

    def test_duplicate_notes_and_isolation(self):
        first=dict(quote=self.q,note='【硬い台詞】你俩刚吵完架，语气冲一点。')
        second=dict(quote=self.p,note='【Stilted talk】')
        self.save(notes=[first]*3)
        self.assertEqual(self.api('habits')['items'][0]['count'],1)
        self.save(notes=[first,second])
        self.assertEqual(self.api('habits')['used'],1)
        self.save(notes=[first,dict(second,note='仅这次【对白不像活人】')])
        self.assertEqual(self.api('habits')['used'],0)
        old=self.api('open')['book']['rev']
        self.pref('pin',text='留一点呼吸。')
        with self.assertRaises(store.Conflict):self.api('habitChange',rev=old,action='clear',confirm=True)
        with self.assertRaises(ValueError):self.api('habitChange',False,rev=old+1,action='clear',confirm=True)
        with self.assertRaises(ValueError):self.pref('pin',text='留一点呼吸。')
        self.b=service.api('new',{'title':'另一本','body':'另一个开头。'})
        self.assertEqual(self.api('habits')['items'],[])

    def test_scope_validation_and_privacy(self):
        self.save('🦊'+self.draft())
        answer=self.chat()
        self.assertEqual(answer['change']['replacement'],self.r)
        self.assertEqual(answer['change']['start'],len(self.draft().split(self.q)[0])+1)
        self.assertEqual(answer['paragraph'],2)
        self.assertEqual(answer['habit'],'吵架时让人物打断对方。')
        self.assertEqual(self.api('habits')['used'],0)
        with self.assertRaises(ValueError):self.chat(start=1)
        with self.assertRaises(ValueError):self.chat(scope='chapter',quote=self.q)
        with self.assertRaises(ValueError):self.chat(chapterRev=999)
        with self.assertRaises(ValueError):self.chat(host='other')
        with self.assertRaises(ValueError):self.chat(expectedSkills=['unknown'])
        self.assertEqual(1,self.mock.call_count)
        self.assertIn('change',self.chat('chapter'))
        self.save(self.draft()+'\n“'+self.q+'”')
        self.assertNotIn('change',self.chat('chapter'))
        self.mock.return_value=('{"answer":"<script>","original":"不在原文里的东西","replacement":"偷换"}',{})
        self.assertNotIn('change',self.chat())
        self.save(notes=[dict(note='他要回去拿箱子。',quote=self.p)])
        self.chat()
        self.assertNotIn('拿箱子',self.mock.call_args.args[1])
        self.chat('patterns')
        prompt=self.mock.call_args.args[1]
        self.assertIn('拿箱子',prompt)
        self.assertNotIn('本章正文',prompt)
        self.assertNotIn('请问，你能不能等一下？\n“你要不要先坐下，喝杯茶？”',prompt)
        def race(*args):
            self.save(self.draft()+'。')
            return '{"answer":"过期"}',{}
        self.mock.side_effect=race
        with self.assertRaises(store.Conflict):self.chat()

    def test_one_off_is_not_a_rule(self):
        notes=[dict(quote=self.q,note='【仅这次】【对白不像活人】给她一句质问。'),
               dict(quote=self.p,note='【今回だけ】敬語を外して')]
        self.save(notes=notes)
        self.assertEqual(self.api('habits')['sources'],[])
        self.save(self.draft().replace(self.q,self.r).replace(self.p,'站住！'))
        self.assertEqual(self.api('habits')['sources'],[])
        self.assertEqual(self.api('habits')['used'],0)

    def test_temporary_chat_and_pause(self):
        self.assertEqual('',self.chat(rememberSuggestions=True,query='这句仅这次改一下')['habit'])
        self.assertEqual('',self.chat(rememberSuggestions=True,intent='【今回だけ】')['habit'])
        self.assertEqual([],self.api('habits')['items'])
        with store.db(True) as c:
            d=store.book(c,self.b)
            cfg=dict(d['cfg'],learn=True)
            c.execute('update books set cfg=? where id=?',(store.enc(cfg),self.b))
            c.execute('insert into prefs(b,example) values(?,?)',(self.b,store.enc(['私有旧样例A','私有旧样例B'])))
        self.pref('toggle',active=False)
        with store.db(True) as c:
            j=engine.submit(c,self.b,'review')
            self.assertNotIn('私有旧样例',editor.context(c,engine.job(c,j)))
            engine.control(c,j,'cancel')

    def test_chat_candidate_approval(self):
        q=self.chat(rememberSuggestions=True)
        self.assertEqual(q['habitStatus']['pending'],1)
        self.assertEqual(self.chat(rememberSuggestions=True)['suggestion'],q['suggestion'])
        self.assertEqual(self.api('habits')['used'],0)
        self.pref('pin',code=q['suggestion'],text='争吵后先发问。')
        self.assertEqual(self.api('habits')['used'],1)
        self.chat('chapter')
        self.assertIn('争吵后先发问。',self.mock.call_args.args[1])
        self.pref('undo')
        self.assertEqual(self.api('habits')['used'],0)
        self.pref('mute',code=q['suggestion'])
        self.assertNotIn('suggestion',self.chat(rememberSuggestions=True))
        self.assertEqual(self.api('habits')['pending'],0)
        self.pref('toggle',active=False)
        self.assertEqual('',self.chat(rememberSuggestions=True)['habit'])

    def test_host_hint_and_retention(self):
        with store.db(True) as c:
            j=engine.submit(c,self.b,'review')
            suggestion='争吵时少用称呼。'
            engine.receive(c,j,dict(summary='可读',issues=[],score=91,styleHint=dict(rule=suggestion,why='第 3 段')),{})
            self.assertNotIn('styleHint',engine.job(c,j)['result'])
            self.assertEqual(habits.profile(c,self.b)['items'][0]['text'],suggestion)
            self.assertEqual([],habits.prompt(c,self.b))
            for i in range(24):habits.offer(c,self.b,1,0,'不同规则'+str(i),'作者反馈')
            self.assertEqual(12,len(habits.profile(c,self.b)['items']))

    def test_no_self_training_and_reversal(self):
        prev=self.draft()
        self.save(prev.replace(self.q,self.r))
        self.save(prev)
        self.assertFalse(self.api('habits')['items'])
        with store.db(True) as c:
            old=store.chapter(c,self.b,1)
            store.save(c,self.b,1,old['rev'],old['title'],prev.replace(self.q,self.r),[],'AI 修订前')
        self.assertFalse(self.api('habits')['items'])


    def test_clear_and_pause_never_backfill_untouched_notes(self):
        first=dict(quote=self.q,note='【对白不像活人】删掉寒暄。')
        second=dict(quote=self.p,note='【对白不像活人】改成一句话。')
        self.save(notes=[first])
        self.pref('clear',confirm=True)
        self.save(self.draft().replace('门垫','花盆'))
        self.assertFalse(any(r.get('note') for r in self.api('habits')['sources']))
        self.pref('toggle',active=False)
        self.save(notes=[first,second])
        self.pref('toggle',active=True)
        self.save(self.draft().replace('花盆','石阶'))
        self.assertFalse(any(r.get('note') for r in self.api('habits')['sources']))
        self.save(notes=[first,dict(second,note='【对白不像活人】这次改成质问。')])
        self.assertEqual(self.api('habits')['items'][0]['count'],1)
        self.assertEqual(len([r for r in self.api('habits')['sources'] if r.get('note')]),1)

    def test_reordering_is_not_a_change_of_style(self):
        orig=self.draft().splitlines()
        self.save('\n'.join(reversed(orig)))
        self.assertFalse(self.api('habits')['sources'])
        self.save(self.draft().replace(self.p,'站住！'))
        self.assertEqual(self.api('habits')['items'][0]['count'],1)
        self.save('\n'.join(reversed(self.draft().splitlines())))
        h=self.api('habits')
        self.assertEqual(h['items'][0]['count'],1)
        self.assertEqual(h['sources'][0]['para'],3)

    def test_exact_word_choices_are_private_until_confirmed(self):
        bodies=['她伸手拿了一只杯子，杯沿有缺口。','他从柜子里翻出另一个杯子。']
        with store.db(True)as c:
            before=store.chapter(c,self.b,1)
            store.save(c,self.b,1,before['rev'],before['title'],'\n'.join(bodies),[],'AI 修订前')
        self.save(self.draft().replace('杯子','茶盏',1))
        self.assertFalse(self.api('habits')['items'])
        self.save(self.draft().replace('杯子','茶盏'))
        x=self.api('habits')['items'][0]
        self.assertEqual(x['terms'],('杯子','茶盏'))
        self.assertFalse(x['active'])
        self.assertEqual(x['count'],2)
        with store.db()as c:self.assertEqual(habits.prompt(c,self.b),[])
        self.mock.assert_not_called()
        self.pref('pin',code=x['code'],text='茶铺里的杯子称作茶盏。')
        with store.db()as c:self.assertEqual(habits.prompt(c,self.b),['茶铺里的杯子称作茶盏。'])
        self.pref('undo')
        with store.db()as c:self.assertEqual(habits.prompt(c,self.b),[])
        self.pref('mute',code=x['code'])
        self.assertFalse(self.api('habits')['pending'])
        self.assertEqual(habits._terms('I found the harbor in early spring.','I found the harbour in early spring.'),('harbor','harbour'))
        self.assertEqual(habits._terms('主人は静かに紅茶を入れた。','主人は静かに珈琲を入れた。'),('紅茶','珈琲'))
        self.assertIsNone(habits._terms('I like dogs.','Dogs.'))

    def test_choose_examples_strictly(self):
        self.save(notes=[dict(quote=self.q,note='请让她先看他。'),dict(quote=self.p,note='不能交给这次分析的内容')])
        self.chat('patterns',samples=[[1,2]])
        prompt=self.mock.call_args.args[1]
        self.assertIn('先看他',prompt)
        self.assertNotIn('不能交给',prompt)
        self.assertNotIn(self.p,prompt)
        for invalid in [None,[],[[1,False]],[[1,2],[1,2]],[[1,3],[1,6]],'all',[[1,{}]],[[0,2]]]:
            with self.assertRaises((ValueError,store.Conflict)):self.chat('patterns',samples=invalid)
        with self.assertRaises(ValueError):self.chat('chapter',samples=[[1,2]])
        self.assertEqual(1,self.mock.call_count)


if __name__=='__main__':unittest.main(verbosity=2)
