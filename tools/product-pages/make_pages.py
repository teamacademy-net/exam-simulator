"""Theme-ready, SEO-focused product descriptions for the Team Academy exam simulators.

The live theme builds the product page from marked parts of the description:
  <!--description--> ... <!--description-->     short introduction under the title
  <!--course-feature--> ... <!--course-feature-->   main content (accordion items)
  <!--faq--> ... <!--faq-->                       FAQ accordion
Accordion items use the theme's own prod-faq classes and plus/minus icons.
"""
import html, json, os  # run: python3 tools/product-pages/make_pages.py  -> out/<exam>.html (paste with the <> button in Shopify)

S = json.load(open(os.path.join(os.path.dirname(__file__), 'theme-icons.json')))
OUT = os.path.join(os.path.dirname(__file__), 'out')
CENTRE = 'https://teamacademy-net.github.io/exam-simulator/'
STORE = 'https://teamacademy.qa'

TABLE = 'style="width:100%;border-collapse:collapse;margin:10px 0 18px;font-size:15px;line-height:1.5"'
TH = 'style="text-align:left;padding:10px 12px;background:#eef6f5;border:1px solid #d6e2e0;color:#16263d;font-weight:600"'
TD = 'style="padding:10px 12px;border:1px solid #d6e2e0;vertical-align:top"'
TDH = 'style="padding:10px 12px;border:1px solid #d6e2e0;vertical-align:top;font-weight:600;color:#16263d;width:24%"'


def a(url, text):
    ext = not url.startswith(STORE)
    return f'<a href="{url}"{" target=\"_blank\" rel=\"noopener\"" if ext else ""}>{text}</a>'


def table(head, rows, first_col_head=True):
    h = '<tr>' + ''.join(f'<th {TH}>{c}</th>' for c in head) + '</tr>'
    body = ''.join('<tr>' + ''.join(f'<td {TDH if (i == 0 and first_col_head) else TD}>{c}</td>' for i, c in enumerate(r)) + '</tr>' for r in rows)
    return f'<table {TABLE}><thead>{h}</thead><tbody>{body}</tbody></table>'


def ul(items):
    return '<ul>' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'


def ol(items):
    return '<ol>' + ''.join(f'<li>{x}</li>' for x in items) + '</ol>'


def item(title, body):
    return f'''<div class="prod-faq-content">
<div class="prod-faq-main">
<p class="prod-faq-title">{title}</p>
{S['plus']}
{S['minus']}
</div>
<div class="prod-faq-answer-content" style="display:none;">
{body}
</div>
</div>
'''


def page(e):
    n = e['short']
    out = []
    out.append('<!--description-->')
    out.append('<div class="small_desc">')
    for p_ in e['intro']:
        out.append(f'<p>{p_}</p>')
    out.append('</div>')
    out.append('<!--description-->')
    out.append('<!--course-feature-->')
    out.append(f'<h4><b>{e["glance_title"]}</b></h4>')
    out.append(table(['', f'Official {n} exam', 'Team Academy simulator'], e['glance']))
    out.append('<div class="prod-faq">')
    for t, b in e['sections']:
        out.append(item(t, b))
    out.append('</div>')
    out.append(f'<p><small>{e["notice"]}</small></p>')
    out.append('<!--course-feature-->')
    out.append('<!--faq-->')
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": html.unescape(strip(a_))}} for q, a_ in e['faqs']]}
    out.append('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>')
    out.append('<div class="prod-faq">')
    for q, a_ in e['faqs']:
        out.append(item(q, f'<p>{a_}</p>'))
    out.append('</div>')
    out.append('<!--faq-->')
    return '\n'.join(out) + '\n'


def strip(s):
    import re
    return re.sub(r'<[^>]+>', '', s)


ACCESS_STEPS = lambda n: ol([
    'Click <b>Enroll now</b> and complete checkout with the email address you will use to sign in.',
    f'Open the {a(CENTRE, "Team Academy Exam Centre")} and sign in, or register with that same email.',
    f'Your {n} Exam Simulator appears on your dashboard within a minute, marked <i>Active</i> with its end date.',
    'Start the exam whenever you are ready. Your access lasts 90 days from purchase; your order confirmation email also contains the link.',
]) + '<p>If the simulator does not appear after a few minutes, check that you signed in with the email on your order, then contact us on WhatsApp +974 7079 7089 or at info@teamacademy.net with your order number.</p>'

RELATED = [
    a(f'{STORE}/products/pmp-certification-exam-simulator', 'PMP® Exam Simulator'),
    a(f'{STORE}/products/capm-exam-simulator', 'CAPM® Exam Simulator'),
    a(f'{STORE}/products/pmi-acp-exam-simulator', 'PMI-ACP® Exam Simulator'),
    a(f'{STORE}/products/itil-5-foundation-exam-simulator', 'ITIL® 5 Foundation Exam Simulator'),
]
TM = 'PMP®, CAPM®, PMI-ACP® and PMI® are registered marks of the Project Management Institute, Inc.'
NOTICE = (f'{TM} All questions in Team Academy exam simulators are original practice questions written by Team Academy from the official '
          'exam content outline; none are taken from a PMI exam. PMI does not publish a passing score, so the simulator uses 70% as a readiness target, not an official pass mark.')

PMP = dict(
    key='pmp', short='PMP', handle='pmp-certification-exam-simulator', sku='PMP-SIM', title='PMP Exam Simulator',
    seo_title='PMP Exam Simulator 2026 – Full Mock Exam | Team Academy',
    seo_desc='Practise for the new 2026 PMP exam: 180 original questions in 240 minutes, case studies, two breaks and scores by domain. 90-day online access.',
    alt='PMP Exam Simulator by Team Academy: 180 questions, 240 minutes, 3 months access',
    intro=[
        'The <b>PMP® Exam Simulator</b> by Team Academy is a full-length, timed PMP mock exam built on PMI’s <b>2026 PMP Examination Content Outline</b>, '
        'the blueprint for every PMP exam taken since 9 July 2026. You answer <b>180 original practice questions in 240 minutes</b>, starting with two case studies, '
        'with two optional 10-minute breaks, as in the real exam.',
        'Every question has an explanation, and your score report shows how you performed in People, Process and Business Environment, '
        'so you know what to study before you book the real exam. Access lasts <b>90 days</b> and works in your browser on a laptop, tablet or phone.',
    ],
    glance_title='PMP® Exam Simulator at a glance: how it compares with the real 2026 PMP exam',
    glance=[
        ['Questions', '180, including a small number of unscored pretest questions', '180 original practice questions, all scored'],
        ['Time and breaks', '240 minutes, with two 10-minute breaks', '240 minutes; two optional 10-minute breaks pause the exam clock'],
        ['Domains', 'People 33% · Process 41% · Business Environment 26%', 'Same weighting: 59 People, 74 Process and 47 Business Environment questions'],
        ['Approaches', 'Predictive, agile and hybrid (about 40% predictive, 60% agile or hybrid)', 'About 40% predictive and 60% agile or hybrid scenarios'],
        ['Question formats', 'Scenario-based questions, including multiple choice, multiple response, graphic-based and interactive items', '2 case studies (20 questions), 9 graphic-based items, multiple response, drag and drop, matching, ordering and pull-down'],
        ['Result', 'Pass or fail; PMI does not publish a passing score', 'Score by domain with explanations; 70% readiness target'],
        ['Where', 'Pearson VUE test centre or online proctored', 'Online in your browser, any device, for 90 days'],
    ],
    sections=[
        ('About the PMP® certification',
         '<p>The Project Management Professional (PMP)® certification from the Project Management Institute (PMI) is the most widely recognised credential for '
         'experienced project managers. It shows that you can lead people, run projects with predictive, agile and hybrid approaches, and keep project work tied to business value.</p>'
         '<p><b>Eligibility (summary).</b> You need either a four-year degree and 36 months of experience leading projects, or a secondary diploma or associate degree and '
         '60 months of experience leading projects. Both routes also need 35 hours of project management education, or an active CAPM® certification. '
         f'PMI has announced updates to its training-hour rules from late 2026, so always confirm the current requirements on the {a("https://www.pmi.org/certifications/project-management-pmp", "official PMP page")}.</p>'),
        ('What changed in the 2026 PMP exam',
         '<p>PMI launched the updated PMP exam on 9 July 2026. The main changes you will notice in the questions are:</p>'
         + ul([
             '<b>New domain weighting:</b> Business Environment rises from 8% to 26%, People moves from 42% to 33% and Process from 50% to 41%.',
             '<b>Outcomes and value:</b> more questions ask what best protects business value, benefits and stakeholder alignment, not only scope, schedule and cost.',
             '<b>AI, sustainability and stakeholder engagement</b> now appear inside project scenarios.',
             '<b>Longer exam:</b> 180 questions in 240 minutes, with two 10-minute breaks.',
         ])
         + f'<p>The simulator follows these changes, so you practise against the exam you will actually sit. Read PMI’s summary: {a("https://www.pmi.org/certifications/project-management-pmp/new-exam", "What’s new in the updated PMP exam")}.</p>'),
        ('PMP exam domains and syllabus covered',
         table(['Domain', 'Weight', 'Questions in the simulator', 'What it covers'], [
             ['People', '33%', '59', 'Leading and empowering teams, building shared understanding, stakeholder engagement, conflict resolution, coaching and team performance'],
             ['Process', '41%', '74', 'Planning and delivering scope, schedule, budget and quality; managing risk, change, procurement and communications; choosing the right delivery approach'],
             ['Business Environment', '26%', '47', 'Strategy and value, benefits realisation, governance and compliance, organisational change, sustainability and the responsible use of AI'],
         ])
         + '<p>Questions mix predictive, agile and hybrid situations in every domain, in roughly the same 40/60 balance the real exam uses.</p>'),
        ('Question types you will practise',
         ul([
             '<b>Case studies:</b> two longer project scenarios at the start of the exam, each followed by linked questions.',
             '<b>Multiple choice:</b> one best answer, written as realistic “what should the project manager do next?” situations.',
             '<b>Multiple response:</b> choose all the correct answers.',
             '<b>Graphic-based questions:</b> earned value tables, burndown charts, network diagrams, risk matrices and control charts.',
             '<b>Interactive items:</b> drag and drop, matching, ordering and pull-down (fill-in-the-blank) questions.',
         ])),
        ('Simulator features',
         ul([
             'Real exam timing with a countdown clock and a time-up warning.',
             'Two optional breaks: the clock pauses and the finished section locks, as in the real exam.',
             'Flag for review, a review screen before you end each section, an on-screen calculator and text-size controls.',
             'Automatic saving: stop at any time and continue later, even on another device.',
             'An explanation for every question, and a score report by domain with performance ratings.',
             'Unlimited retakes during your 90-day access, with your recent results kept on your dashboard.',
         ])),
        ('Who this PMP simulator is for',
         ul([
             'Candidates booked on, or planning to book, the 2026 PMP exam who want a realistic full-length rehearsal.',
             'Project managers who prepared for the old exam and need to adjust to the new domain weighting.',
             'Learners finishing a PMP exam prep course who want to measure their readiness before exam day.',
             'Repeat candidates who want to find their weak domains before their next attempt.',
         ])),
        ('How the simulator helps you prepare',
         ol([
             '<b>Take a baseline exam</b> under real conditions, ideally early in your preparation, to see your starting point by domain.',
             '<b>Study your weak domains</b> using the explanations and the official PMP content outline.',
             '<b>Practise stamina:</b> four hours of focused reading is a skill; the full-length format and breaks build it.',
             '<b>Rehearse the final week:</b> retake the exam a few days before your test date to check your timing and pacing.',
         ])
         + '<p>Treat your first attempt as your most honest readiness score: retakes use the same 180 questions. Aim to score above 70% consistently before you book.</p>'),
        ('How to get access after purchase', ACCESS_STEPS('PMP')),
        ('Official PMI resources and related Team Academy programmes',
         ul([
             f'PMI: {a("https://www.pmi.org/certifications/project-management-pmp", "PMP certification, eligibility and exam fees")}',
             f'PMI: {a("https://www.pmi.org/certifications/project-management-pmp/new-exam", "What’s new in the 2026 PMP exam")}',
             f'Team Academy: {a(f"{STORE}/products/pmp-certification-course", "PMP certification training in Doha, Qatar")} for your 35 hours of project management education',
             f'Team Academy: {a(f"{STORE}/collections/project-management", "all project management programmes")} · {a(f"{STORE}/pages/free-demo-class", "request a free demo class")} · {a(f"{STORE}/pages/training-calendar", "course calendar")}',
             f'More simulators: {RELATED[1]} · {RELATED[2]}',
         ])),
    ],
    notice=NOTICE,
    faqs=[
        ('How many questions are on the PMP exam in 2026, and how long is it?',
         'The updated PMP exam has 180 questions and a testing time of 240 minutes, with two 10-minute breaks. The PMP Exam Simulator uses the same 180-question, 240-minute format with two optional breaks.'),
        ('Is this PMP simulator based on the new 2026 Exam Content Outline?',
         'Yes. The questions follow the 2026 PMP Examination Content Outline: People 33%, Process 41% and Business Environment 26%, with about 40% predictive and 60% agile or hybrid scenarios, including AI, sustainability and value delivery.'),
        ('What is the passing score for the PMP exam?',
         'PMI does not publish a passing score or a fixed number of correct answers. Your official result is pass or fail, with a performance rating for each domain. The simulator uses 70% as a readiness target and rates each domain in the same way.'),
        ('Are these real PMP exam questions?',
         'No. Every question is an original practice question written by Team Academy from the official content outline. Using leaked exam content goes against PMI’s exam confidentiality rules, and scenario practice prepares you better than memorising answers.'),
        ('How many times can I take the PMP mock exam?',
         'As many times as you like during your 90-day access. Retakes use the same 180 questions with the answer options shuffled, so treat your first attempt as your honest readiness score.'),
        ('How do I access the simulator after I buy it?',
         'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The PMP Exam Simulator appears on your dashboard within a minute.'),
        ('Can I use the PMP simulator on my phone or tablet?',
         'Yes. It runs in any modern browser on a laptop, tablet or phone. For the most exam-like practice, use a laptop or desktop, as you will in the real exam.'),
        ('Who is eligible for the PMP exam?',
         'You need a four-year degree and 36 months of experience leading projects, or a secondary diploma and 60 months of experience, plus 35 hours of project management education or an active CAPM certification. Check PMI’s PMP page for the current rules.'),
        ('Does the simulator count towards my 35 hours of project management education?',
         'No. The simulator is exam practice, not training. Team Academy’s PMP certification course in Doha covers the education requirement; the simulator then checks that you are ready for the exam.'),
        ('Can I stop the exam and continue later?',
         'Yes. Your progress is saved automatically, so you can close the browser and continue later on the same or another device. The exam clock only runs while the exam is open.'),
    ],
)

CAPM = dict(
    key='capm', short='CAPM', handle='capm-exam-simulator', sku='CAPM-SIM', title='CAPM Exam Simulator',
    seo_title='CAPM Exam Simulator – 150-Question Mock Exam | Team Academy',
    seo_desc='Full-length CAPM practice exam: 150 original questions in 3 hours across all four ECO domains, with explanations and domain scores. 90-day online access.',
    alt='CAPM Exam Simulator by Team Academy: 150 questions, 3 hours',
    intro=[
        'The <b>CAPM® Exam Simulator</b> by Team Academy is a full-length, timed practice exam for PMI’s Certified Associate in Project Management (CAPM)® certification. '
        'You answer <b>150 original questions in 3 hours</b> across all four domains of the current CAPM Examination Content Outline: project management fundamentals, '
        'predictive methods, agile frameworks and business analysis.',
        'Like the real exam, it has two sections of 75 questions with an optional 10-minute break in between. Every question has an explanation and your score report '
        'shows each domain, so you can close gaps before exam day. Access lasts <b>90 days</b> and works in your browser on any device.',
    ],
    glance_title='CAPM® Exam Simulator at a glance: how it compares with the real CAPM exam',
    glance=[
        ['Questions', '150: 135 scored and 15 unscored pretest questions', '150 original practice questions, all scored'],
        ['Time and break', '180 minutes; one optional 10-minute break after question 75', '180 minutes; optional 10-minute break after question 75 (clock paused)'],
        ['Domains', 'Fundamentals 36% · Predictive 17% · Agile 20% · Business Analysis 27%', 'Same weighting: 54 · 26 · 30 · 40 questions'],
        ['Question formats', 'Multiple choice, multiple response, matching, hotspot and other interactive items', 'Multiple choice (6 with exhibits), multiple response, matching, drag and drop, hotspot and ordering'],
        ['Result', 'Pass or fail with a rating per domain; PMI does not publish a passing score', 'Score by domain with explanations; 70% readiness target'],
        ['Where', 'Pearson VUE test centre or online proctored; offered in several languages, including Arabic', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the CAPM® certification',
         '<p>The CAPM® from the Project Management Institute (PMI) is an entry-level project management certification. It proves you understand the fundamentals, '
         'predictive and agile ways of working, and business analysis, and it needs no project experience.</p>'
         '<p><b>Eligibility.</b> A secondary degree (such as a high school diploma or equivalent) and at least 23 hours of project management education completed before the exam. '
         f'Full details are on PMI’s {a("https://www.pmi.org/certifications/certified-associate-capm", "official CAPM page")}.</p>'),
        ('CAPM exam domains and syllabus covered',
         table(['Domain', 'Weight', 'Questions in the simulator', 'What it covers'], [
             ['Project Management Fundamentals and Core Concepts', '36%', '54', 'Project life cycles and processes, planning, roles and responsibilities, following and executing plans, common problem-solving tools'],
             ['Predictive, Plan-Based Methodologies', '17%', '26', 'When to use a predictive approach, project management plans and schedules, documentation and controls'],
             ['Agile Frameworks/Methodologies', '20%', '30', 'When to use an adaptive approach, planning iterations, documentation and controls, the Scrum and Kanban roles, events and artefacts'],
             ['Business Analysis Frameworks', '27%', '40', 'Business analysis roles, stakeholder communication, gathering and validating requirements, product roadmaps and how the project approach shapes requirements'],
         ])),
        ('Question types you will practise',
         ul([
             '<b>Multiple choice:</b> one best answer, from definitions to short project situations.',
             '<b>Exhibit questions:</b> network diagrams, Gantt charts, Kanban boards and product roadmaps.',
             '<b>Multiple response:</b> choose all the correct answers.',
             '<b>Interactive items:</b> matching, drag and drop, hotspot (pull-down) and ordering questions.',
         ])),
        ('Simulator features',
         ul([
             'Real exam timing with a countdown clock.',
             'Two sections of 75 questions; the optional break pauses the clock and the first section then locks, as in the real exam.',
             'Flag for review, a review screen, an on-screen calculator and text-size controls.',
             'Automatic saving: stop at any time and continue later, even on another device.',
             'An explanation for every question and a score report by domain.',
             'Unlimited retakes during your 90-day access.',
         ])),
        ('Who this CAPM simulator is for',
         ul([
             'Students and recent graduates starting a project management career.',
             'Team members, coordinators and business analysts who work on projects and want a recognised credential.',
             'Learners who have completed their 23 hours of project management education and want to test their readiness.',
             'Professionals planning to move on to the PMP® later (an active CAPM also meets the PMP education requirement).',
         ])),
        ('How the simulator helps you prepare',
         ol([
             '<b>Take a baseline exam</b> to see where you stand in each of the four domains.',
             '<b>Focus on business analysis and agile</b> if those are new to you: together they make up almost half of the exam.',
             '<b>Learn from the explanations,</b> then review the matching part of the CAPM content outline.',
             '<b>Rehearse the full three hours</b> a few days before your exam to check your pacing (about 72 seconds per question).',
         ])
         + '<p>Treat your first attempt as your honest readiness score: retakes use the same 150 questions. Aim to score above 70% consistently before you book.</p>'),
        ('How to get access after purchase', ACCESS_STEPS('CAPM')),
        ('Official PMI resources and related Team Academy programmes',
         ul([
             f'PMI: {a("https://www.pmi.org/certifications/certified-associate-capm", "CAPM certification, eligibility and exam fees")}',
             f'Team Academy: {a(f"{STORE}/collections/project-management", "project management programmes")} · {a(f"{STORE}/pages/free-demo-class", "request a free demo class")} · {a(f"{STORE}/pages/training-calendar", "course calendar")}',
             f'More simulators: {RELATED[0]} · {RELATED[2]}',
         ])),
    ],
    notice=NOTICE,
    faqs=[
        ('How many questions are on the CAPM exam, and how long is it?',
         'The CAPM exam has 150 questions (135 scored and 15 unscored pretest questions) and 180 minutes of testing time, split into two sections of 75 questions with an optional 10-minute break. The simulator uses the same format.'),
        ('What topics does the CAPM exam cover?',
         'Four domains: Project Management Fundamentals and Core Concepts (36%), Predictive, Plan-Based Methodologies (17%), Agile Frameworks/Methodologies (20%) and Business Analysis Frameworks (27%). The simulator follows the same weighting.'),
        ('Do I need project experience for the CAPM?',
         'No. You need a secondary degree, such as a high school diploma, and 23 hours of project management education completed before the exam.'),
        ('What is the CAPM passing score?',
         'PMI does not publish a passing score. Your official result is pass or fail with a performance rating for each domain. The simulator uses 70% as a readiness target.'),
        ('Should I take the CAPM or the PMP?',
         'The CAPM suits you if you are early in your career or do not yet have the 36 to 60 months of experience leading projects that the PMP requires. An active CAPM also meets the 35-hour education requirement when you later apply for the PMP.'),
        ('Are these real CAPM exam questions?',
         'No. All questions are original practice questions written by Team Academy from the official CAPM content outline.'),
        ('How many times can I take the CAPM practice exam?',
         'As many times as you like during your 90-day access. Retakes use the same questions with the answer options shuffled.'),
        ('How do I access the simulator after I buy it?',
         'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The CAPM Exam Simulator appears on your dashboard within a minute.'),
        ('Is the simulator available in Arabic?',
         'The simulator is in English. The official CAPM exam is offered in several languages, including Arabic.'),
    ],
)

ACP = dict(
    key='pmi-acp', short='PMI-ACP', handle='pmi-acp-exam-simulator', sku='PMI-ACP-SIM', title='PMI-ACP Exam Simulator',
    seo_title='PMI-ACP Exam Simulator – Full Agile Mock Exam | Team Academy',
    seo_desc='Practise for the PMI-ACP exam: 120 original agile questions in 3 hours across Mindset, Leadership, Product and Delivery. Explanations, 90-day access.',
    alt='PMI-ACP Exam Simulator by Team Academy: 120 questions, 3 hours',
    intro=[
        'The <b>PMI-ACP® Exam Simulator</b> by Team Academy is a full-length, timed practice exam for the PMI Agile Certified Practitioner (PMI-ACP)® certification, '
        'built on PMI’s current <b>PMI-ACP Examination Content Outline</b> (2024). You answer <b>120 original agile questions in 3 hours</b> across the four domains: '
        'Mindset, Leadership, Product and Delivery.',
        'Scenarios draw on Scrum, Kanban, Lean, XP and scaled agile, as the methodology-neutral real exam does. Every question has an explanation and your score report '
        'shows each domain. Access lasts <b>90 days</b> and works in your browser on any device.',
    ],
    glance_title='PMI-ACP® Exam Simulator at a glance: how it compares with the real PMI-ACP exam',
    glance=[
        ['Questions', '120', '120 original practice questions, all scored'],
        ['Time and break', '180 minutes; one 10-minute break', '180 minutes; optional 10-minute break after question 60 (clock paused)'],
        ['Domains', 'Mindset 28% · Leadership 25% · Product 19% · Delivery 28%', 'Same weighting: 34 · 30 · 23 · 33 questions'],
        ['Question formats', 'Multiple-choice, scenario-based questions', 'Mostly multiple choice (6 with charts), plus multiple response, drag and drop and matching'],
        ['Result', 'Pass or fail; PMI does not publish a passing score', 'Score by domain with explanations; 70% readiness target'],
        ['Where', 'Pearson VUE test centre or online proctored; offered in several languages, including Arabic', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the PMI-ACP® certification',
         '<p>The PMI-ACP® from the Project Management Institute (PMI) recognises practitioners who apply agile principles and practices across methods such as Scrum, Kanban, Lean and XP. '
         'PMI describes it as a methodology-agnostic, experience-based certification.</p>'
         '<p><b>Eligibility (summary).</b> A secondary diploma or higher; agile experience through one of these routes: 2 years of agile experience in the past 5 years, '
         'a degree from a GAC-accredited programme plus 1 year, a third-party agile certification plus 1 year, or an active PMP®; and 21 hours of agile training. '
         f'See the {a("https://www.pmi.org/certifications/agile-acp", "official PMI-ACP page")} for full details.</p>'),
        ('PMI-ACP exam domains and syllabus covered',
         table(['Domain', 'Weight', 'Questions in the simulator', 'What it covers'], [
             ['Mindset', '28%', '34', 'Agile values and principles, a culture of transparency and trust, psychological safety, and choosing the right approach for the context'],
             ['Leadership', '25%', '30', 'Servant leadership, empowering self-organising teams, coaching, collaboration with stakeholders and resolving impediments'],
             ['Product', '19%', '23', 'Delivering value, product vision and roadmaps, backlog refinement and prioritisation, and learning from customer feedback'],
             ['Delivery', '28%', '33', 'Iterative and incremental delivery, flow and WIP limits, estimating and forecasting, quality practices, metrics and continuous improvement'],
         ])
         + f'<p>Read the {a("https://www.pmi.org/-/media/pmi/documents/public/pdf/certifications/agile-certified-exam-outline.pdf", "official PMI-ACP Examination Content Outline (PDF)")} for every task in each domain.</p>'),
        ('Question types you will practise',
         ul([
             '<b>Scenario-based multiple choice:</b> what should the agile practitioner, team or product owner do next?',
             '<b>Chart questions:</b> burnup and velocity charts, cumulative flow diagrams, Kanban boards and cycle-time charts.',
             '<b>Multiple response, drag and drop and matching</b> items for extra practice applying concepts.',
         ])),
        ('Simulator features',
         ul([
             'Real exam timing with a countdown clock.',
             'Two sections of 60 questions; the optional break pauses the clock and the first section then locks.',
             'Flag for review, a review screen, an on-screen calculator and text-size controls.',
             'Automatic saving: stop at any time and continue later, even on another device.',
             'An explanation for every question and a score report by domain.',
             'Unlimited retakes during your 90-day access.',
         ])),
        ('Who this PMI-ACP simulator is for',
         ul([
             'Scrum Masters, agile coaches, product owners and agile team members preparing for the PMI-ACP.',
             'Project managers moving from predictive to agile or hybrid delivery.',
             'PMP® holders adding an agile certification.',
             'Candidates who have completed their 21 hours of agile training and want to check their readiness.',
         ])),
        ('How the simulator helps you prepare',
         ol([
             '<b>Take a baseline exam</b> to see your starting point in Mindset, Leadership, Product and Delivery.',
             '<b>Think beyond one framework:</b> the explanations show why an answer fits agile principles, not only Scrum rules.',
             '<b>Practise reading charts</b> such as cumulative flow and burnup, which many candidates find hardest.',
             '<b>Rehearse the full three hours</b> before your exam date to check your pacing (90 seconds per question).',
         ])
         + '<p>Treat your first attempt as your honest readiness score: retakes use the same 120 questions. Aim to score above 70% consistently before you book.</p>'),
        ('How to get access after purchase', ACCESS_STEPS('PMI-ACP')),
        ('Official PMI resources and related Team Academy programmes',
         ul([
             f'PMI: {a("https://www.pmi.org/certifications/agile-acp", "PMI-ACP certification, eligibility and exam fees")}',
             f'PMI: {a("https://www.pmi.org/-/media/pmi/documents/public/pdf/certifications/agile-certified-exam-outline.pdf", "PMI-ACP Examination Content Outline (PDF)")}',
             f'Team Academy: {a(f"{STORE}/collections/project-management", "project management and agile programmes")} · {a(f"{STORE}/pages/free-demo-class", "request a free demo class")} · {a(f"{STORE}/pages/training-calendar", "course calendar")}',
             f'More simulators: {RELATED[0]} · {RELATED[1]}',
         ])),
    ],
    notice=NOTICE,
    faqs=[
        ('How many questions are on the PMI-ACP exam, and how long is it?',
         'The PMI-ACP exam has 120 questions and 3 hours of testing time, with one 10-minute break. The simulator uses the same 120-question, 180-minute format.'),
        ('What does the PMI-ACP exam cover?',
         'Four domains from the 2024 Examination Content Outline: Mindset (28%), Leadership (25%), Product (19%) and Delivery (28%). The simulator follows the same weighting.'),
        ('Is the PMI-ACP exam only about Scrum?',
         'No. The exam is methodology-neutral. Questions draw on Scrum, Kanban, Lean, XP and other agile and hybrid practices, and test whether you can apply agile principles in context.'),
        ('Who is eligible for the PMI-ACP?',
         'You need a secondary diploma or higher, agile experience (2 years in the past 5 years, or 1 year with a GAC-accredited degree or a third-party agile certification, or an active PMP), and 21 hours of agile training.'),
        ('What is the PMI-ACP passing score?',
         'PMI does not publish a passing score. The simulator uses 70% as a readiness target and rates each domain.'),
        ('Are these real PMI-ACP exam questions?',
         'No. All questions are original practice questions written by Team Academy from the official PMI-ACP content outline.'),
        ('How many times can I take the PMI-ACP practice exam?',
         'As many times as you like during your 90-day access. Retakes use the same questions with the answer options shuffled.'),
        ('How do I access the simulator after I buy it?',
         'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The PMI-ACP Exam Simulator appears on your dashboard within a minute.'),
    ],
)

PC_FND = 'https://www.peoplecert.org/browse-certifications/it-governance-and-service-management/ITIL-1/itil-5-foundation-version-50-4154'
PC_BRIDGE = 'https://www.peoplecert.org/browse-certifications/it-governance-and-service-management/ITIL-1/itil-foundation-bridge-version-5-4158'
PC_FAQ = 'https://www.peoplecert.org/help-and-support/faq-itil'
ITIL_NEWS = 'https://itil.com/Itil-News-and-Announcements/itil-version-5-foundation-whats-new-guide'
ITIL_TM = 'ITIL® is a registered trademark of the PeopleCert group.'

ITIL = dict(
    key='itil', short='ITIL 5 Foundation', handle='itil-5-foundation-exam-simulator', sku='ITIL5-SIM', title='ITIL 5 Foundation Exam Simulator',
    seo_title='ITIL 5 Foundation Exam Simulator – 200 Questions | Team Academy',
    seo_desc='Practise for ITIL Foundation (Version 5): 200 original questions in five 40-question sets on the PeopleCert syllabus. Explanations, 90-day access.',
    alt='ITIL 5 Foundation Exam Simulator by Team Academy: 200 questions in five 40-question sections',
    intro=[
        'The <b>ITIL® 5 Foundation Exam Simulator</b> by Team Academy is a timed practice exam for the new <b>ITIL® Foundation (Version 5)</b> certification, '
        'which PeopleCert launched in February 2026. It is built on the official <b>ITIL Foundation (Version 5) syllabus</b>: you get <b>200 original questions</b> '
        'in five sections of 40, and every section follows the same category weighting as the real 40-question exam.',
        'Each section is a full-syllabus set you can pace like the real exam (about 60 minutes), with an optional break between sections. Every question has an '
        'explanation, the pass mark is the official 65%, and your score report shows each syllabus category. Access lasts <b>90 days</b> and works in your browser on any device.',
    ],
    glance_title='ITIL® 5 Foundation Exam Simulator at a glance: how it compares with the real ITIL Foundation (Version 5) exam',
    glance=[
        ['Questions', '40 multiple-choice questions', '200 original questions in five sections of 40; each section is a complete exam-style set'],
        ['Time', '60 minutes; candidates sitting the exam in a non-native language may get 25% extra time (75 minutes)', '300 minutes in total, about 60 minutes a section; optional 10-minute break after each section (clock paused)'],
        ['Syllabus weighting', 'Value System 40% · Key terms 30% · Four dimensions 10% · Lifecycle 10% · Value streams 5% · ITIL and AI 2.5% · Other frameworks 2.5%',
         'Same weighting in every section: 16 · 12 · 4 · 4 · 2 · 1 · 1 questions'],
        ['Question format', 'Multiple choice, one correct answer, closed book', 'Same: one correct answer from four options'],
        ['Pass mark', '65% (26 of 40); no negative marking', '65% (130 of 200); score by syllabus category, with an explanation for every question'],
        ['Where', 'Online with a PeopleCert remote proctor (webcam and microphone); English and eight other languages', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the ITIL® Foundation (Version 5) certification',
         '<p>ITIL® Foundation (Version 5) is the entry-level certification of the current ITIL framework, owned and examined by PeopleCert. It covers the core concepts '
         'for managing digital products and services across their whole lifecycle, including how AI is changing service management.</p>'
         '<p><b>Eligibility.</b> There are no prerequisites, and PeopleCert allows self-study as well as accredited training. The exam is taken online with a PeopleCert '
         'proctor and is offered in English, Chinese, French, German, Italian, Japanese, Polish, Portuguese (Brazil) and Spanish. '
         f'See the {a(PC_FND, "official ITIL Foundation (Version 5) page")} for prices and booking.</p>'),
        ('What is new in ITIL 5 compared with ITIL 4',
         ul([
             '<b>Product and service lifecycle:</b> a lifecycle of eight activities (Discover, Design, Acquire, Build, Transition, Operate, Deliver, Support) now frames the guidance.',
             '<b>AI throughout:</b> a dedicated syllabus category, ITIL and AI, and guidance on using and governing AI in service management.',
             '<b>Digital products and services:</b> the focus widens from IT services to digital products and the value they create for every stakeholder.',
             '<b>Complexity and sustainability:</b> more guidance on working in complex, changing environments and on sustainable value.',
         ])
         + f'<p><b>Already ITIL 4 certified?</b> PeopleCert offers the {a(PC_BRIDGE, "ITIL Foundation Bridge (Version 5)")}: a 20-question, 30-minute exam (65% to pass, English only) '
           f'that covers only the changes. ITIL 4 Foundation also remains a recognised prerequisite for the Version 5 upper-level modules. Read the {a(ITIL_NEWS, "official guide to what is new")}.</p>'),
        ('ITIL 5 Foundation syllabus and exam weighting covered',
         table(['Syllabus category', 'Weight', 'Official exam', 'Simulator (per section · total)'], [
             ['ITIL Value System', '40%', '16', '16 · 80'],
             ['Key ITIL terms and definitions', '30%', '12', '12 · 60'],
             ['Four dimensions', '10%', '4', '4 · 20'],
             ['Product and service lifecycle', '10%', '4', '4 · 20'],
             ['Value streams', '5%', '2', '2 · 10'],
             ['ITIL and AI', '2.5%', '1', '1 · 5'],
             ['ITIL and other frameworks (such as DevOps and PRINCE2)', '2.5%', '1', '1 · 5'],
             ['<b>Total</b>', '<b>100%</b>', '<b>40</b>', '<b>40 · 200</b>'],
         ])
         + '<p>Because every section mirrors the official weighting, each one works as a stand-alone mock exam, and the category report shows where to study next.</p>'),
        ('Question types you will practise',
         ul([
             '<b>Definition questions:</b> the key ITIL terms that make up almost a third of the exam.',
             '<b>“Best describes” questions:</b> choosing the most accurate statement about a concept, where two options look close.',
             '<b>Short workplace scenarios:</b> which part of the value system, lifecycle activity or dimension applies to a situation.',
             '<b>Version 5 topics:</b> questions on the new lifecycle, value streams and ITIL and AI, so the new content does not surprise you.',
         ])),
        ('Simulator features',
         ul([
             'A countdown clock for the whole exam, with optional 10-minute breaks after questions 40, 80, 120 and 160; the clock pauses and the finished section locks.',
             'Every answer you select is saved and marked, and you can submit the exam at any point.',
             'Flag for review, a review screen and text-size controls.',
             'Automatic saving: stop at any time and continue later, even on another device.',
             'An explanation for every question and a score report by syllabus category.',
             'Unlimited retakes during your 90-day access.',
         ])),
        ('Who this ITIL 5 simulator is for',
         ul([
             'Service desk, support and operations staff taking their first ITIL certification.',
             'IT managers, analysts and digital product teams moving to ITIL (Version 5).',
             'ITIL 4 holders deciding between the full exam and the Bridge, who want to test the new content.',
             'Candidates who have finished an ITIL course or the official eBook and want to check their readiness before booking.',
         ])),
        ('How the simulator helps you prepare',
         ol([
             '<b>Take section 1 as a baseline</b> in 60 minutes, exactly like the real exam, and read every explanation.',
             '<b>Study your weakest category</b>; the Value System and key terms together make up 70% of the marks.',
             '<b>Take one section a day</b> to build recall of terms and definitions without cramming.',
             '<b>Finish with a full run</b> of all five sections to check your timing and consistency.',
         ])
         + '<p>Treat your first attempt as your honest readiness score: retakes use the same 200 questions. Aim for 75% or more in every section before you book, which gives you a margin above the 65% pass mark.</p>'),
        ('How to get access after purchase', ACCESS_STEPS('ITIL 5 Foundation')),
        ('Official PeopleCert resources and related Team Academy programmes',
         ul([
             f'PeopleCert: {a(PC_FND, "ITIL Foundation (Version 5) exam, prices and booking")}',
             f'PeopleCert: {a(PC_BRIDGE, "ITIL Foundation Bridge (Version 5) for ITIL 4 holders")} · {a(PC_FAQ, "ITIL exam FAQ")}',
             f'Team Academy: {a(f"{STORE}/products/itil-foundation", "ITIL Foundation training in Qatar")} · {a(f"{STORE}/pages/free-demo-class", "request a free demo class")} · {a(f"{STORE}/pages/training-calendar", "course calendar")}',
             f'More simulators: {RELATED[0]} · {RELATED[1]} · {RELATED[2]}',
         ])),
    ],
    notice=(f'{ITIL_TM} All questions in the Team Academy ITIL 5 Foundation Exam Simulator are original practice questions written by Team Academy from the official '
            'ITIL Foundation (Version 5) syllabus; none are taken from a PeopleCert exam. It is an independent practice product, not an official PeopleCert exam.'),
    faqs=[
        ('Is ITIL 5 out, and what is it called?',
         'Yes. PeopleCert launched ITIL Version 5 in February 2026. The entry-level certification is called ITIL Foundation (Version 5), often shortened to ITIL 5 Foundation.'),
        ('What is the difference between ITIL 4 and ITIL 5 Foundation?',
         'ITIL 5 frames the guidance around an eight-activity product and service lifecycle, adds a syllabus category on ITIL and AI, and widens the focus from IT services to digital products and services. Core ideas such as the value system and the four dimensions carry over.'),
        ('How many questions are on the ITIL 5 Foundation exam, and what is the pass mark?',
         'The exam has 40 multiple-choice questions in 60 minutes, closed book. You need 65%, which is 26 correct answers, and there is no negative marking.'),
        ('Is the ITIL 5 Foundation exam hard?',
         'It is an entry-level exam, but questions test exact ITIL terms and often have two options that look close. Key terms and the Value System make up 70% of the marks, so timed practice with explanations helps most.'),
        ('I already have ITIL 4 Foundation. Do I need to take ITIL 5?',
         'You do not have to sit the full exam again. PeopleCert offers the ITIL Foundation Bridge (Version 5) for ITIL 4 holders: 20 questions in 30 minutes, 65% to pass, covering only the changes.'),
        ('Are there prerequisites for ITIL 5 Foundation?',
         'No. Anyone can take the exam, and PeopleCert allows self-study as well as accredited training.'),
        ('Can I take the ITIL 5 Foundation exam in Arabic?',
         'Not at present. PeopleCert offers it in English, Chinese, French, German, Italian, Japanese, Polish, Portuguese (Brazil) and Spanish. Candidates sitting the exam in a non-native language may be given 25% extra time.'),
        ('Are these real ITIL exam questions?',
         'No. All 200 questions are original practice questions written by Team Academy from the official ITIL Foundation (Version 5) syllabus.'),
        ('How many times can I take the ITIL 5 practice exam?',
         'As many times as you like during your 90-day access. Retakes use the same 200 questions, so treat your first attempt as your readiness score.'),
        ('How do I access the simulator after I buy it?',
         'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The ITIL 5 Foundation Exam Simulator appears on your dashboard within a minute.'),
    ],
)

EXAMS = [PMP, CAPM, ACP, ITIL]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    meta = {}
    for e in EXAMS:
        s = page(e)
        open(f'{OUT}/{e["key"]}.html', 'w').write(s)
        meta[e['key']] = {k: e[k] for k in ('handle', 'sku', 'title', 'seo_title', 'seo_desc', 'alt')}
        words = len(strip(s.split('<!--faq-->')[0]).split()) + sum(len(strip(q + ' ' + a_).split()) for q, a_ in e['faqs'])
        print(e['key'], len(s), 'chars;', words, 'words;', 'seo title', len(e['seo_title']), 'desc', len(e['seo_desc']),
              'markers', s.count('<!--description-->'), s.count('<!--course-feature-->'), s.count('<!--faq-->'))
    json.dump(meta, open(f'{OUT}/meta.json', 'w'), indent=1)
