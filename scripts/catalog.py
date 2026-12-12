"""Original demonstration catalogs. No real college offers or deadlines are asserted."""
CAREERS = [
('AI Engineer','python,machine learning,deep learning,communication','Build intelligent applications and language systems','https://www.kaggle.com/learn'),
('Machine Learning Engineer','python,machine learning,statistics,docker','Deploy predictive models and reliable data pipelines','https://scikit-learn.org/stable/user_guide.html'),
('Data Scientist','python,statistics,sql,machine learning','Investigate data and design experiments','https://www.kaggle.com/learn'),
('Data Analyst','sql,excel,statistics,communication','Explain business trends through analytics','https://www.kaggle.com/learn'),
('Software Developer','python,algorithms,git,testing','Build dependable software and solve problems','https://docs.python.org/3/tutorial/'),
('Full Stack Developer','javascript,html,css,sql,python','Build accessible web applications','https://developer.mozilla.org/en-US/docs/Learn_web_development'),
('Cybersecurity Analyst','networking,linux,security,python','Investigate threats and secure systems','https://owasp.org/www-project-web-security-testing-guide/'),
('Cloud Engineer','linux,networking,docker,python','Operate scalable cloud infrastructure','https://kubernetes.io/docs/tutorials/'),
('Robotics Engineer','python,c++,robotics,mathematics','Design sensing and control systems','https://docs.ros.org/'),
('Mechanical Design Engineer','cad,mechanics,mathematics,communication','Design mechanical components and evaluate prototypes','https://ocw.mit.edu/'),
('UI/UX Designer','design,research,figma,communication','Research user needs and design accessible experiences','https://www.w3.org/WAI/tutorials/'),
('Business Analyst','excel,sql,communication,research','Translate business needs into measurable requirements','https://www.khanacademy.org/economics-finance-domain'),
('Product Manager','communication,research,leadership,analytics','Prioritize outcomes and coordinate product teams','https://www.atlassian.com/agile/product-management'),
('Digital Marketing Specialist','seo,analytics,writing,communication','Plan campaigns and measure audience engagement','https://developers.google.com/search/docs/fundamentals/seo-starter-guide')]

COURSES=[('B.Tech Computer Science','Example Institute of Technology','technology',60,'Programming, algorithms and computing systems'),('B.Sc Data Science','Example Science College','data',55,'Statistics, Python and applied analytics'),('B.Des Interaction Design','Example Design School','design',50,'Human-centered research and interface design'),('B.Tech Mechanical Engineering','Example Engineering College','mechanical',60,'Mechanics, CAD and manufacturing')]

def question_bank():
    questions=[]
    for title,skills,description,resource in CAREERS:
        first=skills.split(',')[0]
        for difficulty in ['beginner','intermediate','advanced']:
            questions.extend([
                {'role':title,'type':'technical','difficulty':difficulty,'question':f'How would you use {first} in a {title} project? Explain your approach and how you would test it.','keywords':[first,'test','data','result'],'suggested':f'Define a concrete problem, explain your {first} approach, validate inputs, test edge cases, and measure the result. For {difficulty} level, discuss relevant trade-offs and limitations.'},
                {'role':title,'type':'technical','difficulty':difficulty,'question':f'For a {title}, how would you diagnose a failed project and improve reliability?','keywords':['measure','test','error','monitor'],'suggested':'Reproduce the error, measure the baseline, isolate the cause, test a fix, and monitor results. Explain a trade-off and a concrete example.'},
                {'role':title,'type':'HR','difficulty':difficulty,'question':f'Describe a time you worked with a team to solve a difficult problem as an aspiring {title}.','keywords':['situation','task','action','result'],'suggested':'Use STAR: describe the situation and your task, the action you personally took, and a measurable result. Explain what you learned.'},
                {'role':title,'type':'HR','difficulty':difficulty,'question':'How would you handle conflicting priorities and feedback?','keywords':['priority','communicate','feedback','result'],'suggested':'Clarify priority and impact, communicate constraints, invite feedback, agree on a plan, and review the result.'}])
    return questions
