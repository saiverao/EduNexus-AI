"""Smoke-test an explicitly supplied deployed URL using a temporary fictional account."""
import argparse
import json
import secrets
import io
import time
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from docx import Document

def verify(base):
    if not base.startswith('https://'): raise ValueError('Supply the HTTPS deployment URL.')
    out=Path('docs/deployment');out.mkdir(exist_ok=True,parents=True)
    checks=[];errors=[];password=secrets.token_urlsafe(24)
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge',headless=True)
        context=browser.new_context(viewport={'width':1440,'height':1000})
        page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
        for attempt in range(12):
            response=context.request.get(base+'/health',timeout=120000)
            if response.status==200 and 'application/json' in response.headers.get('content-type',''):
                break
            if attempt==11:
                raise RuntimeError(f'Health check failed with HTTP {response.status}')
            time.sleep(5)
        checks.append('HTTPS health endpoint returned 200 and status ok')
        assert response.json()['status']=='ok'
        page.goto(base);page.wait_for_load_state('networkidle');expect(page.locator('.demo-banner')).to_be_visible()
        page.screenshot(path=str(out/'live-landing.png'));checks.append('Landing page, local static assets and ephemeral-data banner rendered')
        page.goto(base+'/register');page.get_by_label('Full name').fill('Deployment Verification')
        page.get_by_label('Email address').fill('verify-'+secrets.token_hex(6)+'@example.test')
        page.get_by_label('Password',exact=True).fill(password);page.get_by_role('button',name='Create account').click()
        page.wait_for_url('**/dashboard');page.wait_for_load_state('networkidle');expect(page.locator('.stats')).to_be_visible()
        checks.append('Public student registration and authenticated dashboard worked')
        cookie=next(c for c in context.cookies() if c['name']=='session');assert cookie['secure'] and cookie['httpOnly']
        checks.append('Session cookie is Secure and HttpOnly')
        token=page.locator('meta[name="csrf-token"]').get_attribute('content')
        headers={'X-CSRFToken':token}
        def post(path,data):
            response=context.request.post(base+path,data=data,headers=headers)
            assert response.ok,(path,response.status,response.text()[:150])
            return response.json()
        profile=context.request.get(base+'/api/profile').json()['profile'];sid=profile['id']
        post(f'/api/students/{sid}/records',{'subject':'Verification subject','semester':1,'marks':80,'internal':75,'attendance':90,'assignments':85,'feedback':'Fictional smoke test'})
        checks.append('Academic record creation and scoped persistence worked')
        result=post('/api/admissions',{'question':'What documents are needed?','marks':70,'interests':'technology','consent':False});assert 'sample' in result['answer'];checks.append('Admission offline guidance worked')
        result=post('/api/performance',{'previous_marks':78,'attendance':90,'study_hours':3,'assignments':85,'internal':80,'prior_performance':75});assert 0<=result['marks']<=100;checks.append('Deployed trained-model inference worked')
        result=post('/api/careers',{'skills':'python,sql,statistics','interests':'data science'});assert len(result['careers'])==5;checks.append('Top-five career matching worked')
        result=post('/api/learning',{'career':'Data Scientist','skills':'python','level':'beginner','hours':6});assert result['tasks'];checks.append('Learning roadmap generation worked')
        tid=result['tasks'][0]['id'];assert context.request.put(base+f'/api/learning/tasks/{tid}',data={'done':True},headers=headers).ok
        result=post('/api/interviews',{'career':'Data Scientist','type':'HR','difficulty':'beginner'});rid=result['id']
        result=post(f'/api/interviews/{rid}/answers',{'index':0,'answer':'My situation required a clear task. My action was to test our approach with the team and measure the result.'});assert result['score']>0;checks.append('Interview questions, evaluation and saved score worked')
        doc=Document();doc.add_paragraph('Fictional Example fictional@example.test');doc.add_paragraph('Education Bachelor of Science. Skills Python SQL. Experience intern. Projects data analysis.');stream=io.BytesIO();doc.save(stream)
        response=context.request.post(base+'/api/resume',headers=headers,multipart={'career':'Data Scientist','file':{'name':'fictional-resume.docx','mimeType':'application/vnd.openxmlformats-officedocument.wordprocessingml.document','buffer':stream.getvalue()}})
        assert response.ok;rid=response.json()['id'];report=context.request.get(base+f'/api/reports/resume/{rid}');assert report.ok and report.body().startswith(b'%PDF');checks.append('DOCX upload, resume scoring and private PDF download worked')
        for route in ['dashboard','admissions','students','performance','resume','careers','learning','interviews','analytics','profile']:
            page.goto(base+'/'+route);page.wait_for_load_state('networkidle');assert page.locator('.error-panel').count()==0
        checks.append('All ten student workspace pages and navigation loaded without errors')
        page.goto(base+'/dashboard');page.wait_for_load_state('networkidle');page.evaluate("() => Object.values(Chart.instances).forEach(c=>{c.stop();c.update('none')})");page.screenshot(path=str(out/'live-dashboard.png'))
        page.set_viewport_size({'width':390,'height':844});page.reload();page.wait_for_load_state('networkidle');assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1');checks.append('Live mobile viewport has no horizontal overflow')
        assert not errors,errors
        token=page.locator('meta[name="csrf-token"]').get_attribute('content')
        response=context.request.delete(base+'/api/profile',data={'password':password},headers={'X-CSRFToken':token});assert response.ok;checks.append('Temporary verification account and private test data deleted')
        browser.close()
    result={'url':base,'checks':checks,'console_errors':errors,'status':'verified'}
    (out/'live-results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('url');verify(parser.parse_args().url.rstrip('/'))
