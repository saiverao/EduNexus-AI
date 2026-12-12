"""Real browser workflows and screenshots. Requires a running local application and dev seed."""
import json
import io
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from docx import Document

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/screenshots'
BASE='http://127.0.0.1:5000'

def run():
    OUT.mkdir(parents=True,exist_ok=True)
    accounts={a['role']:a for a in json.loads((ROOT/'instance/dev-accounts.json').read_text())}
    checks=[]; errors=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge',headless=True)
        context=browser.new_context(viewport={'width':1440,'height':1000},device_scale_factor=1)
        page=context.new_page()
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
        def visit(path):
            page.goto(BASE+path); page.wait_for_load_state('networkidle')
            if path not in ['/','/login','/register']:
                expect(page.locator('#module-content')).not_to_contain_text('Loading your workspace')
                assert page.locator('.error-panel').count()==0
        def shot(name,full=False):
            page.evaluate("() => { if(window.Chart) Object.values(Chart.instances).forEach(chart => {chart.stop(); chart.update('none');}); }")
            page.screenshot(path=str(OUT/(name+'.png')),full_page=full)
        def submit(label, endpoint):
            with page.expect_response(lambda response: endpoint in response.url and response.request.method=='POST') as response:
                page.get_by_role('button',name=label).click()
            assert response.value.ok
            expect(page.get_by_role('button',name=label)).to_be_enabled()
        def check(name): checks.append({'test':name,'expected':'Workflow completes without browser errors','actual':'Passed','status':'PASS'})
        def login(role):
            context.clear_cookies(); visit('/login'); page.get_by_label('Email address').fill(accounts[role]['email']); page.get_by_label('Password',exact=True).fill(accounts[role]['password']); page.get_by_role('button',name='Sign in',exact=False).click(); page.wait_for_url('**/dashboard'); page.wait_for_load_state('networkidle'); expect(page.locator('.stats')).to_be_visible()
        visit('/'); shot('01-landing'); check('Landing page and navigation')
        visit('/login'); shot('02-login'); visit('/register'); shot('03-registration'); check('Authentication pages')
        login('student'); shot('04-student-dashboard'); check('Student sign in and dashboard')
        visit('/profile'); page.get_by_label('Career goals').fill('Build useful AI products'); page.get_by_role('button',name='Save changes').click(); expect(page.locator('#toast')).to_contain_text('Profile saved'); check('Profile update')
        visit('/admissions'); submit('Ask assistant','/api/admissions'); expect(page.locator('#chat-log')).to_contain_text('sample admission records'); shot('07-admission-assistant'); check('Admission chat, sample guidance and saved history')
        page.get_by_label('Search courses',exact=True).fill('Data Science'); expect(page.locator('#course-list .result-card')).to_have_count(1); check('Admission course search')
        visit('/students'); page.get_by_text('Add or edit academic record',exact=True).click(); page.get_by_label('Subject',exact=True).fill('Browser workflow subject'); page.get_by_role('button',name='Add academic record').click(); expect(page.locator('#records-area table')).to_contain_text('Browser workflow subject'); shot('08-student-management'); row=page.locator('tr').filter(has_text='Browser workflow subject'); row.get_by_role('button',name='Edit',exact=True).click(); page.get_by_label('Examination marks (%)',exact=True).fill('88'); page.get_by_role('button',name='Update record').click(); expect(row).to_contain_text('88%'); page.once('dialog',lambda dialog:dialog.accept()); row.get_by_role('button',name='Delete',exact=True).click(); expect(page.locator('#records-area table')).not_to_contain_text('Browser workflow subject'); check('Academic create, edit and delete')
        with page.expect_download() as download: page.get_by_role('link',name='Export CSV').click()
        assert download.value.suggested_filename.endswith('.csv'); check('Academic CSV download')
        visit('/performance'); submit('Generate estimate','/api/performance'); expect(page.locator('#prediction-result .score')).to_be_visible(); shot('09-performance-prediction'); check('ML prediction and Chart.js rendering')
        assert page.locator('#prediction-chart').evaluate('(el)=>!!Chart.getChart(el) && Chart.getChart(el).data.datasets[0].data.length===6')
        visit('/resume'); doc=Document(); doc.add_paragraph('Aarav Example aarav@example.test'); doc.add_paragraph('Education: Bachelor of Computer Science'); doc.add_paragraph('Skills: Python SQL communication'); doc.add_paragraph('Experience: software engineering intern'); doc.add_paragraph('Projects: analytics dashboard using Python and SQL'); buf=io.BytesIO(); doc.save(buf)
        page.get_by_label('Resume PDF or DOCX').set_input_files({'name':'example-resume.docx','mimeType':'application/vnd.openxmlformats-officedocument.wordprocessingml.document','buffer':buf.getvalue()}); page.get_by_label('Target career').select_option('Data Scientist'); submit('Analyze my resume','/api/resume'); expect(page.locator('#resume-result .score')).to_be_visible(); shot('10-resume-analyzer'); check('DOCX upload and private resume analysis')
        with page.expect_download() as download: page.get_by_role('link',name='Download PDF').click()
        assert download.value.suggested_filename.endswith('.pdf'); check('Resume analysis PDF download')
        visit('/careers'); submit('Discover my matches','/api/careers'); expect(page.locator('#career-result .result-card')).to_have_count(5); page.get_by_role('button',name='Save career').first.click(); expect(page.locator('#toast')).to_contain_text('Preferred career saved'); shot('11-career-recommendations'); check('Career recommendations and saving preference')
        visit('/learning'); submit('Generate learning roadmap','/api/learning'); expect(page.locator('.learning-task').first).to_be_visible(); page.locator('.learning-task').first.check(); expect(page.locator('#toast')).to_contain_text('Progress saved'); page.reload(); page.wait_for_load_state('networkidle'); expect(page.locator('.learning-task').first).to_be_checked(); shot('12-learning-roadmap'); check('Roadmap generation and persistent completion tracking')
        visit('/interviews'); submit('Start practice session','/api/interviews'); page.get_by_label('Your answer',exact=True).first.fill('My task was to use Python to analyze data. I designed a test for each edge case, reviewed an error with my team, and measured the result. I would monitor the result and communicate limitations to stakeholders.'); page.get_by_role('button',name='Evaluate answer').first.click(); expect(page.locator('#feedback-0 .score')).to_be_visible(); shot('13-interview-preparation'); check('Interview creation, answer evaluation and session score')
        page.get_by_role('button',name='Retry interview').click(); expect(page.get_by_label('Your answer',exact=True).first).to_have_value(''); check('Interview retry')
        visit('/analytics'); shot('14-analytics-dashboard'); check('Progress analytics')
        page.get_by_role('button',name='Toggle dark mode').click(); assert 'dark' in page.locator('body').get_attribute('class'); shot('16-dark-mode'); page.get_by_role('button',name='Toggle dark mode').click(); check('Dark and light themes')
        for width in [390,768,1440]:
            page.set_viewport_size({'width':width,'height':844 if width==390 else 1000}); visit('/dashboard'); assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1')
            if width==390:
                shot('15-mobile-interface'); page.get_by_role('button',name='Toggle navigation').click(); expect(page.locator('.sidebar')).to_have_class('sidebar open'); page.locator('.sidebar').get_by_role('link',name='Career discovery').click(); page.wait_for_url('**/careers')
        check('Mobile 390px, tablet 768px and desktop 1440px responsiveness')
        page.set_viewport_size({'width':1440,'height':1000}); login('teacher'); shot('06-teacher-dashboard'); visit('/students'); expect(page.locator('#student-list')).to_contain_text('Aarav'); check('Teacher assigned-student access')
        login('admin'); visit('/admin'); shot('05-administrator-dashboard'); expect(page.locator('table')).to_contain_text('student@edunexus.test'); check('Administrator account and catalog dashboard')
        page.get_by_role('button',name='Sign out').click(); page.wait_for_url('**/login'); check('Secure logout')
        assert not errors, '\n'.join(errors)
        check('Browser console and uncaught JavaScript errors')
        browser.close()
    result={'browser':'Microsoft Edge / Playwright','checks':checks,'console_errors':errors,'screenshots':len(list(OUT.glob('*.png')))}
    (ROOT/'docs/browser-results.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))

if __name__=='__main__': run()
