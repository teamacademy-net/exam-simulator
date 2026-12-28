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
    a(f'{STORE}/products/pgmp-exam-simulator', 'PgMP® Exam Simulator'),
    a(f'{STORE}/products/pmi-rmp-exam-simulator', 'PMI-RMP® Exam Simulator'),
    a(f'{STORE}/products/pmi-pba-exam-simulator', 'PMI-PBA® Exam Simulator'),
    a(f'{STORE}/products/cbap-certification-exam-simulator', 'CBAP® Exam Simulator'),
    a(f'{STORE}/products/ecba-exam-simulator', 'ECBA™ Exam Simulator'),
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

TM2 = 'PgMP®, PMI-RMP®, PMP®, CAPM®, PMI-ACP® and PMI® are registered marks of the Project Management Institute, Inc.'
NOTICE2 = (f'{TM2} All questions in Team Academy exam simulators are original practice questions written by Team Academy from the official '
           'exam content outline; none are taken from a PMI exam. Team Academy simulators are independent practice products, not official PMI exams.')
PGMP_PAGE = 'https://www.pmi.org/certifications/program-management-pgmp'
PGMP_ECO = 'https://www.pmi.org/-/media/pmi/documents/public/pdf/certifications/pgmp-exam-content-outline-english.pdf'
PGMP_HB = 'https://www.pmi.org/-/media/pmi/documents/public/pdf/certifications/program-management-professional-handbook.pdf'
PGMP_SQ = 'https://www.pmi.org/-/media/pmi/documents/public/pdf/certifications/program-management-professional-sample-questions.pdf'
RMP_PAGE = 'https://www.pmi.org/certifications/risk-management-rmp'
RMP_ECO = 'https://www.pmi.org/-/media/pmi/documents/public/pdf/certifications/risk-management-exam-outline2.pdf'

PGMP = dict(
    key='pgmp', short='PgMP', handle='pgmp-exam-simulator', sku='PGMP-SIM', title='PgMP Exam Simulator',
    seo_title='PgMP Exam Simulator – 170-Question Mock Exam | Team Academy',
    seo_desc='Practise for the PgMP exam: 170 original program management questions in 240 minutes across all five PMI domains. Explanations, 90-day access.',
    alt='PgMP Exam Simulator by Team Academy: 170 questions, 240 minutes',
    intro=[
        'The <b>PgMP® Exam Simulator</b> by Team Academy is a full-length, timed practice exam for PMI’s <b>Program Management Professional (PgMP)®</b> certification. '
        'You answer <b>170 original questions in 240 minutes</b> in one sitting, exactly like the real exam, spread across PMI’s five PgMP domains: '
        'Strategic Program Alignment, Program Life Cycle Management, Business Alignment, Stakeholder Engagement and Governance.',
        'The questions are program-level scenarios: aligning programs with strategy, managing benefits, governing components and engaging senior stakeholders. '
        'Every question has an explanation, and your score report shows each domain. Access lasts <b>90 days</b> and works in your browser on any device.',
    ],
    glance_title='PgMP® Exam Simulator at a glance: how it compares with the real PgMP exam',
    glance=[
        ['Questions', '170 multiple-choice questions (150 scored, 20 unscored pretest questions)', '170 original multiple-choice questions, all scored'],
        ['Time', '240 minutes in one section', '240 minutes in one section, with a countdown clock'],
        ['Breaks', 'No scheduled break; if you take one, the clock keeps running', 'Same: no scheduled break, so you practise the real pacing'],
        ['Domains', 'Strategic Program Alignment 15% · Program Life Cycle Management 44% · Business Alignment 11% · Stakeholder Engagement 16% · Governance 14%',
         'Same weighting: 25 · 75 · 19 · 27 · 24 questions'],
        ['Where', 'Pearson VUE test centre or online proctored; English and Chinese (Simplified)', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the PgMP® certification',
         '<p>The PgMP is PMI’s certification for experienced program managers who coordinate several related projects to deliver strategic benefits. '
         'PMI describes it as verifying that you can navigate complexity and align programs to strategic objectives.</p>'
         '<p><b>Eligibility and panel review.</b> PMI positions the PgMP for professionals with 4–7 years of experience, combining project and program management experience. '
         'After you apply and pay, a panel of PgMP-certified program managers reviews your experience summaries before you can schedule the exam. '
         f'See the {a(PGMP_PAGE, "official PgMP page")} and the {a(PGMP_HB, "PgMP Handbook (PDF)")} for full requirements.</p>'),
        ('PgMP exam domains covered',
         table(['Domain', 'Weight', 'Questions in the simulator', 'What it covers'], [
             ['Strategic Program Alignment', '15%', '25', 'Business case, program charter, vision and roadmap, readiness and environmental analysis, alignment with strategy and the portfolio'],
             ['Program Life Cycle Management', '44%', '75', 'Program planning and the program WBS, master schedule, resources and finance, component authorization, change control, integration, transition and closure'],
             ['Business Alignment', '11%', '19', 'Identifying benefits, the benefits register and realization plan, benefit measures, emergent benefits and dis-benefits, transition and sustainment'],
             ['Stakeholder Engagement', '16%', '27', 'Stakeholder analysis and mapping, engagement planning, tailored communication, negotiation, culture and managing resistance'],
             ['Governance', '14%', '24', 'Steering committees, phase-gate reviews, decision rights and escalation, the program office, compliance, assurance and knowledge management'],
         ])
         + f'<p>Read the {a(PGMP_ECO, "official PgMP Exam Content Outline (PDF)")} for the tasks in each domain.</p>'),
        ('Question types you will practise',
         ul([
             '<b>Program-level scenarios:</b> what should the program manager do first, next or best when strategy, benefits or stakeholders change?',
             '<b>Concept questions:</b> the purpose of the charter, roadmap, benefits register, governance plan and other program artefacts.',
             '<b>Calculations:</b> program-level earned value, such as CPI and estimate at completion.',
         ])),
        ('Simulator features',
         ul([
             'The real exam format: 170 questions, 240 minutes, one section, no scheduled break.',
             'Flag for review, a review screen with every question number, an on-screen calculator and text-size controls.',
             'Automatic saving: stop at any time and continue later, even on another device.',
             'An explanation for every question and a score report by domain.',
             'Unlimited retakes during your 90-day access.',
         ])),
        ('Who this PgMP simulator is for',
         ul([
             'Program managers and senior project managers applying for the PgMP.',
             'PMP® holders moving into program management roles.',
             'PMO leads and portfolio managers who govern programs.',
             'Candidates who have passed the panel review and want to check their readiness before booking.',
         ])),
        ('How the simulator helps you prepare',
         ol([
             '<b>Take a baseline exam</b> to see your starting point in each of the five domains.',
             '<b>Think at program level:</b> the explanations show why an answer serves benefits, strategy and governance, not just one project.',
             '<b>Focus on Program Life Cycle Management,</b> which carries 44% of the questions.',
             '<b>Rehearse the full four hours without a break</b> to build the stamina the real exam needs (about 85 seconds per question).',
         ])
         + '<p>Treat your first attempt as your honest readiness score: retakes use the same 170 questions. Aim to score above 70% consistently before you book.</p>'),
        ('How to get access after purchase', ACCESS_STEPS('PgMP')),
        ('Official PMI resources and related Team Academy programmes',
         ul([
             f'PMI: {a(PGMP_PAGE, "PgMP certification, eligibility and exam fees")} · {a(PGMP_HB, "PgMP Handbook (PDF)")}',
             f'PMI: {a(PGMP_ECO, "PgMP Exam Content Outline (PDF)")} · {a(PGMP_SQ, "PgMP sample questions (PDF)")}',
             f'Team Academy: {a(f"{STORE}/collections/project-management", "project and program management programmes")} · {a(f"{STORE}/pages/free-demo-class", "request a free demo class")} · {a(f"{STORE}/pages/training-calendar", "course calendar")}',
             f'More simulators: {RELATED[0]} · {RELATED[5]} · {RELATED[2]}',
         ])),
    ],
    notice=NOTICE2,
    faqs=[
        ('How many questions are on the PgMP exam, and how long is it?',
         'The PgMP exam has 170 questions in 240 minutes: 150 scored and 20 unscored pretest questions. The simulator uses the same 170-question, 240-minute format.'),
        ('Is there a break in the PgMP exam?',
         'No scheduled break. You may step away, but the exam clock keeps running. The simulator works the same way, so you practise the real pacing.'),
        ('What are the PgMP exam domains?',
         'Strategic Program Alignment (15%), Program Life Cycle Management (44%), Business Alignment (11%), Stakeholder Engagement (16%) and Governance (14%). The simulator follows the same weighting.'),
        ('What is the PgMP panel review?',
         'After you apply and pay, a panel of volunteer PgMP-certified program managers assesses your experience summaries. You can schedule the exam once you pass the panel review.'),
        ('What is the difference between the PMP and the PgMP?',
         'The PMP covers managing individual projects. The PgMP covers managing several related projects as a program, aligned to strategy and focused on benefits, governance and senior stakeholders.'),
        ('How hard is the PgMP exam?',
         'It is demanding mainly because of its format: long program-level scenarios with several reasonable options, and four hours with no scheduled break. Practice under real timing helps most.'),
        ('How do I keep the PgMP certification?',
         'PgMP holders earn 60 professional development units (PDUs) in each three-year cycle.'),
        ('Are these real PgMP exam questions?',
         'No. All questions are original practice questions written by Team Academy from the official PgMP exam domains.'),
        ('How many times can I take the PgMP practice exam?',
         'As many times as you like during your 90-day access. Retakes use the same questions with the answer options shuffled.'),
        ('How do I access the simulator after I buy it?',
         'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The PgMP Exam Simulator appears on your dashboard within a minute.'),
    ],
)

RMP = dict(
    key='pmi-rmp', short='PMI-RMP', handle='pmi-rmp-exam-simulator', sku='PMI-RMP-SIM', title='PMI-RMP Exam Simulator',
    seo_title='PMI-RMP Exam Simulator – 115-Question Mock Exam | Team Academy',
    seo_desc='Practise for the PMI-RMP exam: 115 original risk questions in 150 minutes, with EMV, PERT and Monte Carlo practice and explanations. 90-day access.',
    alt='PMI-RMP Exam Simulator by Team Academy: 115 questions, 150 minutes',
    intro=[
        'The <b>PMI-RMP® Exam Simulator</b> by Team Academy is a full-length, timed practice exam for the <b>PMI Risk Management Professional (PMI-RMP)®</b> certification, '
        'built on PMI’s <b>PMI-RMP Examination Content Outline</b>. You answer <b>115 original questions in 150 minutes</b>, in two sections with an optional 10-minute break, '
        'across the five domains from risk strategy and planning to monitoring and closing risks.',
        'Questions include workplace scenarios, multiple-response items and the calculations candidates find hardest, such as expected monetary value, PERT estimates, '
        'decision trees and reading Monte Carlo results. Every question has an explanation and your score report shows each domain. Access lasts <b>90 days</b>.',
    ],
    glance_title='PMI-RMP® Exam Simulator at a glance: how it compares with the real PMI-RMP exam',
    glance=[
        ['Questions', '115 questions (100 scored, 15 unscored pretest questions)', '115 original questions, all scored'],
        ['Time and breaks', '150 minutes; one optional 10-minute break after the first section, with no return to that section', 'Same: 150 minutes, optional 10-minute break after question 58 (clock paused); section 1 then locks'],
        ['Domains', 'Risk Strategy and Planning 22% · Risk Identification 23% · Risk Analysis 23% · Risk Response 13% · Monitor and Close Risk 19%',
         'Same weighting: 25 · 27 · 26 · 15 · 22 questions'],
        ['Question formats', 'Multiple choice and multiple-answer select', 'Same: 100 multiple choice and 15 “choose two” questions'],
        ['Where', 'Pearson VUE test centre or online proctored; English, Arabic and Chinese (Simplified)', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the PMI-RMP® certification',
         '<p>The PMI-RMP recognizes specialist skills in identifying, analysing and responding to project risks, both threats and opportunities. '
         'It suits risk managers, project managers and PMO staff who lead risk work on projects and programs.</p>'
         '<p><b>Eligibility (summary).</b> Requirements combine project risk management experience within the past five years (from 12 to 36 months, depending on your education) '
         f'with 30 to 40 hours of project risk management education. See the {a(RMP_PAGE, "official PMI-RMP page")} for full details.</p>'),
        ('PMI-RMP exam domains covered',
         table(['Domain', 'Weight', 'Questions in the simulator', 'What it covers'], [
             ['Risk Strategy and Planning', '22%', '25', 'Document analysis, the project environment, risk appetite and thresholds, the risk management strategy and plan, planning with stakeholders'],
             ['Risk Identification', '23%', '27', 'Identification techniques such as Delphi and prompt lists, assumption and constraint analysis, risk statements, triggers and the risk register'],
             ['Risk Analysis', '23%', '26', 'Qualitative scoring and prioritization, expected monetary value, PERT, decision trees, Monte Carlo simulation and overall project risk'],
             ['Risk Response', '13%', '15', 'Threat and opportunity strategies, escalation, contingency and fallback plans, residual and secondary risks'],
             ['Monitor and Close Risk', '19%', '22', 'Risk reviews and audits, reserve analysis, trend and performance data, updating records and closing risks'],
         ])
         + f'<p>Read the {a(RMP_ECO, "official PMI-RMP Examination Content Outline (PDF)")} for every task in each domain.</p>'),
        ('Question types you will practise',
         ul([
             '<b>Scenario-based multiple choice:</b> what should the risk manager do first, next or best?',
             '<b>Multiple response:</b> “choose two” questions, as in the real exam.',
             '<b>Calculations:</b> expected monetary value, probability and impact scores, PERT estimates, decision trees and contingency from simulation results.',
         ])),
        ('Simulator features',
         ul([
             'The real exam format: 115 questions in 150 minutes, in two sections.',
             'An optional 10-minute break after question 58; the clock pauses and section 1 then locks.',
             'Flag for review, a review screen with every question number, an on-screen calculator and text-size controls.',
             'Automatic saving: stop at any time and continue later, even on another device.',
             'An explanation for every question, worked calculations, and a score report by domain.',
             'Unlimited retakes during your 90-day access.',
         ])),
        ('Who this PMI-RMP simulator is for',
         ul([
             'Risk managers and risk analysts on projects and programs.',
             'Project managers and PMP® holders specializing in risk.',
             'PMO and governance staff who run risk reviews.',
             'Candidates who have completed their risk management education hours and want to check their readiness.',
         ])),
        ('How the simulator helps you prepare',
         ol([
             '<b>Take a baseline exam</b> to see your starting point in each of the five domains.',
             '<b>Master the calculations:</b> the explanations show every step for EMV, PERT and decision trees.',
             '<b>Practise multiple-response questions,</b> where both answers must be right to score.',
             '<b>Rehearse the full 150 minutes</b> with the optional break to check your pacing (about 78 seconds per question).',
         ])
         + '<p>Treat your first attempt as your honest readiness score: retakes use the same 115 questions. Aim to score above 70% consistently before you book.</p>'),
        ('How to get access after purchase', ACCESS_STEPS('PMI-RMP')),
        ('Official PMI resources and related Team Academy programmes',
         ul([
             f'PMI: {a(RMP_PAGE, "PMI-RMP certification, eligibility and exam fees")}',
             f'PMI: {a(RMP_ECO, "PMI-RMP Examination Content Outline (PDF)")}',
             f'Team Academy: {a(f"{STORE}/collections/project-management", "project and risk management programmes")} · {a(f"{STORE}/pages/free-demo-class", "request a free demo class")} · {a(f"{STORE}/pages/training-calendar", "course calendar")}',
             f'More simulators: {RELATED[0]} · {RELATED[4]} · {RELATED[1]}',
         ])),
    ],
    notice=NOTICE2,
    faqs=[
        ('How many questions are on the PMI-RMP exam, and how long is it?',
         'The PMI-RMP exam has 115 questions in 150 minutes: 100 scored and 15 unscored pretest questions. The simulator uses the same 115-question, 150-minute format.'),
        ('Is there a break in the PMI-RMP exam?',
         'Yes. There is one optional 10-minute break after the first section, and you cannot return to that section afterwards. The simulator places it after question 58.'),
        ('What are the PMI-RMP exam domains?',
         'Risk Strategy and Planning (22%), Risk Identification (23%), Risk Analysis (23%), Risk Response (13%) and Monitor and Close Risk (19%). The simulator follows the same weighting.'),
        ('Can I take the PMI-RMP exam in Arabic?',
         'Yes. PMI offers the PMI-RMP exam in English, Arabic and Chinese (Simplified). The simulator itself is in English.'),
        ('Who is eligible for the PMI-RMP?',
         'You need project risk management experience within the past five years (12 to 36 months, depending on your education) and 30 to 40 hours of project risk management education.'),
        ('Do I need to do calculations in the PMI-RMP exam?',
         'Expect some. Candidates should be comfortable with expected monetary value, probability and impact scoring, PERT estimates, decision trees and reading Monte Carlo results. The simulator includes worked examples.'),
        ('What question types are on the PMI-RMP exam?',
         'Multiple choice and multiple-answer select questions. The simulator includes both, with 15 “choose two” questions.'),
        ('Are these real PMI-RMP exam questions?',
         'No. All questions are original practice questions written by Team Academy from the official PMI-RMP content outline.'),
        ('How many times can I take the PMI-RMP practice exam?',
         'As many times as you like during your 90-day access. Retakes use the same questions with the answer options shuffled.'),
        ('How do I access the simulator after I buy it?',
         'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The PMI-RMP Exam Simulator appears on your dashboard within a minute.'),
    ],
)

PBA_PAGE = 'https://www.pmi.org/certifications/business-analysis-pba'
PBA_ECO = 'https://www.pmi.org/-/media/pmi/documents/public/pdf/certifications/professional-business-analysis-exam-content-outline.pdf'
PBA_REF = 'https://www.pmi.org/certifications/business-analysis-pba/pba-reference-list'
PBA_PREP = 'https://www.pmi.org/certifications/business-analysis-pba/exam-prep'
CBAP_PAGE = 'https://www.iiba.org/business-analysis-certifications/cbap/'
CBAP_HB = 'https://www.iiba.org/globalassets/certification/cbap/files/cbap-handbook.pdf'
CBAP_BP = 'https://www.iiba.org/knowledgehub/certification/cbap-certification/about-cbap-certification/roadmap-to-cbap-certification/study-and-prepare/exam-blueprint-and-competencies/'
ECBA_PAGE = 'https://www.iiba.org/business-analysis-certifications/ecba/'
ECBA_HB = 'https://www.iiba.org/globalassets/certification/ecba/files/ecba-handbook.pdf?v2'
ECBA_BP = 'https://www.iiba.org/knowledgehub/certification/ecba-certification/about-ecba-certification/roadmap-to-ecba-certification/study-and-prepare/exam-blueprint-and-reference-map/'
IIBA_TM = 'CBAP®, CCBA®, BABOK® and IIBA® are registered trademarks, and ECBA™ is a trademark, of the International Institute of Business Analysis.'
BA_COLL = f'{STORE}/collections/exam-labs'
NOTICE_IIBA = (f'{IIBA_TM} All questions in Team Academy exam simulators are original practice questions written by Team Academy from the official '
               'exam blueprint; none are taken from an IIBA exam. Team Academy simulators are independent practice products, not official IIBA exams.')

PBA = dict(
    key='pmi-pba', short='PMI-PBA', handle='pmi-pba-exam-simulator', sku='PMI-PBA-SIM', title='PMI-PBA Exam Simulator',
    seo_title='PMI-PBA Exam Simulator – 200-Question Mock Exam | Team Academy',
    seo_desc='Practise for the PMI-PBA exam: 200 original business analysis questions in 240 minutes across all five PMI domains. Explanations, 90-day access.',
    alt='PMI-PBA Exam Simulator by Team Academy: 200 questions, 240 minutes',
    intro=[
        'The <b>PMI-PBA® Exam Simulator</b> by Team Academy is a full-length, timed practice exam for PMI’s <b>Professional in Business Analysis (PMI-PBA)®</b> certification, '
        'built on the <b>PMI-PBA Examination Content Outline</b>. You answer <b>200 original questions in 240 minutes</b> in one section, as in the real exam, '
        'across Needs Assessment, Planning, Analysis, Traceability and Monitoring, and Evaluation.',
        'Questions are practical scenarios on eliciting and analysing requirements, managing change and traceability, and evaluating solutions. '
        'Every question has an explanation and your score report shows each domain. Access lasts <b>90 days</b> and works in your browser on any device.',
    ],
    glance_title='PMI-PBA® Exam Simulator at a glance: how it compares with the real PMI-PBA exam',
    glance=[
        ['Questions', '200 multiple-choice questions (175 scored, 25 unscored pretest)', '200 original multiple-choice questions, all scored'],
        ['Time', '240 minutes in one section', '240 minutes in one section, with a countdown clock'],
        ['Domains', 'Needs Assessment 18% · Planning 22% · Analysis 35% · Traceability and Monitoring 15% · Evaluation 10%', 'Same weighting: 36 · 44 · 70 · 30 · 20 questions'],
        ['Where', 'Pearson VUE test centre or online proctored', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the PMI-PBA® certification',
         '<p>The PMI-PBA recognizes business analysis expertise on projects and programs: working with stakeholders to define requirements, shape project outputs and deliver the intended business outcomes.</p>'
         '<p><b>Eligibility (summary).</b> Business analysis experience earned in the last eight years (60 months with a secondary degree, 36 months with a bachelor’s degree, '
         f'or 24 months with a GAC-accredited degree) and 35 contact hours of business analysis education. See the {a(PBA_PAGE, "official PMI-PBA page")} for full details.</p>'),
        ('PMI-PBA exam domains covered',
         table(['Domain', 'Weight', 'Questions in the simulator', 'What it covers'], [
             ['Needs Assessment', '18%', '36', 'Defining the problem or opportunity, business cases, solution scope, value propositions and stakeholder analysis'],
             ['Planning', '22%', '44', 'The business analysis approach, requirements management planning, traceability, change control, sign-off and communication'],
             ['Analysis', '35%', '70', 'Elicitation techniques, process, data and decision models, requirement types and quality, acceptance criteria, prioritization and options analysis'],
             ['Traceability and Monitoring', '15%', '30', 'The traceability matrix, requirement status, impact analysis, change control and preventing scope creep'],
             ['Evaluation', '10%', '20', 'Validating test results, analysing solution gaps, go/no-go decisions and measuring delivered value'],
         ])
         + f'<p>Read the {a(PBA_ECO, "official PMI-PBA Examination Content Outline (PDF)")} for the tasks in each domain.</p>'),
        ('Question types you will practise',
         ul([
             '<b>Scenario-based multiple choice:</b> what should the business analyst do first, next or best?',
             '<b>Technique questions:</b> choosing between interviews, observation, prototyping, decision tables, state diagrams and other techniques.',
             '<b>Requirements quality:</b> spotting ambiguous, inconsistent or untestable requirements and improving them.',
         ])),
        ('Simulator features',
         ul([
             'The real exam format: 200 questions, 240 minutes, one section.',
             'Flag for review, a review screen with every question number, an on-screen calculator and text-size controls.',
             'Automatic saving: stop at any time and continue later, even on another device.',
             'An explanation for every question and a score report by domain.',
             'Unlimited retakes during your 90-day access.',
         ])),
        ('Who this PMI-PBA simulator is for',
         ul([
             'Business analysts, product owners and requirements engineers working on projects.',
             'Project managers and PMP® holders who lead requirements work.',
             'Systems and process analysts moving into formal business analysis roles.',
             'Candidates who have completed their 35 contact hours and want to check their readiness.',
         ])),
        ('How the simulator helps you prepare',
         ol([
             '<b>Take a baseline exam</b> to see your starting point in each of the five domains.',
             '<b>Focus on Analysis,</b> which carries 35% of the questions.',
             '<b>Learn from the explanations,</b> which show why one technique or action fits the situation better than the others.',
             '<b>Rehearse the full four hours</b> to check your pacing (about 70 seconds per question).',
         ])
         + '<p>Treat your first attempt as your honest readiness score: retakes use the same 200 questions. Aim to score above 70% consistently before you book.</p>'),
        ('How to get access after purchase', ACCESS_STEPS('PMI-PBA')),
        ('Official PMI resources and related Team Academy programmes',
         ul([
             f'PMI: {a(PBA_PAGE, "PMI-PBA certification, eligibility and exam fees")} · {a(PBA_PREP, "PMI-PBA exam prep")}',
             f'PMI: {a(PBA_ECO, "PMI-PBA Examination Content Outline (PDF)")} · {a(PBA_REF, "PMI-PBA reference list")}',
             f'Team Academy: {a(BA_COLL, "all Team Academy exam simulators")} · {a(f"{STORE}/pages/free-demo-class", "request a free demo class")} · {a(f"{STORE}/pages/training-calendar", "course calendar")}',
             f'More simulators: {RELATED[7]} · {RELATED[8]} · {RELATED[0]}',
         ])),
    ],
    notice=(f'PMI-PBA®, PMP® and PMI® are registered marks of the Project Management Institute, Inc. {IIBA_TM} All questions in Team Academy exam simulators are original practice questions '
            'written by Team Academy from the official exam content outline; none are taken from a PMI exam. Team Academy simulators are independent practice products, not official PMI exams.'),
    faqs=[
        ('How many questions are on the PMI-PBA exam, and how long is it?',
         'The PMI-PBA exam has 200 questions in 240 minutes: 175 scored and 25 unscored pretest questions. The simulator uses the same 200-question, 240-minute format.'),
        ('What are the PMI-PBA exam domains?',
         'Needs Assessment (18%), Planning (22%), Analysis (35%), Traceability and Monitoring (15%) and Evaluation (10%). The simulator follows the same weighting.'),
        ('Who is eligible for the PMI-PBA?',
         'You need business analysis experience in the last eight years (60 months with a secondary degree, 36 months with a bachelor’s degree, or 24 months with a GAC-accredited degree) and 35 contact hours of business analysis education.'),
        ('What is the difference between the PMI-PBA and the CBAP?',
         'Both are senior business analysis certifications. The PMI-PBA, from PMI, focuses on business analysis within projects and programs. The CBAP, from IIBA, is based on the BABOK® Guide and covers business analysis across the enterprise.'),
        ('How many times can I take the PMI-PBA exam?',
         'PMI allows up to three attempts within your one-year eligibility period.'),
        ('Are these real PMI-PBA exam questions?',
         'No. All questions are original practice questions written by Team Academy from the official PMI-PBA content outline.'),
        ('How many times can I take the PMI-PBA practice exam?',
         'As many times as you like during your 90-day access. Retakes use the same questions with the answer options shuffled.'),
        ('How do I access the simulator after I buy it?',
         'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The PMI-PBA Exam Simulator appears on your dashboard within a minute.'),
    ],
)

CBAP = dict(
    key='cbap', short='CBAP', handle='cbap-certification-exam-simulator', sku='CBAP-SIM', title='CBAP Exam Simulator',
    seo_title='CBAP Exam Simulator – 120-Question Mock Exam | Team Academy',
    seo_desc='Practise for the CBAP exam: 120 original BABOK® Guide questions in 3.5 hours, with case studies and explanations. 90-day online access.',
    alt='CBAP Exam Simulator by Team Academy: 120 questions, 3.5 hours',
    intro=[
        'The <b>CBAP® Exam Simulator</b> by Team Academy is a full-length, timed practice exam for IIBA’s <b>Certified Business Analysis Professional (CBAP)®</b> certification. '
        'You answer <b>120 original questions in 210 minutes</b>, as in the real exam, across the six knowledge areas of the <b>BABOK® Guide</b>.',
        'The questions are scenarios and three case studies, testing how you apply BABOK® tasks and techniques at a senior level. '
        'Every question has an explanation and your score report shows each knowledge area. Access lasts <b>90 days</b> and works in your browser on any device.',
    ],
    glance_title='CBAP® Exam Simulator at a glance: how it compares with the real CBAP exam',
    glance=[
        ['Questions', '120 multiple-choice questions, including scenario and case-study questions', '120 original questions, including 15 case-study questions on three case studies'],
        ['Time', '210 minutes (3.5 hours)', '210 minutes, with a countdown clock'],
        ['Knowledge areas', 'Planning and Monitoring 14% · Elicitation and Collaboration 12% · Requirements Life Cycle Management 15% · Strategy Analysis 15% · Requirements Analysis and Design Definition 30% · Solution Evaluation 14%',
         'Same weighting: 17 · 14 · 18 · 18 · 36 · 17 questions'],
        ['Where', 'Online remote proctored or at a PSI test centre', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the CBAP® certification',
         '<p>The CBAP is IIBA’s certification for senior business analysts. It recognizes the ability to lead and perform complex business analysis across the enterprise, based on the BABOK® Guide.</p>'
         '<p><b>Eligibility (summary).</b> At least 7,500 hours of business analysis work experience in the last 10 years, including 900 hours in each of four of the six BABOK® knowledge areas, '
         f'plus 35 hours of professional development in the last four years and two references. See the {a(CBAP_PAGE, "official CBAP page")} and the {a(CBAP_HB, "CBAP Handbook (PDF)")}.</p>'),
        ('CBAP knowledge areas covered',
         table(['Knowledge area', 'Weight', 'Questions in the simulator', 'What it covers'], [
             ['Business Analysis Planning and Monitoring', '14%', '17', 'The business analysis approach, stakeholder engagement, governance, information management and performance improvements'],
             ['Elicitation and Collaboration', '12%', '14', 'Preparing for and conducting elicitation, confirming results, communicating information and managing collaboration'],
             ['Requirements Life Cycle Management', '15%', '18', 'Tracing, maintaining and prioritizing requirements, assessing changes and approving requirements'],
             ['Strategy Analysis', '15%', '18', 'Current and future state analysis, risk assessment and the change strategy, including transition states'],
             ['Requirements Analysis and Design Definition', '30%', '36', 'Specifying and modelling, verifying and validating requirements, requirements architecture, design options and recommending a solution'],
             ['Solution Evaluation', '14%', '17', 'Measuring and analysing solution performance, solution and enterprise limitations, and recommending actions to increase value'],
         ])
         + f'<p>See the {a(CBAP_BP, "official CBAP exam blueprint and competencies")} for full details.</p>'),
        ('Question types you will practise',
         ul([
             '<b>Scenario questions:</b> which BABOK® task, technique or action fits the situation best?',
             '<b>Case studies:</b> three business cases, each with five questions, shown beside the case as in the real exam.',
             '<b>Technique and model questions:</b> traceability relationships, requirement quality, state, decision and data models.',
         ])),
        ('Simulator features',
         ul([
             'The real exam format: 120 questions in 210 minutes.',
             'Case studies displayed beside their questions.',
             'Flag for review, a review screen with every question number, an on-screen calculator and text-size controls.',
             'Automatic saving: stop at any time and continue later, even on another device.',
             'An explanation for every question, a score report by knowledge area and unlimited retakes during your 90-day access.',
         ])),
        ('Who this CBAP simulator is for',
         ul([
             'Senior business analysts with five or more years of experience preparing for the CBAP.',
             'CCBA® holders moving up to the CBAP.',
             'Product managers, consultants and business architects who use the BABOK® Guide.',
             'Candidates who have completed their 35 professional development hours and want to check their readiness.',
         ])),
        ('How the simulator helps you prepare',
         ol([
             '<b>Take a baseline exam</b> to see your starting point in each knowledge area.',
             '<b>Focus on Requirements Analysis and Design Definition,</b> which carries 30% of the questions.',
             '<b>Practise the case studies</b> to get used to reading a business case and answering several questions on it.',
             '<b>Rehearse the full 3.5 hours</b> to check your pacing (about 105 seconds per question).',
         ])
         + '<p>Treat your first attempt as your honest readiness score: retakes use the same 120 questions. Aim to score above 70% consistently before you book.</p>'),
        ('How to get access after purchase', ACCESS_STEPS('CBAP')),
        ('Official IIBA resources and related Team Academy programmes',
         ul([
             f'IIBA: {a(CBAP_PAGE, "CBAP certification, eligibility and fees")} · {a(CBAP_HB, "CBAP Handbook (PDF)")}',
             f'IIBA: {a(CBAP_BP, "CBAP exam blueprint and competencies")}',
             f'Team Academy: {a(BA_COLL, "all Team Academy exam simulators")} · {a(f"{STORE}/pages/free-demo-class", "request a free demo class")} · {a(f"{STORE}/pages/training-calendar", "course calendar")}',
             f'More simulators: {RELATED[6]} · {RELATED[8]} · {RELATED[0]}',
         ])),
    ],
    notice=NOTICE_IIBA,
    faqs=[
        ('How many questions are on the CBAP exam, and how long is it?',
         'The CBAP exam has 120 multiple-choice questions, including scenario and case-study questions, in 3.5 hours (210 minutes). The simulator uses the same format.'),
        ('What does the CBAP exam cover?',
         'The six BABOK® Guide knowledge areas: Planning and Monitoring (14%), Elicitation and Collaboration (12%), Requirements Life Cycle Management (15%), Strategy Analysis (15%), Requirements Analysis and Design Definition (30%) and Solution Evaluation (14%).'),
        ('Who is eligible for the CBAP?',
         'You need 7,500 hours of business analysis work experience in the last 10 years, including 900 hours in each of four BABOK® knowledge areas, 35 professional development hours in the last four years and two references.'),
        ('Does the CBAP exam have case studies?',
         'Yes. The exam includes case-study questions. The simulator has three case studies with five questions each, shown beside the case.'),
        ('How is the CBAP exam scored?',
         'IIBA reports a pass or fail result with performance indicators for each knowledge area rather than a percentage score. The simulator shows your score for each knowledge area.'),
        ('What is the difference between the CBAP and the PMI-PBA?',
         'The CBAP, from IIBA, is based on the BABOK® Guide and covers business analysis across the enterprise. The PMI-PBA, from PMI, focuses on business analysis within projects and programs.'),
        ('Are these real CBAP exam questions?',
         'No. All questions are original practice questions written by Team Academy from the BABOK® Guide knowledge areas.'),
        ('How do I access the simulator after I buy it?',
         'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The CBAP Exam Simulator appears on your dashboard within a minute.'),
    ],
)

ECBA = dict(
    key='ecba', short='ECBA', handle='ecba-exam-simulator', sku='ECBA-SIM', title='ECBA Exam Simulator',
    seo_title='ECBA Exam Simulator – 50-Question Mock Exam | Team Academy',
    seo_desc='Practise for the new ECBA exam: 50 original questions in 75 minutes across all nine IIBA domains, with explanations. 90-day online access.',
    alt='ECBA Exam Simulator by Team Academy: 50 questions, 75 minutes',
    intro=[
        'The <b>ECBA™ Exam Simulator</b> by Team Academy is a timed practice exam for IIBA’s <b>Entry Certificate in Business Analysis (ECBA)™</b>, built on the current '
        '<b>nine-domain ECBA blueprint</b>. You answer <b>50 original questions in 75 minutes</b>, as in the real exam.',
        'The questions mix situation-based and standard multiple choice, covering business analysis foundations, the business analysis mindset and the six core concepts: '
        'change, need, solution, stakeholder, value and context. Every question has an explanation and your score report shows each domain. Access lasts <b>90 days</b>.',
    ],
    glance_title='ECBA™ Exam Simulator at a glance: how it compares with the real ECBA exam',
    glance=[
        ['Questions', '50 situation-based and standard multiple-choice questions', '50 original questions of both kinds'],
        ['Time', '75 minutes', '75 minutes, with a countdown clock'],
        ['Domains', 'Understanding Business Analysis 20% · Mindset for Effective Business Analysis 14% · Implementing Business Analysis 6% · Change, Need, Solution, Stakeholder, Value and Context 10% each',
         'Same weighting: 10 · 7 · 3 · 5 questions for each core concept'],
        ['Where', 'Online remote proctored (PSI), launched from the IIBA portal', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the ECBA™',
         '<p>The ECBA is IIBA’s entry-level business analysis certificate for students, career changers and professionals new to business analysis. '
         'It draws on The Business Analysis Standard and the BABOK® Guide.</p>'
         f'<p><b>Eligibility.</b> There is no work experience or professional development requirement; candidates agree to IIBA’s code of conduct and terms. See the {a(ECBA_PAGE, "official ECBA page")}.</p>'),
        ('ECBA exam domains covered',
         table(['Domain', 'Weight', 'Questions in the simulator', 'What it covers'], [
             ['Understanding Business Analysis', '20%', '10', 'What business analysis is, who performs it, requirements and designs, and the value it brings'],
             ['Mindset for Effective Business Analysis', '14%', '7', 'Curiosity, systems thinking, adaptability, critical thinking, collaboration and ethics'],
             ['Implementing Business Analysis', '6%', '3', 'Tailoring business analysis to the context, predictive and adaptive approaches, and planning engagement'],
             ['Change, Need and Solution', '10% each', '5 each', 'Applying the core concepts: transformation, problems and opportunities, and ways of meeting needs'],
             ['Stakeholder, Value and Context', '10% each', '5 each', 'Who is affected, what is worth delivering, and the circumstances that shape the change'],
         ])
         + f'<p>See the {a(ECBA_BP, "official ECBA exam blueprint and reference map")} for the activity statements in each domain.</p>'),
        ('Question types you will practise',
         ul([
             '<b>Situation-based questions:</b> what should the business analyst do in a short workplace scenario?',
             '<b>Standard multiple choice:</b> definitions and core concepts from The Business Analysis Standard and the BABOK® Guide.',
         ])),
        ('Simulator features',
         ul([
             'The real exam format: 50 questions in 75 minutes.',
             'Flag for review, a review screen with every question number and text-size controls.',
             'Automatic saving: stop at any time and continue later, even on another device.',
             'An explanation for every question, a score report by domain and unlimited retakes during your 90-day access.',
         ])),
        ('Who this ECBA simulator is for',
         ul([
             'Students and graduates starting a business analysis career.',
             'Career changers from IT, operations, finance or customer service.',
             'Team members who work with business analysts and want a recognized foundation.',
         ])),
        ('How the simulator helps you prepare',
         ol([
             '<b>Take a baseline exam</b> to see your starting point across the nine domains.',
             '<b>Master the six core concepts:</b> together they make up 60% of the questions.',
             '<b>Practise situation questions,</b> which ask what you should do, not only what a term means.',
             '<b>Rehearse the full 75 minutes</b> to check your pacing (90 seconds per question).',
         ])
         + '<p>Treat your first attempt as your honest readiness score: retakes use the same 50 questions. Aim to score above 70% consistently before you book.</p>'),
        ('How to get access after purchase', ACCESS_STEPS('ECBA')),
        ('Official IIBA resources and related Team Academy programmes',
         ul([
             f'IIBA: {a(ECBA_PAGE, "ECBA certification and fees")} · {a(ECBA_HB, "ECBA Handbook (PDF)")}',
             f'IIBA: {a(ECBA_BP, "ECBA exam blueprint and reference map")}',
             f'Team Academy: {a(BA_COLL, "all Team Academy exam simulators")} · {a(f"{STORE}/pages/free-demo-class", "request a free demo class")} · {a(f"{STORE}/pages/training-calendar", "course calendar")}',
             f'More simulators: {RELATED[7]} · {RELATED[6]} · {RELATED[1]}',
         ])),
    ],
    notice=NOTICE_IIBA,
    faqs=[
        ('How many questions are on the ECBA exam, and how long is it?',
         'The ECBA exam has 50 situation-based and standard multiple-choice questions in 75 minutes. The simulator uses the same format.'),
        ('What does the new ECBA exam cover?',
         'Nine domains: Understanding Business Analysis (20%), Mindset for Effective Business Analysis (14%), Implementing Business Analysis (6%), and Change, Need, Solution, Stakeholder, Value and Context (10% each).'),
        ('Do I need work experience for the ECBA?',
         'No. The ECBA has no work experience or professional development requirement.'),
        ('What should I study for the ECBA?',
         'The Business Analysis Standard and the BABOK® Guide, with special attention to the six core concepts: change, need, solution, stakeholder, value and context.'),
        ('How is the ECBA exam scored?',
         'IIBA reports a result with performance indicators rather than a percentage score. The simulator shows your score for each domain.'),
        ('Are these real ECBA exam questions?',
         'No. All questions are original practice questions written by Team Academy from the official ECBA blueprint.'),
        ('How many times can I take the ECBA practice exam?',
         'As many times as you like during your 90-day access. Retakes use the same questions with the answer options shuffled.'),
        ('How do I access the simulator after I buy it?',
         'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The ECBA Exam Simulator appears on your dashboard within a minute.'),
    ],
)

# ---------------- Microsoft: Data Analytics & BI (PL-300, DP-600, DP-700, DP-900, PL-900, MO-210)
MS_TM = ('Microsoft, Power BI, Microsoft Fabric, Azure, Power Platform, Power Apps, Power Automate, Microsoft Dataverse, Copilot and Excel '
         'are trademarks of the Microsoft group of companies.')
NOTICE_MS = (f'{MS_TM} All questions in Team Academy exam simulators are original practice questions written by Team Academy from the official '
             'skills measured; none are taken from a Microsoft exam. Team Academy simulators are independent practice products, not official Microsoft exams or practice tests.')
ML = 'https://learn.microsoft.com/en-us/credentials'
MS_SANDBOX = 'https://aka.ms/examdemo'
MS_RETAKE = f'{ML}/support/retake-policy'
MS_DURATION = f'{ML}/support/exam-duration-exam-experience'
MS_RENEW = f'{ML}/certifications/renew-your-microsoft-certification'
ALL_SIMS = f'{STORE}/collections/exam-labs'
RELATED += [
    a(f'{STORE}/products/pl-300-exam-simulator', 'PL-300 Exam Simulator'),
    a(f'{STORE}/products/dp-600-exam-simulator', 'DP-600 Exam Simulator'),
    a(f'{STORE}/products/dp-700-exam-simulator', 'DP-700 Exam Simulator'),
    a(f'{STORE}/products/dp-900-exam-simulator', 'DP-900 Exam Simulator'),
    a(f'{STORE}/products/pl-900-exam-simulator', 'PL-900 Exam Simulator'),
    a(f'{STORE}/products/mo-210-exam-simulator', 'MO-210 Exam Simulator'),
]
R_PL300, R_DP600, R_DP700, R_DP900, R_PL900, R_MO210 = RELATED[9:15]

MS_FORMATS_REAL = 'Microsoft does not announce formats in advance. Its exam sandbox shows multiple choice, drag and drop, hot area, build list, case studies and labs (some role-based exams).'
MS_RETAKE_TXT = 'If you fail, you can retake after 24 hours; after that, 14 days between attempts, with up to five attempts in 12 months. Each retake is paid.'


def ms_features(n_q, mins, types, case=True):
    return ul([
        f'{n_q} questions in {mins} minutes, with a countdown clock.',
        f'Microsoft-style question types: {types}'
        + (', plus a five-question case study shown beside its questions.' if case else '.'),
        'Flag for review, a review screen with every question number, an on-screen calculator and text-size controls.',
        'Automatic saving: stop at any time and continue later, even on another device.',
        'An explanation for every question, a score report by skill area and unlimited retakes during your 90-day access.',
    ])


def ms_prepare(n, q, mins, focus):
    return ol([
        '<b>Take a baseline exam</b> to see your starting point in each skill area.',
        f'<b>Focus on {focus}</b>, then revisit the explanations for every question you missed.',
        '<b>Practise each feature hands-on</b>: Microsoft questions describe real tasks, so knowing where a setting lives matters.',
        f'<b>Rehearse the full {mins} minutes</b> to check your pacing (about {round(mins * 60 / q)} seconds per question).',
    ]) + f'<p>Treat your first attempt as your honest readiness score: retakes use the same {q} questions. Aim to score above 70% consistently before you book.</p>'


PL300 = dict(
    key='pl-300', short='PL-300', handle='pl-300-exam-simulator', sku='PL-300-SIM', title='PL-300 Exam Simulator',
    seo_title='PL-300 Exam Simulator – 50-Question Mock Exam | Team Academy',
    seo_desc='Practise for the PL-300 Power BI Data Analyst exam: 50 original questions in 100 minutes, with a case study and explanations. 90-day online access.',
    alt='PL-300 Exam Simulator by Team Academy: 50 questions, 100 minutes',
    intro=[
        'The <b>PL-300 Exam Simulator</b> by Team Academy is a timed practice exam for <b>Exam PL-300: Microsoft Power BI Data Analyst</b>, '
        'which leads to the <b>Microsoft Certified: Power BI Data Analyst Associate</b> certification. It follows the skills measured as of 20 April 2026, '
        'including Direct Lake, visual calculations, calculation groups and Copilot in Power BI.',
        'You answer <b>50 original questions in 100 minutes</b>, with drag-and-drop, drop-down, ordering, yes/no and case-study questions like the real exam. '
        'Every question has an explanation and your score report shows each skill area. Access lasts <b>90 days</b>.',
    ],
    glance_title='PL-300 Exam Simulator at a glance: how it compares with the real PL-300 exam',
    glance=[
        ['Questions', 'Not published for each exam; Microsoft says most exams have 40–60 questions', '50 original questions, including a five-question case study'],
        ['Time', '100 minutes (120 minutes if the exam includes labs)', '100 minutes, with a countdown clock'],
        ['Skill areas', 'Prepare the data 25–30% · Model the data 25–30% · Visualize and analyze the data 25–30% · Manage and secure Power BI 15–20%', '14 · 14 · 14 · 8 questions'],
        ['Question types', MS_FORMATS_REAL, 'Multiple choice, multiple response, drag and drop, drop-down, ordering, yes/no and a case study (no labs)'],
        ['Where', 'Pearson VUE test centre or online proctored (OnVUE)', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the PL-300 exam and certification',
         '<p>PL-300 is the exam for the <b>Microsoft Certified: Power BI Data Analyst Associate</b> certification. It tests how you prepare data, build semantic models, '
         'create reports and manage Power BI content securely. There are no prerequisites.</p>'
         f'<p>Microsoft reports a scaled score, and 700 or more passes. The certification is renewed every year with a free online assessment. {MS_RETAKE_TXT}</p>'),
        ('PL-300 skills measured',
         table(['Skill area', 'Weight', 'Questions in the simulator', 'What it covers'], [
             ['Prepare the data', '25–30%', '14', 'Connecting to sources and shared semantic models, privacy levels, Direct Lake vs DirectQuery vs Import, parameters, profiling, cleaning and Power Query transformations'],
             ['Model the data', '25–30%', '14', 'Relationships, role-playing dimensions, date tables, DAX with CALCULATE, time intelligence, semi-additive measures, calculation groups and performance'],
             ['Visualize and analyze the data', '25–30%', '14', 'Visuals, themes, conditional formatting, Copilot, visual calculations, bookmarks, drillthrough, accessibility, AI visuals and forecasting'],
             ['Manage and secure Power BI', '15–20%', '8', 'Workspaces, apps, gateways, refresh, subscriptions and alerts, endorsement, workspace roles, row-level security and sensitivity labels'],
         ])
         + f'<p>See the {a("https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/pl-300", "official PL-300 study guide")} for every task.</p>'),
        ('Simulator features', ms_features(50, 100, 'multiple choice, multiple response, drag and drop, drop-down (hot area), ordering (build list), matching and yes/no statements')),
        ('Who this PL-300 simulator is for',
         ul(['Data analysts and report developers who build Power BI solutions.',
             'Excel users moving to Power BI who want to confirm their skills.',
             'Finance, sales and operations professionals preparing for the certification.',
             'Team Academy Power BI course participants checking their readiness.'])),
        ('How the simulator helps you prepare', ms_prepare('PL-300', 50, 100, 'modelling and DAX, where many candidates lose marks')),
        ('How to get access after purchase', ACCESS_STEPS('PL-300')),
        ('Official Microsoft resources and related Team Academy programmes',
         ul([
             f'Microsoft: {a("https://learn.microsoft.com/en-us/credentials/certifications/exams/pl-300/", "PL-300 exam page")} · {a("https://learn.microsoft.com/en-us/credentials/certifications/power-bi-data-analyst-associate/", "certification page")} · {a("https://aka.ms/PL300-PA", "free Microsoft practice assessment")}',
             f'Microsoft: {a(MS_SANDBOX, "exam sandbox (see the question types)")} · {a(MS_RETAKE, "retake policy")}',
             f'Team Academy: {a(f"{STORE}/products/power-bi-training-course", "Power BI Data & Business Analytics course")} · {a(ALL_SIMS, "all exam simulators")} · {a(f"{STORE}/pages/free-demo-class", "free demo class")}',
             f'More simulators: {R_DP600} · {R_DP900} · {R_MO210}',
         ])),
    ],
    notice=NOTICE_MS,
    faqs=[
        ('How many questions are on the PL-300 exam, and how long is it?',
         'Microsoft does not publish the exact number; it says most exams have 40–60 questions. PL-300 lasts 100 minutes, or 120 minutes if it includes labs. The simulator has 50 questions in 100 minutes.'),
        ('What is the passing score for PL-300?',
         'Microsoft uses a scaled score, and 700 or more passes.'),
        ('What does the PL-300 exam cover?',
         'Prepare the data (25–30%), model the data (25–30%), visualize and analyze the data (25–30%) and manage and secure Power BI (15–20%), based on the skills measured as of 20 April 2026.'),
        ('Does the PL-300 exam include Direct Lake and Copilot?',
         'Yes. The current skills include choosing between Direct Lake, DirectQuery and Import, visual calculations, and using Copilot to create report pages and narratives. The simulator covers them.'),
        ('How often must I renew the Power BI Data Analyst certification?',
         'Every year, by passing a free online renewal assessment on Microsoft Learn.'),
        ('Are these real PL-300 exam questions?',
         'No. All questions are original practice questions written by Team Academy from the official skills measured.'),
        ('How do I access the simulator after I buy it?',
         'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The PL-300 Exam Simulator appears on your dashboard within a minute.'),
    ],
)

DP600 = dict(
    key='dp-600', short='DP-600', handle='dp-600-exam-simulator', sku='DP-600-SIM', title='DP-600 Exam Simulator',
    seo_title='DP-600 Exam Simulator – 50-Question Mock Exam | Team Academy',
    seo_desc='Practise for the DP-600 Fabric Analytics Engineer exam: 50 original questions on Fabric, SQL, KQL and DAX, with a case study. 90-day online access.',
    alt='DP-600 Exam Simulator by Team Academy: 50 questions, 100 minutes',
    intro=[
        'The <b>DP-600 Exam Simulator</b> by Team Academy is a timed practice exam for <b>Exam DP-600: Implementing Analytics Solutions Using Microsoft Fabric</b>, '
        'which leads to the <b>Microsoft Certified: Fabric Analytics Engineer Associate</b> certification. It follows the skills measured as of 19 October 2026.',
        'You answer <b>50 original questions in 100 minutes</b> on lakehouses, warehouses, Eventhouses and semantic models, with SQL, KQL and DAX, '
        'drag-and-drop, drop-down and case-study questions. Every question has an explanation. Access lasts <b>90 days</b>.',
    ],
    glance_title='DP-600 Exam Simulator at a glance: how it compares with the real DP-600 exam',
    glance=[
        ['Questions', 'Not published for each exam; Microsoft says most exams have 40–60 questions', '50 original questions, including a five-question case study'],
        ['Time', '100 minutes (120 minutes if the exam includes labs)', '100 minutes, with a countdown clock'],
        ['Skill areas', 'Maintain a data analytics solution 25–30% · Prepare data 45–50% · Implement and manage semantic models 25–30%', '13 · 24 · 13 questions'],
        ['Question types', MS_FORMATS_REAL, 'Multiple choice, multiple response, drag and drop, drop-down, ordering, yes/no and a case study (no labs)'],
        ['Where', 'Pearson VUE test centre or online proctored (OnVUE)', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the DP-600 exam and certification',
         '<p>DP-600 is the exam for the <b>Microsoft Certified: Fabric Analytics Engineer Associate</b> certification. It tests how you design, build and manage analytics solutions in Microsoft Fabric, '
         'from getting and transforming data to enterprise-scale semantic models.</p>'
         f'<p>Microsoft reports a scaled score, and 700 or more passes. The certification is renewed every year with a free online assessment. {MS_RETAKE_TXT}</p>'),
        ('DP-600 skills measured',
         table(['Skill area', 'Weight', 'Questions in the simulator', 'What it covers'], [
             ['Maintain a data analytics solution', '25–30%', '13', 'Workspace and item access, row-, column- and object-level security, sensitivity labels, endorsement, Git, .pbip, deployment pipelines, impact analysis and the XMLA endpoint'],
             ['Prepare data', '45–50%', '24', 'Connections, OneLake catalog, Real-Time hub, choosing data stores, shortcuts and mirroring, star schemas, views and procedures, and querying with SQL, KQL, DAX and the visual query editor'],
             ['Implement and manage semantic models', '25–30%', '13', 'Storage modes, bridge tables, DAX iterators and window functions, calculation groups, field parameters, composite models, Direct Lake and incremental refresh'],
         ])
         + f'<p>See the {a("https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/dp-600", "official DP-600 study guide")} for every task.</p>'),
        ('Simulator features', ms_features(50, 100, 'multiple choice, multiple response, drag and drop, drop-down (hot area), ordering (build list), matching and yes/no statements')),
        ('Who this DP-600 simulator is for',
         ul(['Power BI developers moving to Microsoft Fabric.',
             'Analytics engineers and BI developers who build lakehouses, warehouses and semantic models.',
             'PL-300 holders who want the next Microsoft data certification.',
             'Team Academy Microsoft Fabric course participants checking their readiness.'])),
        ('How the simulator helps you prepare', ms_prepare('DP-600', 50, 100, 'Prepare data, which carries almost half of the exam')),
        ('How to get access after purchase', ACCESS_STEPS('DP-600')),
        ('Official Microsoft resources and related Team Academy programmes',
         ul([
             f'Microsoft: {a("https://learn.microsoft.com/en-us/credentials/certifications/exams/dp-600/", "DP-600 exam page")} · {a("https://learn.microsoft.com/en-us/credentials/certifications/fabric-analytics-engineer-associate/", "certification page")} · {a("https://aka.ms/DP600-PA", "free Microsoft practice assessment")}',
             f'Microsoft: {a("https://learn.microsoft.com/training/courses/dp-600t00", "course DP-600T00")} · {a(MS_SANDBOX, "exam sandbox")} · {a(MS_RETAKE, "retake policy")}',
             f'Team Academy: {a(f"{STORE}/products/microsoft-fabric", "Microsoft Fabric for data engineering and analytics")} · {a(ALL_SIMS, "all exam simulators")} · {a(f"{STORE}/pages/free-demo-class", "free demo class")}',
             f'More simulators: {R_DP700} · {R_PL300} · {R_DP900}',
         ])),
    ],
    notice=NOTICE_MS,
    faqs=[
        ('How many questions are on the DP-600 exam, and how long is it?',
         'Microsoft does not publish the exact number; it says most exams have 40–60 questions. DP-600 lasts 100 minutes, or 120 minutes if it includes labs. The simulator has 50 questions in 100 minutes.'),
        ('What is the passing score for DP-600?',
         'Microsoft uses a scaled score, and 700 or more passes.'),
        ('What does the DP-600 exam cover?',
         'Maintain a data analytics solution (25–30%), prepare data (45–50%) and implement and manage semantic models (25–30%), with SQL, KQL and DAX.'),
        ('What is the difference between DP-600 and DP-700?',
         'DP-600 (Fabric Analytics Engineer) focuses on preparing data and building semantic models for analytics. DP-700 (Fabric Data Engineer) focuses on ingestion, transformation, orchestration and monitoring of data engineering solutions.'),
        ('Should I take PL-300 before DP-600?',
         'It is not required, but strong Power BI modelling and DAX skills help, because a quarter of DP-600 covers semantic models.'),
        ('Are these real DP-600 exam questions?',
         'No. All questions are original practice questions written by Team Academy from the official skills measured.'),
        ('How do I access the simulator after I buy it?',
         'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The DP-600 Exam Simulator appears on your dashboard within a minute.'),
    ],
)

DP700 = dict(
    key='dp-700', short='DP-700', handle='dp-700-exam-simulator', sku='DP-700-SIM', title='DP-700 Exam Simulator',
    seo_title='DP-700 Exam Simulator – 50-Question Mock Exam | Team Academy',
    seo_desc='Practise for the DP-700 Fabric Data Engineer exam: 50 original questions on Fabric, PySpark, SQL and KQL, with a case study. 90-day online access.',
    alt='DP-700 Exam Simulator by Team Academy: 50 questions, 100 minutes',
    intro=[
        'The <b>DP-700 Exam Simulator</b> by Team Academy is a timed practice exam for <b>Exam DP-700: Implementing Data Engineering Solutions Using Microsoft Fabric</b>, '
        'which leads to the <b>Microsoft Certified: Fabric Data Engineer Associate</b> certification. It follows the skills measured as of 19 October 2026.',
        'You answer <b>50 original questions in 100 minutes</b> on workspace settings, security, pipelines, notebooks, streaming and optimization, with PySpark, SQL and KQL, '
        'drag-and-drop, drop-down and case-study questions. Every question has an explanation. Access lasts <b>90 days</b>.',
    ],
    glance_title='DP-700 Exam Simulator at a glance: how it compares with the real DP-700 exam',
    glance=[
        ['Questions', 'Not published for each exam; Microsoft says most exams have 40–60 questions', '50 original questions, including a five-question case study'],
        ['Time', '100 minutes (120 minutes if the exam includes labs)', '100 minutes, with a countdown clock'],
        ['Skill areas', 'Implement and manage an analytics solution 30–35% · Ingest and transform data 30–35% · Monitor and optimize an analytics solution 30–35%', '17 · 17 · 16 questions'],
        ['Question types', MS_FORMATS_REAL, 'Multiple choice, multiple response, drag and drop, drop-down, matching, yes/no and a case study (no labs)'],
        ['Where', 'Pearson VUE test centre or online proctored (OnVUE)', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the DP-700 exam and certification',
         '<p>DP-700 is the exam for the <b>Microsoft Certified: Fabric Data Engineer Associate</b> certification. It tests how you ingest, transform, secure, orchestrate, '
         'monitor and optimize data engineering solutions in Microsoft Fabric, for batch and streaming data.</p>'
         f'<p>Microsoft reports a scaled score, and 700 or more passes. The certification is renewed every year with a free online assessment. {MS_RETAKE_TXT}</p>'),
        ('DP-700 skills measured',
         table(['Skill area', 'Weight', 'Questions in the simulator', 'What it covers'], [
             ['Implement and manage an analytics solution', '30–35%', '17', 'Spark, domain, OneLake and Apache Airflow workspace settings, Git, database projects, deployment pipelines, security and masking, audit logs, and orchestration with pipelines and notebooks'],
             ['Ingest and transform data', '30–35%', '17', 'Full and incremental loads, dimensional loading, shortcuts, mirroring, Copy jobs, PySpark, SQL and KQL transformations, Eventstream, Spark structured streaming and windowing'],
             ['Monitor and optimize an analytics solution', '30–35%', '16', 'Monitoring hub, capacity metrics, alerts, troubleshooting pipelines, dataflows, notebooks, Eventhouses, Eventstreams, T-SQL and shortcuts, and performance tuning'],
         ])
         + f'<p>See the {a("https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/dp-700", "official DP-700 study guide")} for every task.</p>'),
        ('Simulator features', ms_features(50, 100, 'multiple choice, multiple response, drag and drop, drop-down (hot area), matching and yes/no statements')),
        ('Who this DP-700 simulator is for',
         ul(['Data engineers who build pipelines, lakehouses and streaming solutions in Fabric.',
             'Azure Data Factory, Synapse and Databricks engineers moving to Microsoft Fabric.',
             'SQL and Python developers stepping into data engineering.',
             'Team Academy Microsoft Fabric course participants checking their readiness.'])),
        ('How the simulator helps you prepare', ms_prepare('DP-700', 50, 100, 'the skill area where your baseline score is lowest, since the three areas are weighted almost equally')),
        ('How to get access after purchase', ACCESS_STEPS('DP-700')),
        ('Official Microsoft resources and related Team Academy programmes',
         ul([
             f'Microsoft: {a("https://learn.microsoft.com/en-us/credentials/certifications/exams/dp-700/", "DP-700 exam page")} · {a("https://learn.microsoft.com/en-us/credentials/certifications/fabric-data-engineer-associate/", "certification page")} · {a("https://aka.ms/DP700-PA", "free Microsoft practice assessment")}',
             f'Microsoft: {a("https://learn.microsoft.com/training/courses/dp-700t00", "course DP-700T00")} · {a(MS_SANDBOX, "exam sandbox")} · {a(MS_RETAKE, "retake policy")}',
             f'Team Academy: {a(f"{STORE}/products/microsoft-fabric-data-warehousing", "Microsoft Fabric data warehousing")} · {a(ALL_SIMS, "all exam simulators")} · {a(f"{STORE}/pages/free-demo-class", "free demo class")}',
             f'More simulators: {R_DP600} · {R_DP900} · {R_PL300}',
         ])),
    ],
    notice=NOTICE_MS,
    faqs=[
        ('How many questions are on the DP-700 exam, and how long is it?',
         'Microsoft does not publish the exact number; it says most exams have 40–60 questions. DP-700 lasts 100 minutes, or 120 minutes if it includes labs. The simulator has 50 questions in 100 minutes.'),
        ('What is the passing score for DP-700?',
         'Microsoft uses a scaled score, and 700 or more passes.'),
        ('What does the DP-700 exam cover?',
         'Implement and manage an analytics solution, ingest and transform data, and monitor and optimize an analytics solution, each 30–35%, using PySpark, SQL and KQL.'),
        ('Do I need to know PySpark for DP-700?',
         'Yes, at a practical level: reading, transforming, aggregating and writing data with DataFrames, plus T-SQL and KQL. The simulator includes code-reading questions in all three languages.'),
        ('What is the difference between DP-700 and DP-600?',
         'DP-700 focuses on data engineering: ingestion, transformation, orchestration, streaming and monitoring. DP-600 focuses on analytics: preparing data and building semantic models.'),
        ('Are these real DP-700 exam questions?',
         'No. All questions are original practice questions written by Team Academy from the official skills measured.'),
        ('How do I access the simulator after I buy it?',
         'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The DP-700 Exam Simulator appears on your dashboard within a minute.'),
    ],
)

DP900 = dict(
    key='dp-900', short='DP-900', handle='dp-900-exam-simulator', sku='DP-900-SIM', title='DP-900 Exam Simulator',
    seo_title='DP-900 Exam Simulator – 45-Question Mock Exam | Team Academy',
    seo_desc='Practise for the DP-900 Azure Data Fundamentals exam: 45 original questions in 45 minutes, with explanations for every answer. 90-day online access.',
    alt='DP-900 Exam Simulator by Team Academy: 45 questions, 45 minutes',
    intro=[
        'The <b>DP-900 Exam Simulator</b> by Team Academy is a timed practice exam for <b>Exam DP-900: Microsoft Azure Data Fundamentals</b>, '
        'which leads to the <b>Microsoft Certified: Azure Data Fundamentals</b> certification. It follows the current skills measured.',
        'You answer <b>45 original questions in 45 minutes</b> on core data concepts, relational and non-relational data on Azure, and analytics with Microsoft Fabric, '
        'Azure Databricks and Power BI. Every question has an explanation. Access lasts <b>90 days</b>.',
    ],
    glance_title='DP-900 Exam Simulator at a glance: how it compares with the real DP-900 exam',
    glance=[
        ['Questions', 'Not published for each exam; Microsoft says most exams have 40–60 questions', '45 original questions'],
        ['Time', '45 minutes', '45 minutes, with a countdown clock'],
        ['Skill areas', 'Core data concepts 25–30% · Relational data on Azure 20–25% · Non-relational data on Azure 15–20% · Analytics workload 25–30%', '13 · 11 · 8 · 13 questions'],
        ['Question types', 'Microsoft does not announce formats in advance. Its exam sandbox shows multiple choice, drag and drop, hot area and other formats.', 'Multiple choice, multiple response, drag and drop, drop-down, matching and yes/no'],
        ['Where', 'Pearson VUE test centre or online proctored (OnVUE)', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the DP-900 exam and certification',
         '<p>DP-900 is the exam for the <b>Microsoft Certified: Azure Data Fundamentals</b> certification. It is for people who are new to data in the cloud and covers data concepts, '
         'Azure data services and analytics. There are no prerequisites.</p>'
         f'<p>Microsoft reports a scaled score, and 700 or more passes. Fundamentals certifications do not expire. {MS_RETAKE_TXT}</p>'),
        ('DP-900 skills measured',
         table(['Skill area', 'Weight', 'Questions in the simulator', 'What it covers'], [
             ['Describe core data concepts', '25–30%', '13', 'Structured, semi-structured and unstructured data, file formats, data stores, transactional and analytical workloads, and data roles'],
             ['Identify considerations for relational data on Azure', '20–25%', '11', 'Relational concepts, normalization, SQL statements, database objects, the Azure SQL family and open-source databases on Azure'],
             ['Describe considerations for working with non-relational data on Azure', '15–20%', '8', 'Azure Blob Storage, Azure Files, Azure Table storage, and Azure Cosmos DB use cases and APIs'],
             ['Describe an analytics workload', '25–30%', '13', 'Data ingestion and analytical stores, Microsoft Fabric and Azure Databricks, batch and streaming, real-time services and Power BI'],
         ])
         + f'<p>See the {a("https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/dp-900", "official DP-900 study guide")} for every task.</p>'),
        ('Simulator features', ms_features(45, 45, 'multiple choice, multiple response, drag and drop, drop-down (hot area), matching and yes/no statements', case=False)),
        ('Who this DP-900 simulator is for',
         ul(['Students and career changers starting in data.',
             'Business users, analysts and managers who work with data teams.',
             'IT professionals new to Azure data services.',
             'Anyone planning to take PL-300, DP-600 or DP-700 later.'])),
        ('How the simulator helps you prepare', ms_prepare('DP-900', 45, 45, 'core data concepts and analytics, which together make up more than half of the exam')),
        ('How to get access after purchase', ACCESS_STEPS('DP-900')),
        ('Official Microsoft resources and related Team Academy programmes',
         ul([
             f'Microsoft: {a("https://learn.microsoft.com/en-us/credentials/certifications/exams/dp-900/", "DP-900 exam page")} · {a("https://learn.microsoft.com/en-us/credentials/certifications/azure-data-fundamentals/", "certification page")} · {a("https://aka.ms/DP900-PA", "free Microsoft practice assessment")}',
             f'Microsoft: {a("https://learn.microsoft.com/training/courses/dp-900t00", "course DP-900T00")} · {a(MS_SANDBOX, "exam sandbox")} · {a(MS_RETAKE, "retake policy")}',
             f'Team Academy: {a(f"{STORE}/products/power-bi-training-course", "Power BI Data & Business Analytics course")} · {a(ALL_SIMS, "all exam simulators")} · {a(f"{STORE}/pages/free-demo-class", "free demo class")}',
             f'More simulators: {R_PL300} · {R_DP600} · {R_PL900}',
         ])),
    ],
    notice=NOTICE_MS,
    faqs=[
        ('How many questions are on the DP-900 exam, and how long is it?',
         'Microsoft does not publish the exact number; it says most exams have 40–60 questions. DP-900 lasts 45 minutes. The simulator has 45 questions in 45 minutes.'),
        ('What is the passing score for DP-900?',
         'Microsoft uses a scaled score, and 700 or more passes.'),
        ('Does the DP-900 certification expire?',
         'No. Microsoft Fundamentals certifications do not expire.'),
        ('What does the DP-900 exam cover?',
         'Core data concepts (25–30%), relational data on Azure (20–25%), non-relational data on Azure (15–20%) and analytics workloads (25–30%).'),
        ('Is DP-900 a good first step before PL-300 or DP-600?',
         'Yes. It builds the vocabulary of data stores, workloads and analytics that the associate exams assume.'),
        ('Are these real DP-900 exam questions?',
         'No. All questions are original practice questions written by Team Academy from the official skills measured.'),
        ('How do I access the simulator after I buy it?',
         'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The DP-900 Exam Simulator appears on your dashboard within a minute.'),
    ],
)

PL900 = dict(
    key='pl-900', short='PL-900', handle='pl-900-exam-simulator', sku='PL-900-SIM', title='PL-900 Exam Simulator',
    seo_title='PL-900 Exam Simulator – 45-Question Mock Exam | Team Academy',
    seo_desc='Practise for the PL-900 Power Platform Fundamentals exam: 45 original questions on Power Apps, Power Automate and Copilot Studio. 90-day access.',
    alt='PL-900 Exam Simulator by Team Academy: 45 questions, 45 minutes',
    intro=[
        'The <b>PL-900 Exam Simulator</b> by Team Academy is a timed practice exam for <b>Exam PL-900: Microsoft Power Platform Fundamentals</b>, '
        'which leads to the <b>Microsoft Certified: Power Platform Fundamentals</b> certification. It follows the skills measured as of 18 December 2026, '
        'including plans, code apps and Copilot Studio agents.',
        'You answer <b>45 original questions in 45 minutes</b> on Dataverse, environments, Power Apps, Power Automate and agents, '
        'with drag-and-drop, drop-down, matching and yes/no questions. Every question has an explanation. Access lasts <b>90 days</b>.',
    ],
    glance_title='PL-900 Exam Simulator at a glance: how it compares with the real PL-900 exam',
    glance=[
        ['Questions', 'Not published for each exam; Microsoft says most exams have 40–60 questions', '45 original questions'],
        ['Time', '45 minutes', '45 minutes, with a countdown clock'],
        ['Skill areas', 'Business value 5–10% · Manage the environment 20–25% · Power Apps 20–25% · Power Automate 20–25% · Copilot Studio agents 20–25%', '4 · 10 · 10 · 10 · 11 questions'],
        ['Question types', 'Microsoft does not announce formats in advance. Its exam sandbox shows multiple choice, drag and drop, hot area and other formats.', 'Multiple choice, multiple response, drag and drop, drop-down, matching, ordering and yes/no'],
        ['Where', 'Pearson VUE test centre or online proctored (OnVUE)', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the PL-900 exam and certification',
         '<p>PL-900 is the exam for the <b>Microsoft Certified: Power Platform Fundamentals</b> certification. It shows that you understand the business value and the core capabilities '
         'of Power Apps, Power Automate, Dataverse and Copilot Studio. There are no prerequisites.</p>'
         f'<p>Microsoft reports a scaled score, and 700 or more passes. Fundamentals certifications do not expire. {MS_RETAKE_TXT}</p>'),
        ('PL-900 skills measured',
         table(['Skill area', 'Weight', 'Questions in the simulator', 'What it covers'], [
             ['Describe the business value of Microsoft Power Platform', '5–10%', '4', 'Power Apps, Power Automate, Dataverse, connectors, Power Pages, Copilot and Copilot Studio'],
             ['Manage the Microsoft Power Platform environment', '20–25%', '10', 'Dataverse tables, relationships, forms, views and business logic, environments, security, DLP, analytics and ALM with pipelines'],
             ['Demonstrate the capabilities of Power Apps', '20–25%', '10', 'Canvas and model-driven apps, plans and plan agents, code apps, and building apps with AI'],
             ['Demonstrate the capabilities of Power Automate', '20–25%', '10', 'Cloud and desktop flows, approvals, Microsoft 365 scenarios, document automation, triggers and actions, and building flows with AI'],
             ['Describe features and capabilities of agents in Microsoft Copilot Studio', '20–25%', '11', 'Agent use cases, knowledge sources, tools including MCP servers, channels, analytics and agent evaluation'],
         ])
         + f'<p>See the {a("https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/pl-900", "official PL-900 study guide")} for every task.</p>'),
        ('Simulator features', ms_features(45, 45, 'multiple choice, multiple response, drag and drop, drop-down (hot area), ordering (build list), matching and yes/no statements', case=False)),
        ('Who this PL-900 simulator is for',
         ul(['Business users who want to build apps, flows and agents.',
             'Analysts, consultants and project managers working with Power Platform teams.',
             'IT professionals new to low-code development.',
             'Team Academy Power Apps and Power Automate course participants.'])),
        ('How the simulator helps you prepare', ms_prepare('PL-900', 45, 45, 'Copilot Studio agents and the newest Power Apps features, which are the most recently updated topics')),
        ('How to get access after purchase', ACCESS_STEPS('PL-900')),
        ('Official Microsoft resources and related Team Academy programmes',
         ul([
             f'Microsoft: {a("https://learn.microsoft.com/en-us/credentials/certifications/exams/pl-900/", "PL-900 exam page")} · {a("https://learn.microsoft.com/en-us/credentials/certifications/power-platform-fundamentals/", "certification page")} · {a("https://aka.ms/PL900-PA", "free Microsoft practice assessment")}',
             f'Microsoft: {a("https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/pl-900", "PL-900 study guide")} · {a(MS_SANDBOX, "exam sandbox")} · {a(MS_RETAKE, "retake policy")}',
             f'Team Academy: {a(f"{STORE}/products/microsoft-power-apps-power-automate", "Microsoft Power Apps & Power Automate course")} · {a(ALL_SIMS, "all exam simulators")} · {a(f"{STORE}/pages/free-demo-class", "free demo class")}',
             f'More simulators: {R_DP900} · {R_PL300} · {R_MO210}',
         ])),
    ],
    notice=NOTICE_MS,
    faqs=[
        ('How many questions are on the PL-900 exam, and how long is it?',
         'Microsoft does not publish the exact number; it says most exams have 40–60 questions. PL-900 lasts 45 minutes. The simulator has 45 questions in 45 minutes.'),
        ('What is the passing score for PL-900?',
         'Microsoft uses a scaled score, and 700 or more passes.'),
        ('Does the PL-900 certification expire?',
         'No. Microsoft Fundamentals certifications do not expire.'),
        ('What changed in the PL-900 skills on 18 December 2026?',
         'Microsoft made minor updates with no change to the weights. The skills include plans and plan agents, code apps, and Copilot Studio agents with knowledge sources, tools such as MCP servers, and evaluation.'),
        ('Do I need coding skills for PL-900?',
         'No. PL-900 is a fundamentals exam about what Power Platform can do and how to build basic apps, flows and agents.'),
        ('Are these real PL-900 exam questions?',
         'No. All questions are original practice questions written by Team Academy from the official skills measured.'),
        ('How do I access the simulator after I buy it?',
         'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The PL-900 Exam Simulator appears on your dashboard within a minute.'),
    ],
)

MO210 = dict(
    key='mo-210', short='MO-210', handle='mo-210-exam-simulator', sku='MO-210-SIM', title='MO-210 Exam Simulator',
    seo_title='MO-210 Excel Exam Simulator – 35 Questions | Team Academy',
    seo_desc='Practise for the MO-210 Excel Associate exam: 35 task-based questions in 50 minutes on worksheets, tables, formulas and charts. 90-day online access.',
    alt='MO-210 Exam Simulator by Team Academy: 35 questions, 50 minutes',
    intro=[
        'The <b>MO-210 Exam Simulator</b> by Team Academy is a timed practice exam for <b>Exam MO-210: Microsoft Excel (Microsoft 365 Apps)</b>, '
        'which leads to the <b>Microsoft Office Specialist: Excel Associate (Microsoft 365 Apps)</b> certification.',
        'You answer <b>35 task-based questions in 50 minutes</b> across the five Excel Associate skill areas: worksheets and workbooks, cells and ranges, tables, '
        'formulas and functions, and charts. Every question has an explanation. Access lasts <b>90 days</b>.',
    ],
    glance_title='MO-210 Exam Simulator at a glance: how it compares with the real MO-210 exam',
    glance=[
        ['Questions', 'Not published; project-based tasks', '35 task-based questions'],
        ['Time', '50 minutes', '50 minutes, with a countdown clock'],
        ['Skill areas', 'Manage worksheets and workbooks · Manage data cells and ranges · Manage tables and table data · Perform operations by using formulas and functions · Manage charts', '5 · 8 · 6 · 8 · 8 questions'],
        ['Format', 'Live tasks completed in Excel, delivered by Certiport; no breaks', 'Questions about the same tasks: multiple choice, drop-down, matching, ordering and yes/no'],
        ['Where', 'Certiport-proctored test centre or Certiport delivery', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the MO-210 exam and certification',
         '<p>MO-210 is the exam for the <b>Microsoft Office Specialist: Excel Associate (Microsoft 365 Apps)</b> certification. It shows that you can create and manage worksheets, '
         'format cells, work with tables, use formulas and functions, and build charts. The Expert level is MO-211.</p>'
         '<p><b>Important:</b> the real exam is completed live in Excel, as a series of project tasks. This simulator tests the same tasks as questions, '
         'so use it alongside hands-on practice in Excel.</p>'),
        ('MO-210 skill areas',
         table(['Skill area', 'Questions in the simulator', 'What it covers'], [
             ['Manage worksheets and workbooks', '5', 'Importing text and CSV files, navigating with names, print titles, freeze panes, print areas, inspecting workbooks and saving in other formats'],
             ['Manage data cells and ranges', '8', 'Paste Special, Auto Fill, inserting columns, merging, number formats, Format Painter, named ranges, sparklines and conditional formatting'],
             ['Manage tables and table data', '6', 'Creating tables, styles and style options, converting to a range, total rows, sorting on several columns and filtering'],
             ['Perform operations by using formulas and functions', '8', 'Relative, absolute, mixed and structured references, COUNT functions, IF, text functions such as LEN, MID and CONCAT, and UNIQUE'],
             ['Manage charts', '8', 'Choosing chart types, chart sheets, adding series, switching rows and columns, chart elements, quick layouts, data labels and alt text'],
         ], first_col_head=True)
         + f'<p>See the {a("https://learn.microsoft.com/certifications/mos-excel-associate-m365-apps", "official MOS Excel Associate certification page")} for details.</p>'),
        ('Simulator features',
         ul(['35 questions in 50 minutes, with a countdown clock.',
             'Task-based questions written the way the exam describes tasks: what you need to achieve, not only which button to press.',
             'Flag for review, a review screen with every question number and text-size controls.',
             'Automatic saving: stop at any time and continue later, even on another device.',
             'An explanation for every question, a score report by skill area and unlimited retakes during your 90-day access.'])),
        ('Who this MO-210 simulator is for',
         ul(['Students and job seekers who want a recognized Excel certification.',
             'Office professionals who use Excel every day and want to prove it.',
             'Team Academy Excel and MOS course participants checking their readiness.'])),
        ('How the simulator helps you prepare',
         ol(['<b>Take a baseline exam</b> to see your starting point in each skill area.',
             '<b>Practise every task in Excel</b> after reading its explanation, because the real exam is hands-on.',
             '<b>Focus on formulas and charts</b>, which have the most questions in the simulator.',
             '<b>Rehearse the full 50 minutes</b> to check your pacing.'])
         + '<p>Treat your first attempt as your honest readiness score: retakes use the same 35 questions.</p>'),
        ('How to get access after purchase', ACCESS_STEPS('MO-210')),
        ('Official resources and related Team Academy programmes',
         ul([
             f'Microsoft: {a("https://learn.microsoft.com/certifications/exams/mo-210", "MO-210 exam page")} · {a("https://learn.microsoft.com/certifications/mos-excel-associate-m365-apps", "MOS Excel Associate certification page")}',
             f'Certiport: {a("https://certiport.pearsonvue.com/Certifications/Microsoft/MOS/Practice", "official MOS practice tests")} · Microsoft: {a("https://learn.microsoft.com/training/educator-center/instructor-materials/microsoft-365-apps-certification-preparation-materials", "Microsoft 365 Apps certification prep materials")}',
             f'Team Academy: {a(f"{STORE}/products/mos-word-excel-power-point", "Microsoft Office Specialist: Word, Excel & PowerPoint")} · {a(f"{STORE}/products/advanced-excel", "Advanced Excel")} · {a(ALL_SIMS, "all exam simulators")}',
             f'More simulators: {R_PL300} · {R_PL900} · {R_DP900}',
         ])),
    ],
    notice=NOTICE_MS + ' Microsoft Office Specialist exams are delivered by Certiport, a Pearson VUE business.',
    faqs=[
        ('How long is the MO-210 exam?',
         'The exam lasts 50 minutes and is made up of project-based tasks that you complete live in Excel. Microsoft does not publish the number of tasks.'),
        ('Is the MO-210 exam multiple choice?',
         'No. You perform tasks in Excel. The simulator turns those tasks into questions so you can check your knowledge quickly; practise the tasks in Excel as well.'),
        ('What does MO-210 cover?',
         'Managing worksheets and workbooks, data cells and ranges, tables and table data, formulas and functions, and charts.'),
        ('Can I retake MO-210 if I fail?',
         'Yes. You can retake after 24 hours, then wait 48 hours before each later retake, with no annual limit.'),
        ('What is the difference between MO-210 and MO-211?',
         'MO-210 is the Excel Associate exam. MO-211 is the Excel Expert exam, which covers advanced formulas, macros, data analysis and advanced charts.'),
        ('Are these real MO-210 exam questions?',
         'No. All questions are original practice questions written by Team Academy from the MO-210 skill areas.'),
        ('How do I access the simulator after I buy it?',
         'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The MO-210 Exam Simulator appears on your dashboard within a minute.'),
    ],
)

# ---------------- Artificial Intelligence: PMI-CPMAI, AI-901, AI-103, AI-300, AB-730, AWS AIF-C01, Google Generative AI Leader, Google PMLE
RELATED += [
    a(f'{STORE}/products/pmi-cpmai-exam-simulator', 'PMI-CPMAI™ Exam Simulator'),
    a(f'{STORE}/products/ai-901-exam-simulator', 'AI-901 Exam Simulator'),
    a(f'{STORE}/products/ai-103-exam-simulator', 'AI-103 Exam Simulator'),
    a(f'{STORE}/products/ai-300-exam-simulator', 'AI-300 Exam Simulator'),
    a(f'{STORE}/products/ab-730-exam-simulator', 'AB-730 Exam Simulator'),
    a(f'{STORE}/products/aws-aif-c01-exam-simulator', 'AWS AI Practitioner (AIF-C01) Exam Simulator'),
    a(f'{STORE}/products/google-generative-ai-leader-exam-simulator', 'Google Generative AI Leader Exam Simulator'),
    a(f'{STORE}/products/google-pmle-exam-simulator', 'Google Professional ML Engineer Exam Simulator'),
]
R_CPMAI, R_AI901, R_AI103, R_AI300, R_AB730, R_AIF, R_GAIL, R_PMLE = RELATED[15:23]
TA_AI = a(f'{STORE}/collections/data-ai-courses', 'Data & AI courses')
NOTICE_MS_AI = NOTICE_MS.replace('Microsoft Dataverse, Copilot and Excel', 'Microsoft Dataverse, Microsoft Foundry, Copilot and Excel')
NOTICE_PMI_AI = ('PMI® is a registered mark and PMI-CPMAI™ is a mark of the Project Management Institute, Inc. All questions in Team Academy exam simulators are original practice questions '
                 'written by Team Academy from the official exam content outline; none are taken from a PMI exam. Team Academy simulators are independent practice products, not official PMI exams.')
NOTICE_AWS = ('AWS, Amazon Bedrock, Amazon SageMaker, Amazon Q and related marks are trademarks of Amazon.com, Inc. or its affiliates. All questions in Team Academy exam simulators are original practice '
              'questions written by Team Academy from the official exam guide; none are taken from an AWS exam. Team Academy simulators are independent practice products, not official AWS exams.')
NOTICE_GOOGLE = ('Google Cloud, Gemini, Google Workspace, BigQuery and related marks are trademarks of Google LLC. All questions in Team Academy exam simulators are original practice questions '
                 'written by Team Academy from the official exam guide; none are taken from a Google Cloud exam. Team Academy simulators are independent practice products, not official Google Cloud exams.')


def sim_features(n_q, mins, types, extra=None):
    items = [f'{n_q} questions in {mins} minutes, with a countdown clock.', f'Question types: {types}.']
    if extra: items.append(extra)
    items += ['Flag for review, a review screen with every question number, an on-screen calculator and text-size controls.',
              'Automatic saving: stop at any time and continue later, even on another device.',
              'An explanation for every question, a score report by domain and unlimited retakes during your 90-day access.']
    return ul(items)


def prep(q, mins, focus):
    return ol([
        '<b>Take a baseline exam</b> to see your starting point in each domain.',
        f'<b>Focus on {focus}</b>, then revisit the explanations for every question you missed.',
        '<b>Practise in the real tools</b> where the exam expects hands-on knowledge.',
        f'<b>Rehearse the full {mins} minutes</b> to check your pacing (about {round(mins * 60 / q)} seconds per question).',
    ]) + f'<p>Treat your first attempt as your honest readiness score: retakes use the same {q} questions. Aim to score above 70% consistently before you book.</p>'


def skills_table(rows, label='Domain'):
    return table([label, 'Weight', 'Questions in the simulator', 'What it covers'], rows)


CPMAI_PAGE = 'https://www.pmi.org/certifications/ai-project-management-cpmai'
CPMAI_ECO = 'https://www.pmi.org/-/media/pmi/documents/public/pdf/certifications/pmicpmai-exam-content-outline2025-updated.pdf'
CPMAI = dict(
    key='pmi-cpmai', short='PMI-CPMAI', handle='pmi-cpmai-exam-simulator', sku='PMI-CPMAI-SIM', title='PMI-CPMAI Exam Simulator',
    seo_title='PMI-CPMAI Simulator – 120-Question Mock Exam | Team Academy',
    seo_desc='Practise for the PMI-CPMAI exam: 120 original questions in 160 minutes across all five domains, from responsible AI to operationalizing AI. 90-day access.',
    alt='PMI-CPMAI Exam Simulator by Team Academy: 120 questions, 160 minutes',
    intro=[
        'The <b>PMI-CPMAI™ Exam Simulator</b> by Team Academy is a full-length, timed practice exam for the <b>PMI Certified Professional in Managing AI (PMI-CPMAI)™</b> certification. '
        'You answer <b>120 original questions in 160 minutes</b> in one section, as in the real exam, across the five domains of the PMI-CPMAI Examination Content Outline.',
        'The questions are practical AI project scenarios: framing the business problem, judging data readiness, evaluating models, operationalizing solutions and keeping AI responsible and trustworthy. '
        'Every question has an explanation, and your score report shows each domain. Access lasts <b>90 days</b>.',
    ],
    glance_title='PMI-CPMAI™ Exam Simulator at a glance: how it compares with the real PMI-CPMAI exam',
    glance=[
        ['Questions', '120 questions (100 scored, 20 unscored pretest)', '120 original questions, all scored'],
        ['Time', '160 minutes in one section, with no scheduled break', '160 minutes in one section, with a countdown clock'],
        ['Domains', 'Responsible and Trustworthy AI 15% · Business Needs and Solutions 26% · Data Needs 26% · AI Model Development and Evaluation 16% · Operationalize AI Solution 17%', 'Same weighting: 18 · 31 · 31 · 19 · 21 questions'],
        ['Where', 'Pearson VUE test centre or online proctored (OnVUE)', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the PMI-CPMAI™ certification',
         '<p>PMI-CPMAI recognizes professionals who lead AI projects with a structured, iterative and data-centric approach, from matching AI to a real business need through to operating AI solutions responsibly. '
         'The exam is pass/fail and PMI does not publish the passing score.</p>'
         f'<p>PMI allows up to three attempts within the one-year eligibility period. See the {a(CPMAI_PAGE, "official PMI-CPMAI page")} for eligibility and exam details.</p>'),
        ('PMI-CPMAI exam domains covered',
         skills_table([
             ['Support Responsible and Trustworthy AI Efforts', '15%', '18', 'Privacy, security, bias and fairness, transparency, explainability, regulatory compliance, accountability and audit trails'],
             ['Identify Business Needs and Solutions', '26%', '31', 'Problem framing, the patterns of AI, AI versus non-AI solutions, ROI, go/no-go feasibility, scoping and iteration planning'],
             ['Identify Data Needs', '26%', '31', 'Data sources and access, data quality, labeling, representativeness, preparation, governance, lineage and privacy'],
             ['Manage AI Model Development and Evaluation', '16%', '19', 'Choosing learning approaches, overfitting and underfitting, evaluation metrics, business acceptance criteria and generative AI evaluation'],
             ['Operationalize AI Solution', '17%', '21', 'Deployment options, monitoring, data and concept drift, retraining, MLOps, adoption, governance and planning the next iteration'],
         ])
         + f'<p>See the {a(CPMAI_ECO, "PMI-CPMAI Examination Content Outline (PDF)")} for every task.</p>'),
        ('Question types you will practise',
         ul(['<b>Scenario questions:</b> what should the AI project manager do first, next or best?',
             '<b>Multiple response:</b> questions that ask you to choose two answers.',
             '<b>Matching:</b> for example, matching use cases to the patterns of AI or data problems to quality dimensions.'])),
        ('Simulator features', sim_features(120, 160, 'multiple choice, multiple response and matching')),
        ('Who this PMI-CPMAI simulator is for',
         ul(['Project and program managers leading AI and data projects.',
             'Product owners, business analysts and consultants who shape AI initiatives.',
             'Data and IT leaders who need a common method for AI delivery.',
             'PMP® holders adding AI project management to their skills.'])),
        ('How the simulator helps you prepare', prep(120, 160, 'business needs and data needs, which together make up more than half of the exam')),
        ('How to get access after purchase', ACCESS_STEPS('PMI-CPMAI')),
        ('Official PMI resources and related Team Academy programmes',
         ul([f'PMI: {a(CPMAI_PAGE, "PMI-CPMAI certification page")} · {a(CPMAI_ECO, "Examination Content Outline (PDF)")}',
             f'Team Academy: {a(f"{STORE}/products/gen-ai-for-project-management-in-doha-qatar", "Gen AI for Project Management")} · {a(f"{STORE}/products/agentic-ai", "Agentic AI – Practical Business Applications")} · {TA_AI}',
             f'More simulators: {RELATED[0]} · {R_AB730} · {R_AIF}'])),
    ],
    notice=NOTICE_PMI_AI,
    faqs=[
        ('How many questions are on the PMI-CPMAI exam, and how long is it?',
         'The PMI-CPMAI exam has 120 questions (100 scored and 20 unscored pretest questions) in 160 minutes, in one section with no scheduled break. The simulator uses the same format.'),
        ('What are the PMI-CPMAI exam domains?',
         'Support Responsible and Trustworthy AI Efforts (15%), Identify Business Needs and Solutions (26%), Identify Data Needs (26%), Manage AI Model Development and Evaluation (16%) and Operationalize AI Solution (17%).'),
        ('Do I need to be a data scientist to pass PMI-CPMAI?',
         'No. The exam focuses on managing AI projects: business fit, data readiness, evaluation against business goals, operation and responsible AI. You need to understand AI concepts, not write code.'),
        ('How many times can I take the PMI-CPMAI exam?',
         'PMI allows up to three attempts within the one-year eligibility period.'),
        ('Are these real PMI-CPMAI exam questions?',
         'No. All questions are original practice questions written by Team Academy from the domains of the PMI-CPMAI Examination Content Outline.'),
        ('How many times can I take the practice exam?',
         'As many times as you like during your 90-day access. Retakes use the same questions with the answer options shuffled.'),
        ('How do I access the simulator after I buy it?',
         'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The PMI-CPMAI Exam Simulator appears on your dashboard within a minute.'),
    ],
)


def ms_ai_page(key, short, sku, title, seo_title, seo_desc, alt, cert, intro2, glance, about, rows, guide, types, extra, who, focus, resources, faqs, n_q, mins):
    return dict(key=key, short=short, handle=f'{key}-exam-simulator', sku=sku, title=title, seo_title=seo_title, seo_desc=seo_desc, alt=alt,
                intro=[f'The <b>{short} Exam Simulator</b> by Team Academy is a timed practice exam for <b>{cert}</b>. ' + intro2[0], intro2[1]],
                glance_title=f'{short} Exam Simulator at a glance: how it compares with the real {short} exam', glance=glance,
                sections=[(f'About the {short} exam and certification', about),
                          (f'{short} skills measured', skills_table(rows, 'Skill area') + f'<p>See the {a(guide, f"official {short} study guide")} for every task.</p>'),
                          ('Simulator features', sim_features(n_q, mins, types, extra)),
                          (f'Who this {short} simulator is for', ul(who)),
                          ('How the simulator helps you prepare', prep(n_q, mins, focus)),
                          ('How to get access after purchase', ACCESS_STEPS(short)),
                          ('Official Microsoft resources and related Team Academy programmes', ul(resources))],
                notice=NOTICE_MS_AI, faqs=faqs)


MS_TYPES = 'multiple choice, multiple response, drag and drop, drop-down (hot area), ordering, matching and yes/no statements'
ACCESS_FAQ = lambda s: ('How do I access the simulator after I buy it?', f'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The {s} Exam Simulator appears on your dashboard within a minute.')
REAL_FAQ = lambda s: (f'Are these real {s} exam questions?', 'No. All questions are original practice questions written by Team Academy from the official skills measured.')
MS_Q = 'Not published for each exam; Microsoft says most exams have 40–60 questions'
MS_WHERE = ['Where', 'Pearson VUE test centre or online proctored (OnVUE)', 'Online in your browser, in English, for 90 days']

AI901 = ms_ai_page(
    'ai-901', 'AI-901', 'AI-901-SIM', 'AI-901 Exam Simulator',
    'AI-901 Exam Simulator – 45-Question Mock Exam | Team Academy',
    'Practise for the AI-901 Azure AI Fundamentals exam: 45 original questions on AI concepts and Microsoft Foundry, with explanations. 90-day online access.',
    'AI-901 Exam Simulator by Team Academy: 45 questions, 45 minutes',
    'Exam AI-901: Microsoft Azure AI Fundamentals',
    ['AI-901 replaced AI-900 on 30 June 2026 and leads to the <b>Microsoft Certified: Azure AI Fundamentals</b> certification. The simulator follows the skills measured as of 15 April 2026.',
     'You answer <b>45 original questions in 45 minutes</b> on responsible AI, models, AI workloads and building simple generative AI, agent, speech, vision and information-extraction solutions with <b>Microsoft Foundry</b>. Every question has an explanation. Access lasts <b>90 days</b>.'],
    [['Questions', MS_Q, '45 original questions'], ['Time', '45 minutes', '45 minutes, with a countdown clock'],
     ['Skill areas', 'Identify AI concepts and capabilities 40–45% · Implement AI solutions by using Microsoft Foundry 55–60%', '19 · 26 questions'],
     ['Question types', 'Microsoft does not announce formats in advance; its exam sandbox shows multiple choice, drag and drop, hot area and other formats.', 'Multiple choice, multiple response, drag and drop, drop-down, ordering, matching and yes/no'], MS_WHERE],
    '<p>AI-901 is the exam for <b>Microsoft Certified: Azure AI Fundamentals</b>. It replaced AI-900, which retired on 30 June 2026, and the certification name did not change. '
    'Unlike AI-900, more than half of the exam is about building AI solutions with Microsoft Foundry, and basic Python reading skills are expected.</p>'
    f'<p>Microsoft reports a scaled score, and 700 or more passes. Fundamentals certifications do not expire. {MS_RETAKE_TXT}</p>',
    [['Identify AI concepts and capabilities', '40–45%', '19', 'Responsible AI principles, how generative models work, model choice and settings, and AI workloads such as text, speech, vision and information extraction'],
     ['Implement AI solutions by using Microsoft Foundry', '55–60%', '26', 'Prompts, deploying and testing models, simple chat and agent clients, Azure Language, Azure Speech, multimodal vision and Content Understanding']],
    'https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-901', MS_TYPES, 'Short Python code snippets, like those in the exam.',
    ['Students and career changers starting in AI.', 'Business and IT professionals who want to understand Azure AI services.', 'Former AI-900 candidates who need the new exam.', 'Anyone planning to take AI-103 later.'],
    'building solutions with Microsoft Foundry, which carries more than half of the exam',
    [f'Microsoft: {a("https://learn.microsoft.com/credentials/certifications/exams/ai-901/", "AI-901 exam page")} · {a("https://learn.microsoft.com/en-us/training/courses/ai-901t00", "course AI-901T00")} · {a("https://aka.ms/examdemo", "exam sandbox")}',
     f'Team Academy: {TA_AI} · {a(f"{STORE}/products/data-science-and-machine-learning-dev-ops", "Certified Data Scientist – Machine Learning")}',
     f'More simulators: {R_AI103} · {R_AB730} · {R_DP900}'],
    [('How many questions are on the AI-901 exam, and how long is it?', 'Microsoft does not publish the exact number; it says most exams have 40–60 questions. AI-901 lasts 45 minutes. The simulator has 45 questions in 45 minutes.'),
     ('Did AI-901 replace AI-900?', 'Yes. AI-900 retired on 30 June 2026. AI-901 leads to the same Microsoft Certified: Azure AI Fundamentals certification.'),
     ('What is the passing score for AI-901?', 'Microsoft uses a scaled score, and 700 or more passes.'),
     ('Do I need to know Python for AI-901?', 'Basic Python reading skills help: some questions show short code that calls models and services from Microsoft Foundry.'),
     REAL_FAQ('AI-901'), ACCESS_FAQ('AI-901')], 45, 45)

AI103 = ms_ai_page(
    'ai-103', 'AI-103', 'AI-103-SIM', 'AI-103 Exam Simulator',
    'AI-103 Exam Simulator – 50-Question Mock Exam | Team Academy',
    'Practise for the AI-103 Azure AI Apps and Agents Developer exam: 50 original questions on Foundry, RAG and agents, with a case study. 90-day access.',
    'AI-103 Exam Simulator by Team Academy: 50 questions, 100 minutes',
    'Exam AI-103: Developing AI Apps and Agents on Azure',
    ['AI-103 replaced AI-102 and leads to the <b>Microsoft Certified: Azure AI Apps and Agents Developer Associate</b> certification. The simulator follows the skills measured as of 16 April 2026.',
     'You answer <b>50 original questions in 100 minutes</b> on planning and securing Foundry solutions, RAG, agents and multi-agent workflows, vision, text, speech and information extraction, including a case study. Every question has an explanation. Access lasts <b>90 days</b>.'],
    [['Questions', MS_Q, '50 original questions, including a five-question case study'], ['Time', '100 minutes (120 minutes if the exam includes labs)', '100 minutes, with a countdown clock'],
     ['Skill areas', 'Plan and manage 25–30% · Generative AI and agentic 30–35% · Computer vision 10–15% · Text analysis 10–15% · Information extraction 10–15%', '14 · 17 · 6 · 6 · 7 questions'],
     ['Question types', MS_FORMATS_REAL, 'Multiple choice, multiple response, drag and drop, drop-down, ordering, matching, yes/no and a case study (no labs)'], MS_WHERE],
    '<p>AI-103 is the exam for <b>Microsoft Certified: Azure AI Apps and Agents Developer Associate</b>. It replaced AI-102 (Azure AI Engineer Associate), which retired on 30 June 2026, '
    'and focuses on building generative AI apps and agents with Microsoft Foundry.</p>'
    f'<p>Microsoft reports a scaled score, and 700 or more passes. The certification is renewed every year with a free online assessment. {MS_RETAKE_TXT}</p>',
    [['Plan and manage an Azure AI solution', '25–30%', '14', 'Choosing models and Foundry services, deployments and quotas, CI/CD, monitoring, keyless security, private networking and responsible AI guardrails'],
     ['Implement generative AI and agentic solutions', '30–35%', '17', 'RAG, workflows, evaluation, Foundry SDKs, agent tools and memory, multi-agent orchestration, approvals, tracing and structured outputs'],
     ['Implement computer vision solutions', '10–15%', '6', 'Image and video generation and editing, multimodal understanding, alt text, Content Understanding and visual prompt-injection risks'],
     ['Implement text analysis solutions', '10–15%', '6', 'Entity extraction, content safety, translation, domain-specific outputs and speech for agents'],
     ['Implement information extraction solutions', '10–15%', '7', 'Indexing with OCR and skills, keyword, vector and hybrid search, chunking and Content Understanding for documents']],
    'https://learn.microsoft.com/credentials/certifications/resources/study-guides/ai-103', MS_TYPES, 'A five-question case study shown beside its questions.',
    ['Developers who build generative AI apps and agents on Azure.', 'Former AI-102 candidates moving to the new exam.', 'Solution architects designing RAG and agent solutions.', 'AI-901 holders ready for the associate level.'],
    'generative AI and agents, the largest skill area',
    [f'Microsoft: {a("https://learn.microsoft.com/credentials/certifications/exams/ai-103/", "AI-103 exam page")} · {a("https://learn.microsoft.com/training/courses/ai-103t00", "course AI-103T00")} · {a("https://aka.ms/examdemo", "exam sandbox")}',
     f'Team Academy: {a(f"{STORE}/products/agentic-ai", "Agentic AI – Practical Business Applications")} · {TA_AI}',
     f'More simulators: {R_AI901} · {R_AI300} · {R_DP600}'],
    [('How many questions are on the AI-103 exam, and how long is it?', 'Microsoft does not publish the exact number; it says most exams have 40–60 questions. AI-103 lasts 100 minutes, or 120 minutes if it includes labs. The simulator has 50 questions in 100 minutes.'),
     ('Did AI-103 replace AI-102?', 'Yes. AI-102 (Azure AI Engineer Associate) retired on 30 June 2026. AI-103 leads to the Azure AI Apps and Agents Developer Associate certification.'),
     ('What is the passing score for AI-103?', 'Microsoft uses a scaled score, and 700 or more passes.'),
     ('What does AI-103 focus on?', 'Building generative AI apps and agents with Microsoft Foundry: planning and securing solutions, RAG, agents and multi-agent workflows, plus vision, text and information extraction.'),
     REAL_FAQ('AI-103'), ACCESS_FAQ('AI-103')], 50, 100)

AI300 = ms_ai_page(
    'ai-300', 'AI-300', 'AI-300-SIM', 'AI-300 Exam Simulator',
    'AI-300 Exam Simulator – 50-Question Mock Exam | Team Academy',
    'Practise for the AI-300 MLOps Engineer exam: 50 original questions on Azure Machine Learning and GenAIOps in Foundry, with a case study. 90-day access.',
    'AI-300 Exam Simulator by Team Academy: 50 questions, 100 minutes',
    'Exam AI-300: Operationalizing Machine Learning and Generative AI Solutions',
    ['AI-300 replaced DP-100 and leads to the <b>Microsoft Certified: Machine Learning Operations Engineer Associate</b> certification. The simulator follows the current skills measured.',
     'You answer <b>50 original questions in 100 minutes</b> on MLOps with Azure Machine Learning and GenAIOps with Microsoft Foundry: infrastructure, training, deployment, monitoring, evaluation and optimization, including a case study. Access lasts <b>90 days</b>.'],
    [['Questions', MS_Q, '50 original questions, including a five-question case study'], ['Time', '100 minutes (120 minutes if the exam includes labs)', '100 minutes, with a countdown clock'],
     ['Skill areas', 'MLOps infrastructure 15–20% · ML model lifecycle 25–30% · GenAIOps infrastructure 20–25% · GenAI quality and observability 10–15% · Optimize GenAI 10–15%', '9 · 15 · 12 · 7 · 7 questions'],
     ['Question types', MS_FORMATS_REAL, 'Multiple choice, drag and drop, drop-down, ordering, matching, yes/no and a case study (no labs)'], MS_WHERE],
    '<p>AI-300 is the exam for <b>Microsoft Certified: Machine Learning Operations Engineer Associate</b>. It replaced DP-100 (Azure Data Scientist Associate), which retired on 1 June 2026, '
    'and covers operationalizing both classic machine learning and generative AI.</p>'
    f'<p>Microsoft reports a scaled score, and 700 or more passes. The certification is renewed every year with a free online assessment. {MS_RETAKE_TXT}</p>',
    [['Design and implement an MLOps infrastructure', '15–20%', '9', 'Workspaces, datastores, compute, access control, assets, registries, Bicep, GitHub Actions and network isolation'],
     ['Implement machine learning model lifecycle and operations', '25–30%', '15', 'MLflow tracking, AutoML, sweeps, command and distributed jobs, pipelines, model registration, Responsible AI dashboard, endpoints, rollout and drift'],
     ['Design and implement a GenAIOps infrastructure', '20–25%', '12', 'Foundry resources and projects, managed identity, private networking, serverless and managed compute, model versions, provisioned throughput and prompt version control'],
     ['Implement generative AI quality assurance and observability', '10–15%', '7', 'Evaluation data sets, quality and safety evaluators, custom evaluators, continuous monitoring, tracing and token costs'],
     ['Optimize generative AI systems and model performance', '10–15%', '7', 'Retrieval tuning, embeddings, hybrid search, fine-tuning methods, synthetic data and A/B testing']],
    'https://learn.microsoft.com/credentials/certifications/resources/study-guides/ai-300', 'multiple choice, drag and drop, drop-down (hot area), ordering, matching and yes/no statements', 'A five-question case study shown beside its questions.',
    ['ML engineers and data scientists who deploy and operate models.', 'Former DP-100 candidates moving to the new exam.', 'Platform engineers supporting AI teams.', 'AI-103 holders who want to cover operations.'],
    'the model lifecycle, the largest skill area',
    [f'Microsoft: {a("https://learn.microsoft.com/credentials/certifications/exams/ai-300/", "AI-300 exam page")} · {a("https://learn.microsoft.com/training/courses/ai-300t00", "course AI-300T00")} · {a("https://aka.ms/examdemo", "exam sandbox")}',
     f'Team Academy: {a(f"{STORE}/products/data-science-and-machine-learning-dev-ops", "Certified Data Scientist – Machine Learning")} · {TA_AI}',
     f'More simulators: {R_AI103} · {R_PMLE} · {R_DP700}'],
    [('How many questions are on the AI-300 exam, and how long is it?', 'Microsoft does not publish the exact number; it says most exams have 40–60 questions. AI-300 lasts 100 minutes, or 120 minutes if it includes labs. The simulator has 50 questions in 100 minutes.'),
     ('Did AI-300 replace DP-100?', 'Yes. DP-100 (Azure Data Scientist Associate) retired on 1 June 2026. AI-300 leads to the Machine Learning Operations Engineer Associate certification.'),
     ('What is the passing score for AI-300?', 'Microsoft uses a scaled score, and 700 or more passes.'),
     ('Does AI-300 cover generative AI as well as classic ML?', 'Yes. About half covers MLOps with Azure Machine Learning, and the rest covers GenAIOps, evaluation and optimization with Microsoft Foundry.'),
     REAL_FAQ('AI-300'), ACCESS_FAQ('AI-300')], 50, 100)

AB730 = ms_ai_page(
    'ab-730', 'AB-730', 'AB-730-SIM', 'AB-730 Exam Simulator',
    'AB-730 Exam Simulator – 45-Question Mock Exam | Team Academy',
    'Practise for the AB-730 AI Business Professional exam: 45 original questions on Copilot prompts, content, meetings, agents and Cowork. 90-day access.',
    'AB-730 Exam Simulator by Team Academy: 45 questions, 45 minutes',
    'Exam AB-730: AI Business Professional',
    ['AB-730 leads to the <b>Microsoft Certified: AI Business Professional</b> certification. The simulator follows the skills measured as of 11 January 2027, when Microsoft renamed the product Microsoft Copilot and added Copilot Cowork.',
     'You answer <b>45 original questions in 45 minutes</b> on generative AI fundamentals, prompts and chats, business content and meetings, prebuilt agents and Copilot Cowork. Every question has an explanation. Access lasts <b>90 days</b>.'],
    [['Questions', 'Not published; Microsoft says most exams have 40–60 questions', '45 original questions'], ['Time', 'Not shown on the certification page; confirm when you register', '45 minutes, with a countdown clock'],
     ['Skill areas', 'Generative AI fundamentals 25–30% · Prompts and chats 20–25% · Business content and collaboration 20–25% · Agents 20–25%', '13 · 11 · 11 · 10 questions'],
     ['Question types', 'Microsoft does not announce formats in advance; its exam sandbox shows multiple choice, drag and drop, hot area and other formats.', 'Multiple choice, drag and drop, drop-down, ordering, matching and yes/no'], MS_WHERE],
    '<p>AB-730 is the exam for <b>Microsoft Certified: AI Business Professional</b>, a beginner-level certification for business users who work with Microsoft Copilot every day. '
    'From 11 January 2027 the English exam uses the name Microsoft Copilot and includes Copilot Cowork.</p>'
    f'<p>Microsoft reports a scaled score, and 700 or more passes. {MS_RETAKE_TXT}</p>',
    [['Understand generative AI fundamentals', '25–30%', '13', 'How Copilot protects data, Work IQ and other context, choosing Copilot Chat, agents or Cowork, and risks such as inaccuracy, prompt injection and over-reliance'],
     ['Manage prompts and chats by using Microsoft Copilot', '20–25%', '11', 'Effective prompts, model choice, referencing sources, saving, scheduling and sharing prompts, memory, custom instructions, chat history and Notebooks'],
     ['Manage business content and collaboration by using Microsoft Copilot', '20–25%', '11', 'Connectors, content across Word, Excel, PowerPoint and Outlook, images, validating output, meeting preparation, Facilitator, catch-up, intelligent recap and Copilot Pages'],
     ['Drive business outcomes by using agents', '20–25%', '10', 'Researcher and Analyst, prebuilt versus custom agents, filtering chats by agent, and delegating work to Copilot Cowork with skills and approvals']],
    'https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-730', 'multiple choice, drag and drop, drop-down (hot area), ordering, matching and yes/no statements', None,
    ['Business users who use Microsoft Copilot at work.', 'Managers and team leads driving Copilot adoption.', 'Assistants, coordinators and analysts who want a recognized AI credential.', 'Team Academy Microsoft Copilot course participants.'],
    'generative AI fundamentals and responsible use, the largest skill area',
    [f'Microsoft: {a("https://learn.microsoft.com/credentials/certifications/ai-business-professional/", "AI Business Professional certification page")} · {a("https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-730", "AB-730 study guide")}',
     f'Team Academy: {a(f"{STORE}/products/microsoft-copilot", "Microsoft Copilot – AI Business Practitioner training")} · {TA_AI}',
     f'More simulators: {R_AI901} · {R_PL900} · {R_CPMAI}'],
    [('How long is the AB-730 exam?', 'Microsoft does not show the duration on the certification page, so confirm it when you register. The simulator gives you 45 minutes for 45 questions.'),
     ('What changed in AB-730 on 11 January 2027?', 'The English exam uses the new product name, Microsoft Copilot, and adds Copilot Cowork. The skill-area weights did not change.'),
     ('What is the passing score for AB-730?', 'Microsoft uses a scaled score, and 700 or more passes.'),
     ('Do I need technical skills for AB-730?', 'No. AB-730 is for business users and focuses on using Copilot, agents and Cowork safely and effectively in daily work.'),
     REAL_FAQ('AB-730'), ACCESS_FAQ('AB-730')], 45, 45)

AIF_PAGE = 'https://aws.amazon.com/certification/certified-ai-practitioner/'
AIF_GUIDE = 'https://docs.aws.amazon.com/aws-certification/latest/ai-practitioner-01/ai-practitioner-01.html'
AIF = dict(
    key='aws-aif-c01', short='AIF-C01', handle='aws-aif-c01-exam-simulator', sku='AIF-C01-SIM', title='AWS AI Practitioner (AIF-C01) Exam Simulator',
    seo_title='AWS AI Practitioner (AIF-C01) Exam Simulator | Team Academy',
    seo_desc='Practise for the AWS Certified AI Practitioner (AIF-C01) exam: 65 original questions in 90 minutes across all five domains. 90-day online access.',
    alt='AWS AI Practitioner (AIF-C01) Exam Simulator by Team Academy: 65 questions, 90 minutes',
    intro=[
        'The <b>AWS AI Practitioner (AIF-C01) Exam Simulator</b> by Team Academy is a full-length, timed practice exam for the <b>AWS Certified AI Practitioner</b> certification. '
        'You answer <b>65 original multiple-choice and multiple-response questions in 90 minutes</b>, as in the real exam, weighted by the five official content domains.',
        'The questions cover AI and ML basics, generative AI, Amazon Bedrock, RAG, prompt engineering, responsible AI, security and governance on AWS. '
        'Every question has an explanation, and your score report shows each domain. Access lasts <b>90 days</b>.',
    ],
    glance_title='AWS AI Practitioner Exam Simulator at a glance: how it compares with the real AIF-C01 exam',
    glance=[
        ['Questions', '65 questions: 50 scored and 15 unscored', '65 original questions, all scored'],
        ['Time', '90 minutes', '90 minutes, with a countdown clock'],
        ['Domains', 'Fundamentals of AI and ML 20% · Fundamentals of GenAI 24% · Applications of Foundation Models 28% · Responsible AI 14% · Security, Compliance and Governance 14%', 'Same weighting: 13 · 16 · 18 · 9 · 9 questions'],
        ['Question types', 'Multiple choice and multiple response', 'Multiple choice and multiple response'],
        ['Where', 'Pearson VUE test centre or online proctored', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the AWS Certified AI Practitioner certification',
         '<p>AWS Certified AI Practitioner (AIF-C01) validates a foundational understanding of AI, machine learning and generative AI concepts and of the AWS services that support them. It is for people in any role, not only engineers.</p>'
         f'<p>AWS reports a scaled score from 100 to 1,000, and 700 or more passes. After a failed attempt you wait 14 days before retaking. See the {a(AIF_PAGE, "official AWS AI Practitioner page")}.</p>'),
        ('AIF-C01 content domains covered',
         skills_table([
             ['Fundamentals of AI and ML', '20%', '13', 'AI, ML and deep learning, learning types, inference types, ML lifecycle, metrics and AWS AI services such as Transcribe, Comprehend, Translate and Polly'],
             ['Fundamentals of Generative AI', '24%', '16', 'Tokens, embeddings, transformers, multimodal and diffusion models, capabilities and limits, business value, Amazon Bedrock, SageMaker JumpStart and Amazon Q'],
             ['Applications of Foundation Models', '28%', '18', 'Model selection, inference parameters, RAG with Knowledge Bases, vector stores, agents, prompt engineering, fine-tuning and evaluation metrics'],
             ['Guidelines for Responsible AI', '14%', '9', 'Fairness, Guardrails, legal risks, bias and variance, SageMaker Clarify, Amazon A2I, Model Cards and explainability'],
             ['Security, Compliance, and Governance for AI Solutions', '14%', '9', 'IAM, encryption, Macie, PrivateLink, shared responsibility, lineage, CloudTrail, Audit Manager, Artifact and Config'],
         ])
         + f'<p>See the {a(AIF_GUIDE, "official AIF-C01 exam guide")} for the task statements in each domain.</p>'),
        ('Simulator features', sim_features(65, 90, 'multiple choice and multiple response (choose two)')),
        ('Who this AIF-C01 simulator is for',
         ul(['Business, sales and project professionals who work with AI on AWS.', 'IT professionals starting with AWS AI and generative AI services.', 'AWS Cloud Practitioners adding AI to their skills.', 'Anyone preparing for associate-level AWS AI certifications.'])),
        ('How the simulator helps you prepare', prep(65, 90, 'applications of foundation models, the largest domain')),
        ('How to get access after purchase', ACCESS_STEPS('AWS AI Practitioner (AIF-C01)')),
        ('Official AWS resources and related Team Academy programmes',
         ul([f'AWS: {a(AIF_PAGE, "AWS Certified AI Practitioner page")} · {a(AIF_GUIDE, "AIF-C01 exam guide")}',
             f'Team Academy: {a(f"{STORE}/products/generative-ai-for-cxos-business-leaders", "Generative AI for CXOs & Business Leaders")} · {TA_AI}',
             f'More simulators: {R_GAIL} · {R_AI901} · {R_CPMAI}'])),
    ],
    notice=NOTICE_AWS,
    faqs=[
        ('How many questions are on the AWS AI Practitioner exam, and how long is it?',
         'The AIF-C01 exam has 65 questions (50 scored and 15 unscored) in 90 minutes. The simulator uses the same number of questions and time, and every question is scored.'),
        ('What is the passing score for AIF-C01?', 'AWS uses a scaled score from 100 to 1,000; 700 or more passes.'),
        ('What question types are on the exam?', 'Multiple choice (one correct answer) and multiple response (two or more correct answers). Unanswered questions count as wrong, and there is no penalty for guessing.'),
        ('What are the AIF-C01 domains?', 'Fundamentals of AI and ML (20%), Fundamentals of GenAI (24%), Applications of Foundation Models (28%), Guidelines for Responsible AI (14%) and Security, Compliance, and Governance for AI Solutions (14%).'),
        ('How soon can I retake the exam if I fail?', 'AWS requires a 14-day wait after a failed attempt.'),
        ('Are these real AWS exam questions?', 'No. All questions are original practice questions written by Team Academy from the official exam guide.'),
        ('How do I access the simulator after I buy it?', 'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The simulator appears on your dashboard within a minute.'),
    ],
)

GAIL_PAGE = 'https://cloud.google.com/learn/certification/generative-ai-leader'
GAIL_GUIDE = 'https://services.google.com/fh/files/misc/generative_ai_leader_exam_guide_english.pdf'
GAIL = dict(
    key='google-generative-ai-leader', short='Generative AI Leader', handle='google-generative-ai-leader-exam-simulator', sku='GENAI-LEADER-SIM', title='Google Generative AI Leader Exam Simulator',
    seo_title='Google Generative AI Leader Exam Simulator | Team Academy',
    seo_desc='Practise for the Google Cloud Generative AI Leader exam: 50 original questions in 90 minutes on gen AI, Gemini and Google Cloud offerings. 90-day access.',
    alt='Google Generative AI Leader Exam Simulator by Team Academy: 50 questions, 90 minutes',
    intro=[
        'The <b>Google Generative AI Leader Exam Simulator</b> by Team Academy is a timed practice exam for the <b>Google Cloud Certified Generative AI Leader</b> certification. '
        'You answer <b>50 original multiple-choice questions in 90 minutes</b> across the four sections of the official exam guide.',
        'The questions cover gen AI fundamentals, Google models such as Gemini, Gemma, Imagen and Veo, Gemini Enterprise and other Google Cloud offerings, prompting and grounding techniques, '
        'and business strategy, security and responsible AI. Every question has an explanation. Access lasts <b>90 days</b>.',
    ],
    glance_title='Generative AI Leader Exam Simulator at a glance: how it compares with the real exam',
    glance=[
        ['Questions', '50–60 multiple-choice questions', '50 original multiple-choice questions'],
        ['Time', '90 minutes', '90 minutes, with a countdown clock'],
        ['Sections', "Fundamentals of gen AI ~30% · Google Cloud's gen AI offerings ~35% · Techniques to improve output ~20% · Business strategies ~15%", '15 · 18 · 10 · 7 questions'],
        ['Breaks', 'No breaks on online-proctored exams', 'No scheduled break'],
        ['Where', 'Online proctored or at a test centre', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the Generative AI Leader certification',
         '<p>The Google Cloud Certified Generative AI Leader certification is for professionals in any role, with or without hands-on technical experience, who shape how their organization uses generative AI. '
         'The certification is valid for three years.</p>'
         f'<p>Results are pass or fail. After a failed attempt you wait at least 14 days, with up to ten attempts in a year. See the {a(GAIL_PAGE, "official Generative AI Leader page")}.</p>'),
        ('Exam sections covered',
         skills_table([
             ['Fundamentals of gen AI', '~30%', '15', 'Core concepts, ML approaches, data types and quality, the layers of the gen AI landscape and Google models: Gemini, Gemma, Imagen and Veo'],
             ["Google Cloud's gen AI offerings", '~35%', '18', 'Google Cloud strengths, Gemini app, Gemini Enterprise, Gemini for Google Workspace, Agent Search, Customer Engagement Suite, Model Garden, AutoML, RAG APIs and agent tooling'],
             ['Techniques to improve gen AI model output', '~20%', '10', 'Model limitations, human in the loop, prompting techniques, ReAct, grounding with first-party data and Google Search, and sampling settings'],
             ['Business strategies for a successful gen AI solution', '~15%', '7', 'Choosing and measuring solutions, the Secure AI Framework (SAIF), Google Cloud security tools, privacy and responsible AI'],
         ], 'Section')
         + f'<p>See the {a(GAIL_GUIDE, "official exam guide (PDF)")} for every topic.</p>'),
        ('Simulator features', sim_features(50, 90, 'multiple choice, using the product names in the current exam guide')),
        ('Who this Generative AI Leader simulator is for',
         ul(['Business leaders, managers and consultants guiding gen AI adoption.', 'Product, marketing and operations professionals working with gen AI.', 'Sales and customer-facing teams at Google Cloud partners.', 'Anyone who wants a non-technical gen AI credential.'])),
        ('How the simulator helps you prepare', prep(50, 90, "Google Cloud's offerings, the largest section, where product names matter")),
        ('How to get access after purchase', ACCESS_STEPS('Google Generative AI Leader')),
        ('Official Google Cloud resources and related Team Academy programmes',
         ul([f'Google Cloud: {a(GAIL_PAGE, "Generative AI Leader certification page")} · {a(GAIL_GUIDE, "exam guide (PDF)")}',
             f'Team Academy: {a(f"{STORE}/products/generative-ai-for-cxos-business-leaders", "Generative AI for CXOs & Business Leaders")} · {TA_AI}',
             f'More simulators: {R_AIF} · {R_AB730} · {R_PMLE}'])),
    ],
    notice=NOTICE_GOOGLE,
    faqs=[
        ('How many questions are on the Generative AI Leader exam, and how long is it?', 'The exam has 50 to 60 multiple-choice questions in 90 minutes. The simulator has 50 questions in 90 minutes.'),
        ('Do I need technical experience for this certification?', 'No. It is designed for anyone in any job role, with or without hands-on technical experience.'),
        ('What does the exam cover?', "Fundamentals of gen AI (~30%), Google Cloud's gen AI offerings (~35%), techniques to improve gen AI model output (~20%) and business strategies for a successful gen AI solution (~15%)."),
        ('How long is the certification valid?', 'Three years.'),
        ('Can I take a break during the exam?', 'Breaks are not allowed on online-proctored exams.'),
        ('Are these real Google Cloud exam questions?', 'No. All questions are original practice questions written by Team Academy from the official exam guide.'),
        ('How do I access the simulator after I buy it?', 'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The simulator appears on your dashboard within a minute.'),
    ],
)

PMLE_PAGE = 'https://cloud.google.com/learn/certification/machine-learning-engineer'
PMLE_GUIDE = 'https://services.google.com/fh/files/misc/professional_machine_learning_engineer_exam_guide_english_new.pdf'
PMLE = dict(
    key='google-pmle', short='Professional ML Engineer', handle='google-pmle-exam-simulator', sku='PMLE-SIM', title='Google Professional ML Engineer Exam Simulator',
    seo_title='Google ML Engineer (PMLE) Exam Simulator | Team Academy',
    seo_desc='Practise for the Google Cloud Professional ML Engineer exam: 50 original questions in 2 hours on the June 2026 guide and Agent Platform. 90-day access.',
    alt='Google Professional ML Engineer Exam Simulator by Team Academy: 50 questions, 120 minutes',
    intro=[
        'The <b>Google Professional ML Engineer Exam Simulator</b> by Team Academy is a timed practice exam for the <b>Google Cloud Certified Professional Machine Learning Engineer</b> certification, '
        'built on the exam guide as of 1 June 2026, which moved from Vertex AI to <b>Gemini Enterprise Agent Platform</b>.',
        'You answer <b>50 original multiple-choice and multiple-select questions in 120 minutes</b> across all six sections: low-code AI, data and model collaboration, scaling, serving, pipelines and monitoring. '
        'Every question has an explanation. Access lasts <b>90 days</b>.',
    ],
    glance_title='Professional ML Engineer Exam Simulator at a glance: how it compares with the real exam',
    glance=[
        ['Questions', '50–60 multiple-choice and multiple-select questions', '50 original questions'],
        ['Time', '2 hours', '120 minutes, with a countdown clock'],
        ['Sections', 'Low-code AI ~13% · Collaborating on data and models ~16% · Scaling prototypes ~21% · Serving and scaling ~20% · Pipelines ~18% · Monitoring ~13%', '6 · 8 · 11 · 10 · 9 · 6 questions'],
        ['Breaks', 'No breaks on online-proctored exams', 'No scheduled break'],
        ['Where', 'Online proctored or at a test centre', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the Professional Machine Learning Engineer certification',
         '<p>The Professional Machine Learning Engineer certification shows that you can build, evaluate, productionize and optimize AI solutions on Google Cloud. The exam guide dated 1 June 2026 '
         'reflects the move from Vertex AI to Gemini Enterprise Agent Platform. The exam does not directly test coding, but you should be able to read short Python and SQL snippets.</p>'
         f'<p>Results are pass or fail. Retakes: 14 days after a first failed attempt, 60 days after a second and 365 days after a third, with up to four attempts in two years. See the {a(PMLE_PAGE, "official certification page")}.</p>'),
        ('Exam sections covered',
         skills_table([
             ['Architecting low-code AI solutions', '~13%', '6', 'BigQuery ML, Agent Platform AutoML, industry APIs such as Document AI, and optimizing Gemini apps'],
             ['Collaborating within and across teams to manage data and models', '~16%', '8', 'Preprocessing tools, Feature Store, PII protection, Colab Enterprise and Workbench, Model Garden, experiments, lineage and LLM-as-a-judge'],
             ['Scaling prototypes into ML models', '~21%', '11', 'Model and product choice, interpretability, training data, custom training, troubleshooting, hyperparameter tuning, fine-tuning and hardware'],
             ['Serving and scaling models', '~20%', '10', 'Batch and online prediction, custom containers, Model Registry, traffic splits, Feature Store serving, private endpoints, edge, autoscaling and Cloud Run'],
             ['Automating and orchestrating ML pipelines', '~18%', '9', 'Agent Platform Pipelines, Managed Service for Apache Airflow, Ray, data and model validation, training-serving consistency, retraining and Cloud Build'],
             ['Monitoring AI solutions', '~13%', '6', 'Model Armor, bias monitoring, feature attributions, Model Monitoring, skew and drift, and gen AI evaluation'],
         ], 'Section')
         + f'<p>See the {a(PMLE_GUIDE, "official exam guide (PDF, June 2026)")} for every topic.</p>'),
        ('Simulator features', sim_features(50, 120, 'multiple choice and multiple select (choose two)', 'Product names from the June 2026 exam guide (Gemini Enterprise Agent Platform).')),
        ('Who this Professional ML Engineer simulator is for',
         ul(['ML engineers and data scientists who build and deploy models on Google Cloud.', 'Engineers moving from Vertex AI-era study material to the new exam.', 'MLOps and platform engineers supporting AI teams.', 'Professionals with Google Cloud experience aiming for a professional-level AI certification.'])),
        ('How the simulator helps you prepare', prep(50, 120, 'scaling and serving models, which together are about 40% of the exam')),
        ('How to get access after purchase', ACCESS_STEPS('Google Professional ML Engineer')),
        ('Official Google Cloud resources and related Team Academy programmes',
         ul([f'Google Cloud: {a(PMLE_PAGE, "Professional Machine Learning Engineer certification page")} · {a(PMLE_GUIDE, "exam guide (PDF, June 2026)")}',
             f'Team Academy: {a(f"{STORE}/products/data-science-and-machine-learning-dev-ops", "Certified Data Scientist – Machine Learning")} · {TA_AI}',
             f'More simulators: {R_GAIL} · {R_AI300} · {R_AIF}'])),
    ],
    notice=NOTICE_GOOGLE,
    faqs=[
        ('How many questions are on the Professional ML Engineer exam, and how long is it?', 'The exam has 50 to 60 multiple-choice and multiple-select questions in 2 hours. The simulator has 50 questions in 120 minutes.'),
        ('What changed in the June 2026 exam guide?', 'The exam now uses Gemini Enterprise Agent Platform (previously Vertex AI) product names, reflects updates to Google Cloud data and analytics products, and prioritizes Google Cloud native solutions.'),
        ('Does the exam test coding?', 'Not directly. Minimum Python and SQL skills are enough to read the code snippets that appear in some questions.'),
        ('What is the retake policy?', 'You can retake 14 days after a first failed attempt, 60 days after a second and 365 days after a third, with up to four attempts in two years.'),
        ('Can I take a break during the exam?', 'Breaks are not allowed on online-proctored exams.'),
        ('Are these real Google Cloud exam questions?', 'No. All questions are original practice questions written by Team Academy from the official exam guide.'),
        ('How do I access the simulator after I buy it?', 'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The simulator appears on your dashboard within a minute.'),
    ],
)


# ---------------- Data Analytics & BI (vendor-neutral): CompTIA Data+ (DA0-002)
RELATED += [a(f'{STORE}/products/comptia-data-plus-exam-simulator', 'CompTIA Data+ Exam Simulator')]
R_DATAPLUS = RELATED[23]
DATAPLUS_PAGE = 'https://www.comptia.org/en-us/certifications/data/'
COMPTIA_CE = 'https://www.comptia.org/en-us/resources/test-policies/continuing-education-policies/certification-renewal-policy/'
NOTICE_COMPTIA = ('CompTIA® and CompTIA Data+ are trademarks or registered trademarks of CompTIA, Inc. All questions in Team Academy exam simulators are original practice questions '
                  'written by Team Academy from the published exam objectives; none are taken from a CompTIA exam. Team Academy simulators are independent practice products, not official CompTIA exams or CertMaster products.')
DATAPLUS = dict(
    key='comptia-data-plus', short='CompTIA Data+', handle='comptia-data-plus-exam-simulator', sku='DA0-002-SIM', title='CompTIA Data+ Exam Simulator',
    seo_title='CompTIA Data+ (DA0-002) Exam Simulator | Team Academy',
    seo_desc='Practise for the CompTIA Data+ (DA0-002) exam: 90 original questions in 90 minutes on all five domains, with SQL and drag-and-drop tasks. 90-day access.',
    alt='CompTIA Data+ Exam Simulator by Team Academy: 90 questions, 90 minutes',
    intro=[
        'The <b>CompTIA Data+ Exam Simulator</b> by Team Academy is a full-length, timed practice exam for <b>CompTIA Data+ (V2), exam DA0-002</b>, the vendor-neutral, early-career data analytics certification. '
        'You answer <b>90 original questions in 90 minutes</b>, the most the real exam can include, weighted by its five domains.',
        'Questions cover data concepts and environments, acquisition and preparation, statistical analysis, visualization and reporting, and data governance. '
        'They include drag-and-drop, matching, ordering and drop-down tasks like performance-based questions, and short SQL queries. Every question has an explanation. Access lasts <b>90 days</b>.',
    ],
    glance_title='CompTIA Data+ Exam Simulator at a glance: how it compares with the real DA0-002 exam',
    glance=[
        ['Questions', 'Up to 90 multiple-choice and performance-based questions', '90 original questions'],
        ['Time', '90 minutes', '90 minutes, with a countdown clock'],
        ['Domains', 'Data concepts and environments 20% · Data acquisition and preparation 22% · Data analysis 24% · Visualization and reporting 20% · Data governance 14%', 'Same weighting: 18 · 20 · 21 · 18 · 13 questions'],
        ['Question types', 'Multiple choice (single and multiple response) and performance-based', 'Multiple choice, multiple response, drag and drop, matching, ordering and drop-down'],
        ['Where', 'Pearson VUE', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the CompTIA Data+ certification',
         '<p>CompTIA Data+ shows that you can turn raw data into insight: find and prepare data, apply basic statistics, build clear visuals and reports, and follow data governance rules. '
         'It is vendor-neutral, so the skills apply to any database, BI tool or analytics platform. Version 2 (DA0-002) launched on 14 October 2025, and CompTIA recommends 18–24 months of experience in a data analyst or similar role.</p>'
         f'<p>CompTIA reports a scaled score from 100 to 900, and 675 or more passes. You can retake straight after a first failed attempt, then wait 14 days before any later attempt. '
         f'The certification is valid for three years and is renewed through CompTIA\'s {a(COMPTIA_CE, "Continuing Education program")}. See the {a(DATAPLUS_PAGE, "official CompTIA Data+ page")}.</p>'),
        ('CompTIA Data+ (DA0-002) domains covered',
         skills_table([
             ['Data concepts and environments', '20%', '18', 'Database types, data structures, file formats and data types, data sources such as APIs and logs, cloud and on-premises infrastructure, containers, tools and AI concepts'],
             ['Data acquisition and preparation', '22%', '20', 'ETL and ELT, SQL joins, grouping and filters, APIs, exploring missing values, duplicates, redundancy and outliers, and cleansing, merging, parsing and formatting'],
             ['Data analysis', '24%', '21', 'Descriptive statistics, correlation, hypothesis tests, regression, confidence intervals, communicating results to different audiences and troubleshooting analysis errors'],
             ['Visualization and reporting', '20%', '18', 'Choosing charts and maps, design and accessibility, dashboards and summaries, filters and drill-down, and validating report accuracy'],
             ['Data governance', '14%', '13', 'Documentation, versioning and lineage, retention, audits and regulations, access control, encryption and masking, and data quality profiling and monitoring'],
         ], 'Domain')
         + f'<p>See the {a(DATAPLUS_PAGE, "official CompTIA Data+ page")} for the exam objectives.</p>'),
        ('Simulator features', sim_features(90, 90, 'multiple choice, multiple response (choose two), drag and drop, matching, ordering and drop-down', 'Short SQL queries to read and interpret, as data analysts do every day.')),
        ('Who this CompTIA Data+ simulator is for',
         ul(['Junior and aspiring data analysts.', 'Business, finance and operations staff who work with reports and spreadsheets.', 'Power BI and Excel users who want a vendor-neutral credential.', 'IT professionals moving into data and analytics roles.'])),
        ('How the simulator helps you prepare', prep(90, 90, 'data analysis and data preparation, which together make up nearly half of the exam')),
        ('How to get access after purchase', ACCESS_STEPS('CompTIA Data+')),
        ('Official CompTIA resources and related Team Academy programmes',
         ul([f'CompTIA: {a(DATAPLUS_PAGE, "CompTIA Data+ certification page")} · {a(COMPTIA_CE, "certification renewal policy")}',
             f'Team Academy: {a(f"{STORE}/products/power-bi-training-course", "Microsoft Power BI – Data & Business Analytics training")} · {TA_AI}',
             f'More simulators: {R_PL300} · {R_DP900} · {R_DP600}'])),
    ],
    notice=NOTICE_COMPTIA,
    faqs=[
        ('How many questions are on the CompTIA Data+ exam, and how long is it?',
         'The DA0-002 exam has a maximum of 90 multiple-choice and performance-based questions in 90 minutes. The simulator has 90 questions in 90 minutes.'),
        ('What is the passing score for CompTIA Data+?', 'CompTIA uses a scaled score from 100 to 900; 675 or more passes.'),
        ('What are the CompTIA Data+ (DA0-002) domains?',
         'Data concepts and environments (20%), Data acquisition and preparation (22%), Data analysis (24%), Visualization and reporting (20%) and Data governance (14%).'),
        ('Is CompTIA Data+ tied to one tool, such as Power BI or Tableau?',
         'No. Data+ is vendor-neutral. It tests data skills that apply to any database, BI tool or analytics platform.'),
        ('How long is the certification valid?', 'Three years. You can renew it through the CompTIA Continuing Education program.'),
        ('Are these real CompTIA exam questions?', 'No. All questions are original practice questions written by Team Academy from the published DA0-002 objectives.'),
        ('How do I access the simulator after I buy it?',
         'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The CompTIA Data+ Exam Simulator appears on your dashboard within a minute.'),
    ],
)


# ---------------- Cloud Computing: AWS Certified Cloud Practitioner (CLF-C02)
RELATED += [a(f'{STORE}/products/aws-cloud-practitioner-clf-c02-exam-simulator', 'AWS Cloud Practitioner (CLF-C02) Exam Simulator')]
R_CLF = RELATED[24]
CLF_PAGE = 'https://aws.amazon.com/certification/certified-cloud-practitioner/'
NOTICE_AWS_CLF = ('AWS, Amazon EC2, Amazon S3 and related marks are trademarks of Amazon.com, Inc. or its affiliates. All questions in Team Academy exam simulators are original practice '
                  'questions written by Team Academy from the official exam guide; none are taken from an AWS exam. Team Academy simulators are independent practice products, not official AWS exams.')
CLF = dict(
    key='aws-clf-c02', short='CLF-C02', handle='aws-cloud-practitioner-clf-c02-exam-simulator', sku='CLF-C02-SIM', title='AWS Cloud Practitioner (CLF-C02) Exam Simulator',
    seo_title='AWS Cloud Practitioner (CLF-C02) Simulator | Team Academy',
    seo_desc='Practise for the AWS Certified Cloud Practitioner (CLF-C02) exam: 65 original questions in 90 minutes across all four domains. 90-day online access.',
    alt='AWS Cloud Practitioner (CLF-C02) Exam Simulator by Team Academy: 65 questions, 90 minutes',
    intro=[
        'The <b>AWS Cloud Practitioner (CLF-C02) Exam Simulator</b> by Team Academy is a full-length, timed practice exam for the <b>AWS Certified Cloud Practitioner</b> certification. '
        'You answer <b>65 original multiple-choice and multiple-response questions in 90 minutes</b>, as in the real exam, weighted by the four official content domains.',
        'Questions cover cloud benefits and economics, the Well-Architected Framework, migration, the shared responsibility model, IAM and security services, global infrastructure, '
        'compute, storage, databases, networking, and pricing, billing and support. Every question has an explanation, and your score report shows each domain. Access lasts <b>90 days</b>.',
    ],
    glance_title='AWS Cloud Practitioner Exam Simulator at a glance: how it compares with the real CLF-C02 exam',
    glance=[
        ['Questions', '65 questions: 50 scored and 15 unscored', '65 original questions, all scored'],
        ['Time', '90 minutes', '90 minutes, with a countdown clock'],
        ['Domains', 'Cloud Concepts 24% · Security and Compliance 30% · Cloud Technology and Services 34% · Billing, Pricing, and Support 12%', 'Same weighting: 16 · 19 · 22 · 8 questions'],
        ['Question types', 'Multiple choice and multiple response', 'Multiple choice and multiple response'],
        ['Where', 'Pearson VUE test centre or online proctored', 'Online in your browser, in English, for 90 days'],
    ],
    sections=[
        ('About the AWS Certified Cloud Practitioner certification',
         '<p>AWS Certified Cloud Practitioner (CLF-C02) validates a foundational, high-level understanding of the AWS Cloud, its services and its terminology. '
         'It suits people in technical and non-technical roles, with up to six months of AWS exposure, and is a common first step before associate-level AWS certifications.</p>'
         f'<p>AWS reports a scaled score from 100 to 1,000, and 700 or more passes. The exam is compensatory, so you need to pass overall, not each domain. After a failed attempt you wait 14 days before retaking. '
         f'The certification is valid for three years. See the {a(CLF_PAGE, "official AWS Cloud Practitioner page")}.</p>'
         '<p>AWS is replacing its Developer, Business and Enterprise On-Ramp Support plans on 1 January 2027. Questions about Support plans here use only facts that hold before and after the change.</p>'),
        ('CLF-C02 content domains covered',
         skills_table([
             ['Cloud Concepts', '24%', '16', 'Benefits of the AWS Cloud, the Well-Architected Framework, the AWS Cloud Adoption Framework, migration strategies and cloud economics'],
             ['Security and Compliance', '30%', '19', 'The shared responsibility model, compliance and audit services, IAM and the root user, MFA, IAM Identity Center, security groups, network ACLs, AWS WAF and AWS Shield'],
             ['Cloud Technology and Services', '34%', '22', 'Access methods and infrastructure as code, Regions, Availability Zones and edge locations, compute, containers and serverless, databases, networking, storage, and analytics'],
             ['Billing, Pricing, and Support', '12%', '8', 'Pricing models, data transfer charges, AWS Budgets, Cost Explorer, the Pricing Calculator, AWS Organizations, cost allocation tags, Support plans and Trusted Advisor'],
         ], 'Domain')
         + f'<p>See the exam guide linked from the {a(CLF_PAGE, "official AWS Cloud Practitioner page")} for every task statement and the in-scope services.</p>'),
        ('Simulator features', sim_features(65, 90, 'multiple choice and multiple response (choose two or three)')),
        ('Who this AWS Cloud Practitioner simulator is for',
         ul(['Sales, marketing, project and finance professionals who work with cloud teams.', 'IT professionals starting with AWS.', 'Students and career changers moving into cloud roles.', 'Anyone preparing for associate-level AWS certifications.'])),
        ('How the simulator helps you prepare', prep(65, 90, 'Cloud Technology and Services and Security and Compliance, which together make up nearly two-thirds of the exam')),
        ('How to get access after purchase', ACCESS_STEPS('AWS Cloud Practitioner (CLF-C02)')),
        ('Official AWS resources and related Team Academy simulators',
         ul([f'AWS: {a(CLF_PAGE, "AWS Certified Cloud Practitioner page and exam guide")}',
             f'Team Academy: {a(ALL_SIMS, "all Team Academy exam simulators")}',
             f'More simulators: {R_AIF} · {R_DP900} · {R_AI901}'])),
    ],
    notice=NOTICE_AWS_CLF,
    faqs=[
        ('How many questions are on the AWS Cloud Practitioner exam, and how long is it?',
         'The CLF-C02 exam has 65 questions (50 scored and 15 unscored) in 90 minutes. The simulator uses the same number of questions and time, and every question is scored.'),
        ('What is the passing score for CLF-C02?', 'AWS uses a scaled score from 100 to 1,000; 700 or more passes.'),
        ('What question types are on the exam?', 'Multiple choice (one correct answer) and multiple response (two or more correct answers). Unanswered questions count as wrong, and there is no penalty for guessing.'),
        ('What are the CLF-C02 domains?', 'Cloud Concepts (24%), Security and Compliance (30%), Cloud Technology and Services (34%) and Billing, Pricing, and Support (12%).'),
        ('Do I need technical experience for this certification?', 'No. It is designed for people with up to six months of AWS exposure, including people from non-IT backgrounds.'),
        ('Are these real AWS exam questions?', 'No. All questions are original practice questions written by Team Academy from the official exam guide.'),
        ('How do I access the simulator after I buy it?', 'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The simulator appears on your dashboard within a minute.'),
    ],
)


# ---------------- Generic page builder for the remaining domains
def gen_page(key, short, handle, sku, title, seo_title, seo_desc, alt, intro, glance, about_title, about, rows, rows_note, types, extra, who_title, who,
             focus, n_q, mins, access_name, resources_title, resources, notice, faqs, label='Domain'):
    return dict(key=key, short=short, handle=handle, sku=sku, title=title, seo_title=seo_title, seo_desc=seo_desc, alt=alt, intro=intro,
                glance_title=f'{title} at a glance: how it compares with the real {short} exam', glance=glance,
                sections=[(about_title, about), (f'{short} {"domains" if label == "Domain" else label.lower() + "s"} covered', skills_table(rows, label) + rows_note),
                          ('Simulator features', sim_features(n_q, mins, types, extra)), (who_title, ul(who)),
                          ('How the simulator helps you prepare', prep(n_q, mins, focus)), ('How to get access after purchase', ACCESS_STEPS(access_name)),
                          (resources_title, ul(resources))],
                notice=notice, faqs=faqs)


ACCESS_FAQ2 = lambda s: ('How do I access the simulator after I buy it?', f'Complete checkout with the email you will sign in with, then sign in or register at the Team Academy Exam Centre with that email. The {s} appears on your dashboard within a minute.')
WHERE_TA = 'Online in your browser, in English, for 90 days'

# ---------------- IT Service Management: ITIL 4 Foundation
RELATED += [a(f'{STORE}/products/itil-4-foundation-exam-simulator', 'ITIL 4 Foundation Exam Simulator')]
R_ITIL4 = RELATED[25]
PC_ITIL4 = 'https://www.peoplecert.org/browse-certifications/it-governance-and-service-management/ITIL-1/itil-4-foundation-2565'
ITIL4 = gen_page(
    'itil-4-foundation', 'ITIL 4 Foundation', 'itil-4-foundation-exam-simulator', 'ITIL4-SIM', 'ITIL 4 Foundation Exam Simulator',
    'ITIL 4 Foundation Mock Exam – 40 Questions | Team Academy',
    'Practise for the ITIL 4 Foundation exam: 40 original questions in 60 minutes, weighted like the PeopleCert syllabus, with explanations. 90-day access.',
    'ITIL 4 Foundation Exam Simulator by Team Academy: 40 questions, 60 minutes',
    ['The <b>ITIL® 4 Foundation Exam Simulator</b> by Team Academy is a full-length, timed practice exam for the <b>ITIL® 4 Foundation</b> certification from PeopleCert. '
     'You answer <b>40 original multiple-choice questions in 60 minutes</b>, as in the real exam, weighted like the official syllabus.',
     'Questions cover the key concepts of service management, the seven guiding principles, the four dimensions, the service value system and value chain, '
     'the purpose of 15 ITIL practices and seven practices in detail. Every question has an explanation, and the pass mark is the official 65%. Access lasts <b>90 days</b>.'],
    [['Questions', '40 multiple-choice questions, closed book', '40 original multiple-choice questions'],
     ['Time', '60 minutes', '60 minutes, with a countdown clock'],
     ['Pass mark', '65% (26 of 40)', '65%'],
     ['Syllabus weighting', 'Key concepts 5 · Guiding principles 6 · Four dimensions 2 · Service value system 1 · Value chain 2 · Purpose of 15 practices 7 · Seven practices in detail 17', 'Same weighting'],
     ['Where', 'Proctored exam booked through PeopleCert or a partner', WHERE_TA]],
    'About the ITIL® 4 Foundation certification',
    '<p>ITIL 4 Foundation introduces the ITIL framework for managing IT-enabled services: how organizations co-create value with customers, and the practices they use to do it. '
    'PeopleCert has launched ITIL Foundation (Version 5) and plans to sunset ITIL 4 modules on 31 December 2027, so ITIL 4 Foundation remains a valid choice for candidates who are already studying it.</p>'
    f'<p>The exam is closed book, and 65% passes. See the {a(PC_ITIL4, "official PeopleCert ITIL 4 Foundation page")} for booking, languages and retake options.</p>',
    [['Key concepts of service management', '12.5%', '5', 'Service, utility, warranty, customer, user, sponsor, outputs and outcomes, costs and risks, and service relationships'],
     ['The ITIL guiding principles', '15%', '6', 'Focus on value, start where you are, progress iteratively, collaborate, think holistically, keep it simple, and optimize and automate'],
     ['The four dimensions of service management', '5%', '2', 'Organizations and people, information and technology, partners and suppliers, and value streams and processes'],
     ['The ITIL service value system', '2.5%', '1', 'Opportunity and demand, guiding principles, governance, the value chain, practices and continual improvement'],
     ['The service value chain', '5%', '2', 'Plan, improve, engage, design and transition, obtain/build, and deliver and support'],
     ['Purpose and key terms of 15 practices', '17.5%', '7', 'Information security, relationship, supplier, IT asset, monitoring and event, release, configuration and deployment management, and their key terms'],
     ['Seven practices in detail', '42.5%', '17', 'Continual improvement, change enablement, incident management, problem management, service request management, service desk and service level management']],
    f'<p>See the {a(PC_ITIL4, "official PeopleCert ITIL 4 Foundation page")} for the syllabus.</p>',
    'multiple choice, including questions that ask you to choose the correct combination of numbered statements', None,
    'Who this ITIL 4 Foundation simulator is for',
    ['IT support, service desk and operations staff.', 'Project managers and business analysts who work with IT services.', 'Managers adopting ITIL in their teams.', 'Candidates already studying ITIL 4 who want to certify before it is replaced by Version 5.'],
    'the seven practices in detail, which carry 17 of the 40 questions', 40, 60, 'ITIL 4 Foundation',
    'Official PeopleCert resources and related Team Academy simulators',
    [f'PeopleCert: {a(PC_ITIL4, "ITIL 4 Foundation certification page")}', f'More simulators: {RELATED[3]} · {R_CLF} · {RELATED[0]}'],
    ('ITIL® is a registered trademark of the PeopleCert group. All questions in Team Academy exam simulators are original practice questions written by Team Academy from the published syllabus; '
     'none are taken from a PeopleCert exam. Team Academy simulators are independent practice products, not official PeopleCert exams.'),
    [('How many questions are on the ITIL 4 Foundation exam, and how long is it?', 'The exam has 40 multiple-choice questions in 60 minutes. The simulator uses the same format.'),
     ('What is the pass mark?', '65%, which is 26 correct answers out of 40.'),
     ('Is the exam open book?', 'No. The ITIL 4 Foundation exam is closed book.'),
     ('Should I take ITIL 4 or ITIL Version 5?', 'PeopleCert launched ITIL Foundation (Version 5) in 2026 and plans to sunset ITIL 4 modules on 31 December 2027. If you have already studied ITIL 4, you can still take ITIL 4 Foundation; new learners may prefer Version 5.'),
     ('Are these real ITIL exam questions?', 'No. All questions are original practice questions written by Team Academy from the published syllabus.'),
     ACCESS_FAQ2('ITIL 4 Foundation Exam Simulator')])


# ---------------- Cybersecurity & IT: Security+ V8, Security+ V7, CEH v13, CCNA v2.0, CISSP
RELATED += [a(f'{STORE}/products/comptia-security-v8-sy0-801-exam-simulator', 'CompTIA Security+ V8 (SY0-801) Exam Simulator'),
            a(f'{STORE}/products/comptia-security-v7-sy0-701-exam-simulator', 'CompTIA Security+ V7 (SY0-701) Exam Simulator'),
            a(f'{STORE}/products/ceh-v13-exam-simulator', 'CEH v13 Exam Simulator'),
            a(f'{STORE}/products/ccna-200-301-v2-0-exam-simulator', 'CCNA 200-301 v2.0 Exam Simulator'),
            a(f'{STORE}/products/cissp-exam-simulator', 'CISSP Exam Simulator')]
R_SEC8, R_SEC7, R_CEH, R_CCNA, R_CISSP = RELATED[26:31]
SEC_PAGE = 'https://www.comptia.org/en-us/certifications/security/'
SEC8_PAGE = 'https://www.comptia.org/en-us/certifications/security/v8/'
SEC7_PAGE = 'https://www.comptia.org/en-us/certifications/security/v7/'
CEH_PAGE = 'https://www.eccouncil.org/train-certify/certified-ethical-hacker-ceh/'
CEH_BP = 'https://cert.eccouncil.org/wp-content/uploads/2024/04/CEH-Exam-Blueprint-v5.pdf'
CCNA_PAGE = 'https://www.cisco.com/site/us/en/learn/training-certifications/exams/ccna.html'
CCNA_TOPICS = 'https://learningnetwork.cisco.com/s/ccna-exam-topics'
CISSP_PAGE = 'https://www.isc2.org/certifications/cissp'
CISSP_OUTLINE = 'https://www.isc2.org/certifications/cissp/cissp-certification-exam-outline'
NOTICE_SEC = ('CompTIA® and CompTIA Security+ are trademarks or registered trademarks of CompTIA, Inc. All questions in Team Academy exam simulators are original practice questions '
              'written by Team Academy from the published exam objectives; none are taken from a CompTIA exam. Team Academy simulators are independent practice products, not official CompTIA exams or CertMaster products.')
SEC_TYPES = 'multiple choice, multiple response (choose two), drag and drop, matching, ordering and drop-down'


def sec_rows(v8):
    return [['General Security Concepts', '16%' if v8 else '12%', '14' if v8 else '11', 'Control types, CIA, Zero Trust, change management and cryptography, including PKI, hashing and salting'],
            ['Threats, Vulnerabilities, and ' + ('Attacks' if v8 else 'Mitigations'), '24%' if v8 else '22%', '22' if v8 else '20',
             'Threat actors and vectors, vulnerability types, indicators of attack, social engineering' + (', and AI threats such as prompt injection and data poisoning' if v8 else ', and mitigation techniques')],
            ['Security Architecture', '19%' if v8 else '18%', '17' if v8 else '16', 'Cloud and on-premises models, secure network design, data protection, resilience and recovery'],
            ['Security Operations', '27%' if v8 else '28%', '24' if v8 else '25', 'Hardening, monitoring, SIEM, vulnerability management, identity and access, automation and incident response'],
            ['Security Program Management and Oversight', '14%' if v8 else '20%', '13' if v8 else '18', 'Governance documents, risk management, third-party risk, compliance, audits and awareness']]


SEC8 = gen_page(
    'comptia-security-plus-sy0-801', 'Security+ V8', 'comptia-security-v8-sy0-801-exam-simulator', 'SY0-801-SIM', 'CompTIA Security+ V8 (SY0-801) Exam Simulator',
    'CompTIA Security+ V8 (SY0-801) Simulator | Team Academy',
    'Practise for CompTIA Security+ V8 (SY0-801): 90 original questions in 90 minutes, with the new AI threats objective and performance-based tasks.',
    'CompTIA Security+ V8 (SY0-801) Exam Simulator by Team Academy: 90 questions, 90 minutes',
    ['The <b>CompTIA Security+ V8 (SY0-801) Exam Simulator</b> by Team Academy is a full-length, timed practice exam for the newest version of CompTIA Security+, launched on 17 November 2026. '
     'You answer <b>90 original questions in 90 minutes</b>, the most the real exam can include, weighted by its five domains.',
     'Questions cover security concepts, threats and attacks, including the new AI threats objective, security architecture, security operations, and program management. '
     'They include drag-and-drop, matching, ordering and drop-down tasks like performance-based questions. Every question has an explanation. Access lasts <b>90 days</b>.'],
    [['Questions', 'Up to 90 multiple-choice and performance-based questions', '90 original questions'], ['Time', '90 minutes', '90 minutes, with a countdown clock'],
     ['Domains', 'General Security Concepts 16% · Threats, Vulnerabilities, and Attacks 24% · Security Architecture 19% · Security Operations 27% · Program Management and Oversight 14%', '14 · 22 · 17 · 24 · 13 questions'],
     ['Passing score', '750 on a scale of 100 to 900', 'Explanations and a domain score report'], ['Where', 'Pearson VUE test centre or online', WHERE_TA]],
    'About the CompTIA Security+ V8 certification',
    '<p>CompTIA Security+ validates the core skills for a first security role. Version 8 (SY0-801) adds an objective on AI threats and vulnerabilities and expands Zero Trust, cloud security and automation. '
    'The previous version, SY0-701, stays available until 11 June 2027 in English.</p>'
    f'<p>CompTIA reports a scaled score from 100 to 900, and 750 or more passes. You can retake straight after a first failed attempt, then wait 14 days before any later attempt. '
    f'The certification is valid for three years and is renewed through CompTIA\'s Continuing Education program. See the {a(SEC8_PAGE, "official Security+ V8 page")}.</p>',
    sec_rows(True), f'<p>See the {a(SEC8_PAGE, "official Security+ V8 page")} for the full exam objectives.</p>',
    SEC_TYPES, None, 'Who this Security+ V8 simulator is for',
    ['IT support and network staff moving into security.', 'Junior security analysts and SOC staff.', 'Candidates starting Security+ now, who will test on the newest version.', 'Professionals who need a recognized baseline security credential.'],
    'Security Operations and Threats, Vulnerabilities, and Attacks, which together make up just over half of the exam', 90, 90, 'Security+ V8',
    'Official CompTIA resources and related Team Academy simulators',
    [f'CompTIA: {a(SEC8_PAGE, "Security+ V8 certification page")} · {a(SEC_PAGE, "Security+ overview (V7 and V8)")}', f'More simulators: {R_SEC7} · {R_CEH} · {R_CISSP}'],
    NOTICE_SEC,
    [('How many questions are on Security+ V8, and how long is it?', 'SY0-801 has a maximum of 90 multiple-choice and performance-based questions in 90 minutes. The simulator has 90 questions in 90 minutes.'),
     ('What is the passing score for Security+?', '750 on a scale of 100 to 900.'),
     ('What is new in Security+ V8?', 'V8 adds an objective on AI threats and vulnerabilities, such as prompt injection, data poisoning and hallucinations, and updates content on Zero Trust, cloud, automation and risk management.'),
     ('Should I take Security+ V7 or V8?', 'Both lead to the same certification. V7 (SY0-701) is available in English until 11 June 2027. If you are starting now, V8 is CompTIA\'s current version.'),
     ('Are these real CompTIA exam questions?', 'No. All questions are original practice questions written by Team Academy from the published exam objectives.'),
     ACCESS_FAQ2('CompTIA Security+ V8 Exam Simulator')])

SEC7 = gen_page(
    'comptia-security-plus-sy0-701', 'Security+ V7', 'comptia-security-v7-sy0-701-exam-simulator', 'SY0-701-SIM', 'CompTIA Security+ V7 (SY0-701) Exam Simulator',
    'CompTIA Security+ V7 (SY0-701) Simulator | Team Academy',
    'Practise for CompTIA Security+ V7 (SY0-701) before it retires: 90 original questions in 90 minutes across all five domains. 90-day access.',
    'CompTIA Security+ V7 (SY0-701) Exam Simulator by Team Academy: 90 questions, 90 minutes',
    ['The <b>CompTIA Security+ V7 (SY0-701) Exam Simulator</b> by Team Academy is a full-length, timed practice exam for candidates who will test on SY0-701 before it retires. '
     'You answer <b>90 original questions in 90 minutes</b>, weighted by the five SY0-701 domains.',
     'Questions cover security concepts, threats, vulnerabilities and mitigations, security architecture, security operations, and program management and oversight, '
     'with drag-and-drop, matching, ordering and drop-down tasks like performance-based questions. Every question has an explanation. Access lasts <b>90 days</b>.'],
    [['Questions', 'Up to 90 multiple-choice and performance-based questions', '90 original questions'], ['Time', '90 minutes', '90 minutes, with a countdown clock'],
     ['Domains', 'General Security Concepts 12% · Threats, Vulnerabilities, and Mitigations 22% · Security Architecture 18% · Security Operations 28% · Program Management and Oversight 20%', '11 · 20 · 16 · 25 · 18 questions'],
     ['Passing score', '750 on a scale of 100 to 900', 'Explanations and a domain score report'], ['Where', 'Pearson VUE test centre or online', WHERE_TA]],
    'About the CompTIA Security+ V7 exam',
    '<p>SY0-701 is the version of CompTIA Security+ launched in November 2023. It retires on 11 June 2027 in English and 13 August 2027 for translated versions, and both versions lead to the same certification.</p>'
    f'<p>CompTIA reports a scaled score from 100 to 900, and 750 or more passes. You can retake straight after a first failed attempt, then wait 14 days before any later attempt. See the {a(SEC7_PAGE, "official Security+ V7 page")}.</p>',
    sec_rows(False), f'<p>See the {a(SEC7_PAGE, "official Security+ V7 page")} for the full exam objectives.</p>',
    SEC_TYPES, None, 'Who this Security+ V7 simulator is for',
    ['Candidates who studied SY0-701 material and plan to test before June 2027.', 'IT support and network staff moving into security.', 'Junior security analysts and SOC staff.', 'Employers whose training was built on SY0-701.'],
    'Security Operations, the largest domain at 28%', 90, 90, 'Security+ V7',
    'Official CompTIA resources and related Team Academy simulators',
    [f'CompTIA: {a(SEC7_PAGE, "Security+ V7 certification page")} · {a(SEC_PAGE, "Security+ overview (V7 and V8)")}', f'More simulators: {R_SEC8} · {R_CEH} · {R_CCNA}'],
    NOTICE_SEC,
    [('When does Security+ SY0-701 retire?', '11 June 2027 for the English exam and 13 August 2027 for translated versions.'),
     ('How many questions are on SY0-701, and how long is it?', 'A maximum of 90 multiple-choice and performance-based questions in 90 minutes. The simulator has 90 questions in 90 minutes.'),
     ('What is the passing score?', '750 on a scale of 100 to 900.'),
     ('Is the V7 simulator different from the V8 simulator?', 'Yes. It follows the SY0-701 domains and weights and leaves out V8-only content, such as the AI threats objective. Because the two versions overlap heavily, many questions are shared between the two simulators.'),
     ('Are these real CompTIA exam questions?', 'No. All questions are original practice questions written by Team Academy from the published exam objectives.'),
     ACCESS_FAQ2('CompTIA Security+ V7 Exam Simulator')])

CEH = gen_page(
    'ceh-v13', 'CEH v13', 'ceh-v13-exam-simulator', 'CEH-SIM', 'CEH v13 Exam Simulator',
    'CEH v13 Exam Simulator – 125 Questions | Team Academy',
    'Practise for the CEH v13 (312-50) exam: 125 original questions in 4 hours, with the same question counts per area as Blueprint v5.0. 90-day access.',
    'CEH v13 Exam Simulator by Team Academy: 125 questions, 4 hours',
    ['The <b>CEH v13 Exam Simulator</b> by Team Academy is a full-length, timed practice exam for the <b>Certified Ethical Hacker (CEH) v13</b> knowledge exam, 312-50. '
     'You answer <b>125 original multiple-choice questions in 4 hours</b>, as in the real exam, with the same number of questions per area as EC-Council\'s Exam Blueprint v5.0.',
     'Questions cover reconnaissance, scanning and enumeration, system hacking and malware, sniffing, social engineering, DoS and session hijacking, IDS and firewall evasion, '
     'web servers and applications, SQL injection, wireless, mobile, IoT and OT, cloud and cryptography. Every question has an explanation. Access lasts <b>90 days</b>.'],
    [['Questions', '125 multiple-choice questions', '125 original questions'], ['Time', '4 hours', '4 hours, with a countdown clock'],
     ['Blueprint', 'Nine domains from Exam Blueprint v5.0', 'Same question count per area as the blueprint'],
     ['Passing score', 'Set per exam form, between 60% and 85%', 'Explanations and a domain score report'], ['Where', 'ECC Exam Centre (including remote proctoring) or Pearson VUE', WHERE_TA]],
    'About the CEH v13 certification',
    '<p>The Certified Ethical Hacker credential from EC-Council shows that you understand how attackers work and how to test systems legally, with permission. '
    'CEH v13 integrates AI into the ethical hacking phases. The optional CEH Practical exam, with 20 challenges in 6 hours, leads to CEH Master.</p>'
    f'<p>The pass mark varies by exam form, from 60% to 85%. Candidates qualify through official training or EC-Council\'s eligibility process. See the {a(CEH_PAGE, "official CEH page")} and the {a(CEH_BP, "Exam Blueprint v5.0 (PDF)")}.</p>',
    [['Information Security and Ethical Hacking Overview', '6%', '7', 'Ethical hacking concepts, methodologies, controls, laws and standards'],
     ['Reconnaissance Techniques', '17%', '21', 'Footprinting, scanning networks and enumeration'],
     ['System Hacking Phases and Attack Techniques', '15%', '19', 'Vulnerability analysis, system hacking and malware threats'],
     ['Network and Perimeter Hacking', '24%', '30', 'Sniffing, social engineering, denial of service, session hijacking, and evading IDS, firewalls and honeypots'],
     ['Web Application Hacking', '14%', '18', 'Hacking web servers and applications, and SQL injection'],
     ['Wireless Network Hacking', '5%', '6', 'Wireless encryption, threats, tools and Bluetooth attacks'],
     ['Mobile Platform, IoT, and OT Hacking', '10%', '12', 'Android and iOS attacks, mobile device management, and IoT and OT attacks'],
     ['Cloud Computing', '5%', '6', 'Cloud concepts, containers, serverless computing and cloud threats'],
     ['Cryptography', '5%', '6', 'Encryption algorithms, PKI, email and disk encryption, and cryptanalysis']],
    f'<p>See the {a(CEH_BP, "official CEH Exam Blueprint v5.0 (PDF)")} for every sub-domain.</p>',
    'multiple choice', 'Questions use the tools and terms in the official blueprint, for authorized testing only.',
    'Who this CEH v13 simulator is for',
    ['Security analysts and penetration testers.', 'Network and system administrators who defend against attacks.', 'SOC staff who need to understand attacker techniques.', 'Candidates preparing for the CEH knowledge exam after training.'],
    'network and perimeter hacking, the largest domain at 30 questions', 125, 240, 'CEH v13',
    'Official EC-Council resources and related Team Academy simulators',
    [f'EC-Council: {a(CEH_PAGE, "CEH certification page")} · {a(CEH_BP, "Exam Blueprint v5.0 (PDF)")}', f'More simulators: {R_SEC8} · {R_CISSP} · {R_CCNA}'],
    ('CEH® and Certified Ethical Hacker are registered trademarks of EC-Council. All questions in Team Academy exam simulators are original practice questions written by Team Academy from the published blueprint; '
     'none are taken from an EC-Council exam. Team Academy simulators are independent practice products, not official EC-Council exams.'),
    [('How many questions are on the CEH exam, and how long is it?', 'The CEH 312-50 knowledge exam has 125 multiple-choice questions in 4 hours. The simulator uses the same format.'),
     ('What is the passing score for CEH?', 'EC-Council sets a cut score for each exam form, between 60% and 85%.'),
     ('Which blueprint does the simulator follow?', 'EC-Council\'s CEH Exam Blueprint v5.0, with the same number of questions in each area.'),
     ('What is CEH Master?', 'Candidates who pass both the CEH knowledge exam and the optional 6-hour CEH Practical earn CEH Master.'),
     ('Are these real EC-Council exam questions?', 'No. All questions are original practice questions written by Team Academy from the published blueprint.'),
     ACCESS_FAQ2('CEH v13 Exam Simulator')])

CCNA = gen_page(
    'ccna-200-301', 'CCNA v2.0', 'ccna-200-301-v2-0-exam-simulator', 'CCNA-SIM', 'CCNA 200-301 v2.0 Exam Simulator',
    'CCNA 200-301 v2.0 Exam Simulator | Team Academy',
    'Practise for CCNA 200-301 v2.0, tested from 3 February 2027: 100 original questions in 120 minutes, with device output. 90-day access.',
    'CCNA 200-301 v2.0 Exam Simulator by Team Academy: 100 questions, 120 minutes',
    ['The <b>CCNA 200-301 v2.0 Exam Simulator</b> by Team Academy is a timed practice exam for the new version of the <b>Cisco Certified Network Associate</b> exam, which Cisco tests from 3 February 2027. '
     'You answer <b>100 original questions in 120 minutes</b>, weighted by the five v2.0 domains.',
     'Questions cover cabling, virtualization, IPv4 and IPv6 addressing, wireless, DHCP, VLANs, trunks, EtherChannel, Rapid PVST+, routing tables, static routes, OSPF, first-hop redundancy, '
     'AAA, NAT, DNS, VPNs, ACLs, Layer 2 security, AI in network operations, SNMP, Ansible and syslog. Many show device output or configuration. Access lasts <b>90 days</b>.'],
    [['Questions', 'Not published', '100 original questions'], ['Time', '120 minutes', '120 minutes, with a countdown clock'],
     ['Domains', 'Infrastructure and Connectivity 25% · Switching and Network Access 25% · IP Routing 20% · Network Services and Security 20% · AI, and Network Operations and Management 10%', '25 · 25 · 20 · 20 · 10 questions'],
     ['Question types', 'Performance-based, multiple choice and drag-and-drop', 'Multiple choice, multiple response, drag and drop, matching and drop-down, with device output'],
     ['Where', 'Pearson VUE test centre or online', WHERE_TA]],
    'About the CCNA 200-301 v2.0 exam',
    '<p>CCNA v2.0 is the biggest update to the CCNA since 2020. It keeps the exam number 200-301 and the 120-minute length, but has five domains, more troubleshooting, '
    'and new content on AI in network operations. The last day to take v1.1 is 2 February 2027, and v2.0 starts on 3 February 2027.</p>'
    f'<p>Results are pass or fail, and Cisco does not publish the passing score. See the {a(CCNA_PAGE, "official CCNA exam page")} and the {a(CCNA_TOPICS, "CCNA exam topics")}.</p>',
    [['Network Infrastructure and Connectivity', '25%', '25', 'Cabling and interface problems, hypervisors and containers, IPv4 and IPv6 addressing, wireless and DHCP'],
     ['Switching and Network Access', '25%', '25', 'Trunks, EtherChannel, SVIs, edge ports, CDP and LLDP, troubleshooting tools and Rapid PVST+'],
     ['IP Routing', '20%', '20', 'Routing tables, static routes, single-area OSPFv2 and OSPFv3, HSRP and VRRP'],
     ['Network Services and Security', '20%', '20', 'AAA, SFTP and SCP, NAT and PAT, DNS records, IPsec VPNs, ACLs and Layer 2 security'],
     ['AI, and Network Operations and Management', '10%', '10', 'Agentic and generative AI, management approaches, SNMP, Ansible and syslog']],
    f'<p>See the {a(CCNA_TOPICS, "official CCNA exam topics")} for every topic.</p>',
    'multiple choice, multiple response (choose two), drag and drop, matching and drop-down', 'Show-command output, configuration and Ansible playbooks to read, as on the job.',
    'Who this CCNA v2.0 simulator is for',
    ['Network engineers and technicians starting their Cisco certification path.', 'Candidates who will test on or after 3 February 2027.', 'IT support staff moving into networking.', 'Students in networking programmes.'],
    'switching and network access, and infrastructure and connectivity, which together make up half of the exam', 100, 120, 'CCNA v2.0',
    'Official Cisco resources and related Team Academy simulators',
    [f'Cisco: {a(CCNA_PAGE, "CCNA exam page")} · {a(CCNA_TOPICS, "CCNA exam topics")}', f'More simulators: {R_SEC8} · {R_CLF} · {R_CEH}'],
    ('Cisco, Cisco Certified Network Associate and CCNA are trademarks or registered trademarks of Cisco Systems, Inc. All questions in Team Academy exam simulators are original practice questions '
     'written by Team Academy from the published exam topics; none are taken from a Cisco exam. Team Academy simulators are independent practice products, not official Cisco exams.'),
    [('When does CCNA v2.0 start?', 'Cisco tests CCNA v2.0 from 3 February 2027. The last day to take v1.1 is 2 February 2027.'),
     ('How long is the CCNA exam?', '120 minutes for both v1.1 and v2.0. Cisco does not publish the number of questions.'),
     ('What changed in v2.0?', 'The exam has five domains instead of six, much more troubleshooting, and new topics on agentic and generative AI in network operations.'),
     ('I am testing before 3 February 2027. Is this simulator right for me?', 'This simulator follows v2.0. Much of the networking content is shared, but v1.1 has some topics v2.0 does not, so check the v1.1 topic list as well.'),
     ('Are these real Cisco exam questions?', 'No. All questions are original practice questions written by Team Academy from the published exam topics.'),
     ACCESS_FAQ2('CCNA 200-301 v2.0 Exam Simulator')])

CISSP = gen_page(
    'cissp', 'CISSP', 'cissp-exam-simulator', 'CISSP-SIM', 'CISSP Exam Simulator',
    'CISSP Exam Simulator – 125 Questions | Team Academy',
    'Practise for the ISC2 CISSP exam: 125 original questions in 3 hours across all eight domains, weighted like the current exam outline. 90-day online access.',
    'CISSP Exam Simulator by Team Academy: 125 questions, 3 hours',
    ['The <b>CISSP Exam Simulator</b> by Team Academy is a timed practice exam for the ISC2 <b>Certified Information Systems Security Professional</b> certification. '
     'You answer <b>125 original questions in 3 hours</b>, the middle of the real exam\'s 100 to 150 adaptive items, weighted by the eight domains of the current exam outline.',
     'Questions are written from a security manager\'s point of view, with BEST and FIRST questions on risk, assets, architecture, networks, identity, testing, operations and software security. '
     'Every question has an explanation. Access lasts <b>90 days</b>.'],
    [['Questions', '100 to 150 items (computerized adaptive testing)', '125 original questions, fixed order'], ['Time', 'Up to 3 hours', '3 hours, with a countdown clock'],
     ['Domains', 'Risk 16% · Asset 10% · Architecture 13% · Network 13% · IAM 13% · Testing 12% · Operations 13% · Software 10%', '20 · 13 · 16 · 16 · 16 · 15 · 16 · 13 questions'],
     ['Passing score', '700 out of 1,000', 'Explanations and a domain score report'], ['Where', 'ISC2-authorised Pearson VUE test centres', WHERE_TA]],
    'About the CISSP certification',
    '<p>CISSP is ISC2\'s flagship certification for experienced security leaders and practitioners. The exam uses computerized adaptive testing for every candidate: '
    'it presents 100 to 150 items in up to 3 hours, and you cannot return to earlier questions. ISC2 has announced a new exam outline effective 15 April 2027.</p>'
    f'<p>You need 700 out of 1,000 to pass. See the {a(CISSP_PAGE, "official ISC2 CISSP page")} and the {a(CISSP_OUTLINE, "CISSP exam outline")}.</p>',
    [['Security and Risk Management', '16%', '20', 'Governance, ethics, risk analysis, BCP and BIA, legal and regulatory issues, personnel security and threat modelling'],
     ['Asset Security', '10%', '13', 'Classification, ownership, privacy roles, data states, retention and sanitization'],
     ['Security Architecture and Engineering', '13%', '16', 'Security models, secure design principles, cryptography, PKI, cloud, OT and physical security'],
     ['Communication and Network Security', '13%', '16', 'OSI layers, secure protocols, IPsec, wireless, segmentation, NAC, SDN and SASE'],
     ['Identity and Access Management (IAM)', '13%', '16', 'Authentication factors, access control models, federation, Kerberos, PAM and the identity lifecycle'],
     ['Security Assessment and Testing', '12%', '15', 'Vulnerability assessment, penetration testing, code testing, audits, SOC reports and BC/DR testing'],
     ['Security Operations', '13%', '16', 'Incident response, forensics, backups and recovery sites, change and configuration management, and threat intelligence'],
     ['Software Development Security', '10%', '13', 'Secure SDLC, DevSecOps, common flaws, SBOM, secrets management and acquired software']],
    f'<p>See the {a(CISSP_OUTLINE, "official CISSP exam outline")} for every objective.</p>',
    'multiple choice, drag and drop, matching, ordering and drop-down', None,
    'Who this CISSP simulator is for',
    ['Security managers, architects and consultants.', 'IT and security professionals with several years of experience.', 'Auditors and risk managers moving into security leadership.', 'Candidates who want to practise the manager\'s mindset that CISSP tests.'],
    'Security and Risk Management, the largest domain', 125, 180, 'CISSP',
    'Official ISC2 resources and related Team Academy simulators',
    [f'ISC2: {a(CISSP_PAGE, "CISSP certification page")} · {a(CISSP_OUTLINE, "CISSP exam outline")}', f'More simulators: {R_SEC8} · {R_CEH} · {RELATED[5]}'],
    ('CISSP® and ISC2® are registered marks of ISC2, Inc. All questions in Team Academy exam simulators are original practice questions written by Team Academy from the published exam outline; '
     'none are taken from an ISC2 exam. Team Academy simulators are independent practice products, not official ISC2 exams.'),
    [('How many questions are on the CISSP exam?', 'The exam is adaptive and presents 100 to 150 items in up to 3 hours. The simulator uses a fixed set of 125 questions in 3 hours.'),
     ('What is the passing score for CISSP?', '700 out of 1,000.'),
     ('Is the simulator adaptive like the real exam?', 'No. It uses a fixed set of 125 questions so you can practise timing and review your results by domain.'),
     ('Is the CISSP exam outline changing?', 'ISC2 has announced a new CISSP exam outline effective 15 April 2027. This simulator follows the current outline.'),
     ('Are these real ISC2 exam questions?', 'No. All questions are original practice questions written by Team Academy from the published exam outline.'),
     ACCESS_FAQ2('CISSP Exam Simulator')])


# ---------------- Healthcare Quality: CPHQ, CPPS
RELATED += [a(f'{STORE}/products/cphq-exam-simulator', 'CPHQ Exam Simulator'), a(f'{STORE}/products/cpps-exam-simulator', 'CPPS Exam Simulator')]
R_CPHQ, R_CPPS = RELATED[31:33]
CPHQ_PAGE = 'https://www.nahq.org/credentials/cphq-certified-professional-in-healthcare-quality/'
CPHQ_HB = 'https://cdn.nahq.org/wp-content/uploads/2024/11/2026-Intl-handbook_V.2026.9.pdf'
CPPS_PAGE = 'https://www.ihi.org/learn/certifications/cpps/examination'
CPPS_HB = 'https://forms.ihi.org/hubfs/CPPS%20Candidate%20Handbook%202024.pdf'
TA_CPPS = a(f'{STORE}/products/certified-professional-in-patient-safety', 'CPPS Exam Preparation programme')

CPHQ = gen_page(
    'cphq', 'CPHQ', 'cphq-exam-simulator', 'CPHQ-SIM', 'CPHQ Exam Simulator',
    'CPHQ Exam Simulator – 140 Questions | Team Academy',
    'Practise for the NAHQ CPHQ exam: 140 original questions in 3 hours, weighted like the official content outline, with explanations. 90-day online access.',
    'CPHQ Exam Simulator by Team Academy: 140 questions, 3 hours',
    ['The <b>CPHQ Exam Simulator</b> by Team Academy is a full-length, timed practice exam for the <b>Certified Professional in Healthcare Quality (CPHQ)</b> certification from NAHQ. '
     'You answer <b>140 original multiple-choice questions in 3 hours</b>, as in the real exam, weighted like the official content outline.',
     'Questions cover quality leadership, performance and process improvement, population health and care transitions, health data analytics, patient safety, '
     'quality review and accountability, and regulatory and accreditation work. Every question has an explanation. Access lasts <b>90 days</b>.'],
    [['Questions', '140 multiple-choice questions: 125 scored and 15 unscored', '140 original questions, all scored'], ['Time', '3 hours', '3 hours, with a countdown clock'],
     ['Content areas', 'Leadership 19 · Process improvement 27 · Population health 11 · Data analytics 26 · Patient safety 18 · Quality review 16 · Regulatory 8 (scored items)', 'Same balance, scaled to 140 questions'],
     ['Passing score', 'Scaled 200 to 800; 600 to pass', 'Explanations and a score report by area'], ['Where', 'PSI test centre or PSI remote proctoring', WHERE_TA]],
    'About the CPHQ certification',
    '<p>CPHQ is the international certification for healthcare quality professionals, awarded by the National Association for Healthcare Quality (NAHQ). '
    'It covers the competencies quality leaders use every day, from improvement methods and data analysis to patient safety and accreditation.</p>'
    f'<p>NAHQ reports a scaled score from 200 to 800, and 600 passes. At a test centre you may take breaks, but the time is not added back. Candidates may test up to three times in 365 days. '
    f'See the {a(CPHQ_PAGE, "official NAHQ CPHQ page")} and the {a(CPHQ_HB, "international candidate handbook (PDF)")}.</p>',
    [['Quality Leadership and Integration', '15%', '21', 'Strategy, governance, culture, change management, stakeholders, quality plans and the IOM aims'],
     ['Performance and Process Improvement', '22%', '30', 'PDSA, Lean, Six Sigma, improvement tools, teams, project charters and sustaining gains'],
     ['Population Health and Care Transitions', '9%', '13', 'Social determinants, care coordination, transitions, readmissions, equity and prevention'],
     ['Health Data Analytics', '21%', '29', 'Measure design, statistics, control and run charts, risk adjustment, sampling and dashboards'],
     ['Patient Safety', '14%', '20', 'Just culture, RCA, FMEA, high reliability, communication tools and safety practices'],
     ['Quality Review and Accountability', '13%', '18', 'Credentialing, peer review, utilization management, value-based payment and public reporting'],
     ['Regulatory and Accreditation', '6%', '9', 'Accreditation, survey readiness, tracers, corrective action plans and licensing']],
    '<p>Percentages are based on the scored items in the CPHQ content outline.</p>',
    'multiple choice (A to D)', None, 'Who this CPHQ simulator is for',
    ['Quality, patient safety and accreditation professionals.', 'Nurses, physicians and allied health staff moving into quality roles.', 'Hospital managers responsible for performance improvement.', 'Healthcare professionals in the Gulf region preparing for CPHQ.'],
    'process improvement and health data analytics, which together make up about 40% of the exam', 140, 180, 'CPHQ',
    'Official NAHQ resources and related Team Academy simulators',
    [f'NAHQ: {a(CPHQ_PAGE, "CPHQ certification page")} · {a(CPHQ_HB, "international candidate handbook (PDF)")}', f'More simulators: {R_CPPS} · {RELATED[5]} · {RELATED[0]}'],
    ('CPHQ® and Certified Professional in Healthcare Quality® are registered marks of the National Association for Healthcare Quality (NAHQ). All questions in Team Academy exam simulators are original practice questions '
     'written by Team Academy from the published content outline; none are taken from an NAHQ exam. Team Academy simulators are independent practice products, not official NAHQ exams.'),
    [('How many questions are on the CPHQ exam, and how long is it?', 'The CPHQ exam has 140 multiple-choice questions, 125 scored and 15 unscored, in 3 hours. The simulator uses the same number of questions and time.'),
     ('What is the passing score for CPHQ?', 'NAHQ uses a scaled score from 200 to 800, and 600 passes.'),
     ('Can I take breaks during the exam?', 'At a test centre you may take breaks, but the time is not added back. Online candidates may not take breaks without an approved accommodation.'),
     ('How many times can I take the CPHQ exam?', 'Up to three attempts in 365 days. After a third unsuccessful attempt, you wait 365 days.'),
     ('Are these real NAHQ exam questions?', 'No. All questions are original practice questions written by Team Academy from the published content outline.'),
     ACCESS_FAQ2('CPHQ Exam Simulator')])

CPPS = gen_page(
    'cpps', 'CPPS', 'cpps-exam-simulator', 'CPPS-SIM', 'CPPS Exam Simulator',
    'CPPS Exam Simulator – 120 Questions | Team Academy',
    'Practise for the CPPS patient safety exam: 120 original questions in 2.5 hours across the four domains of the current outline. 90-day access.',
    'CPPS Exam Simulator by Team Academy: 120 questions, 150 minutes',
    ['The <b>CPPS Exam Simulator</b> by Team Academy is a full-length, timed practice exam for the <b>Certified Professional in Patient Safety (CPPS)</b> certification from IHI. '
     'You answer <b>120 original multiple-choice questions in 150 minutes</b>, as in the real exam, across the four domains of the current content outline.',
     'Most questions are application and analysis scenarios on safety culture, systems thinking and human factors, safety risks and responses, and measuring and improving safety. '
     'Every question has an explanation. Access lasts <b>90 days</b>.'],
    [['Questions', '120 multiple-choice questions: 100 scored and 20 unscored', '120 original questions, all scored'], ['Time', '2.5 hours (150 minutes), no breaks', '150 minutes, with a countdown clock'],
     ['Domains', 'Culture · Systems Thinking, Human Factors Engineering and Design · Safety Risks and Responses · Performance Measurement, Analysis, Improvement and Monitoring', '30 questions in each domain'],
     ['Passing score', 'Pass/fail, set by the Angoff method; numeric pass mark not published', 'Explanations and a score report by domain'], ['Where', 'PSI test centre or live remote online proctoring', WHERE_TA]],
    'About the CPPS certification',
    '<p>CPPS shows that a professional has the knowledge and skills to lead patient safety work in any care setting. It is offered through IHI, and the current content outline applies to exams from 12 November 2024. '
    'Most questions test application and analysis rather than recall.</p>'
    f'<p>Results are pass or fail. If you do not pass, you wait 30 days to reapply, with up to three attempts in a year. See the {a(CPPS_PAGE, "official CPPS examination page")} and the {a(CPPS_HB, "candidate handbook (PDF)")}.</p>',
    [['Culture', '25%', '30', 'Just culture, psychological safety, leadership, speaking up, disclosure, support for clinicians and patient engagement'],
     ['Systems Thinking, Human Factors Engineering and Design', '25%', '30', 'Error types, design and forcing functions, usability, alarms and alerts, cognitive bias and Safety-II'],
     ['Safety Risks and Responses', '25%', '30', 'High-alert medications, falls, infections, deterioration, safety alerts, investigations and responding to harm'],
     ['Performance Measurement, Analysis, Improvement and Monitoring', '25%', '30', 'Safety measures, trigger tools, control charts, improvement methods and sustaining results']],
    '<p>IHI does not publish domain weights, so the simulator gives each domain an equal share.</p>',
    'multiple choice (A to D), mostly scenario-based', None, 'Who this CPPS simulator is for',
    ['Patient safety officers and risk managers.', 'Nurses, physicians and pharmacists leading safety work.', 'Quality and accreditation staff.', 'Participants in the Team Academy CPPS preparation programme.'],
    'applying safety principles to scenarios, because most CPPS questions test application and analysis', 120, 150, 'CPPS',
    'Official IHI resources and related Team Academy programmes',
    [f'IHI: {a(CPPS_PAGE, "CPPS examination page")} · {a(CPPS_HB, "candidate handbook (PDF)")}', f'Team Academy: {TA_CPPS}', f'More simulators: {R_CPHQ} · {RELATED[5]} · {R_ITIL4}'],
    ('CPPS™ and Certified Professional in Patient Safety™ are marks of the Institute for Healthcare Improvement (IHI). All questions in Team Academy exam simulators are original practice questions '
     'written by Team Academy from the published content outline; none are taken from an IHI exam. Team Academy simulators are independent practice products, not official IHI exams.'),
    [('How many questions are on the CPPS exam, and how long is it?', 'The CPPS exam has 120 multiple-choice questions, 100 scored and 20 unscored, in 2.5 hours, with no breaks. The simulator uses the same number of questions and time.'),
     ('What is the passing score for CPPS?', 'The exam is pass/fail. The passing score is set by the Angoff method and is not published as a number.'),
     ('What are the CPPS domains?', 'Culture; Systems Thinking, Human Factors Engineering and Design; Safety Risks and Responses; and Performance Measurement, Analysis, Improvement and Monitoring.'),
     ('What happens if I do not pass?', 'You wait 30 days and reapply, with up to three attempts in one year.'),
     ('Are these real IHI exam questions?', 'No. All questions are original practice questions written by Team Academy from the published content outline.'),
     ACCESS_FAQ2('CPPS Exam Simulator')])


# ---------------- Facility Management: IFMA CFM
RELATED += [a(f'{STORE}/products/ifma-cfm-exam-simulator', 'IFMA CFM Exam Simulator')]
R_CFM = RELATED[33]
CFM_PAGE = 'https://www.ifma.org/credentials/certified-facility-manager-cfm/'
CFM_HB = 'https://www.ifma.org/media/etthsgjx/ifma-cfm-candidate-handbook.pdf'
CFM_PREP = 'https://www.ifma.org/media/cb0lhalg/cfm_exam_preparation_resource.pdf'

CFM = gen_page(
    'cfm', 'CFM', 'ifma-cfm-exam-simulator', 'CFM-SIM', 'IFMA CFM Exam Simulator',
    'IFMA CFM Exam Simulator – 120 Questions | Team Academy',
    'Practise for the IFMA CFM exam: 120 original three-option questions in 3 hours, 12 in each of the ten domains, with explanations. 90-day access.',
    'IFMA CFM Exam Simulator by Team Academy: 120 questions, 3 hours',
    ['The <b>IFMA CFM Exam Simulator</b> by Team Academy is a full-length, timed practice exam for the <b>Certified Facility Manager (CFM)®</b> credential from IFMA. '
     'You answer <b>120 original three-option multiple-choice questions in 3 hours</b>, as in the real exam, with an equal share from each of the ten FM domains.',
     'Questions cover leadership and strategy, facility operations, risk, finance, sustainability, communication, quality, real estate, facility technology and data, '
     'and project management. Every question has an explanation. Access lasts <b>90 days</b>.'],
    [['Questions', '120 three-option multiple-choice questions: 100 scored and 20 unscored', '120 original three-option questions, all scored'],
     ['Time', '3 hours, no scheduled breaks', '3 hours, with a countdown clock'],
     ['Domains', 'Ten FM domains, 10 scored items each', 'Ten domains, 12 questions each'],
     ['Passing score', 'Pass/fail; numeric pass mark not published', 'Explanations and a score report by domain'],
     ['Where', 'Prometric test centres only (no remote proctoring)', WHERE_TA]],
    'About the CFM credential',
    '<p>The Certified Facility Manager (CFM)® is IFMA\'s senior credential for experienced facility managers. The exam tests how you apply FM knowledge across ten domains, '
    'from strategy and finance to operations, real estate and projects.</p>'
    f'<p>The exam is in English and taken at Prometric test centres. Bio breaks are allowed, but the clock keeps running. If you do not pass, you may retake within 12 months; '
    f'IFMA currently offers one free retake. See the {a(CFM_PAGE, "official IFMA CFM page")} and the {a(CFM_HB, "CFM Candidate Handbook (PDF)")}.</p>',
    [['Leadership & Strategy', '10%', '12', 'Strategic planning, leadership, change, relationships and conflict, team leadership and external factors'],
     ['Facility Operations', '10%', '12', 'Building systems, maintenance and operations processes, asset management, FF&E, occupant health and safety, work management'],
     ['Risk Management', '10%', '12', 'Resilience and business continuity, risk planning, and emergency preparedness, response and recovery'],
     ['Finance & Business', '10%', '12', 'Operating and capital budgets, procurement and contracting, financial analysis and reporting'],
     ['Sustainability', '10%', '12', 'Energy, water, materials, waste, wellness, site management, and measurement and monitoring'],
     ['Communication', '10%', '12', 'Communication skills and communication management'],
     ['Quality', '10%', '12', 'Quality management and quality improvement'],
     ['Real Estate', '10%', '12', 'Master planning, real estate management, and functional programming and planning'],
     ['Facility Technology and Data Management', '10%', '12', 'Data strategy, facility technology, and information protection and cybersecurity'],
     ['Project Management', '10%', '12', 'Planning and design, execution and delivery, and project closeout']],
    '<p>IFMA scores 10 items in each domain, so every domain carries the same weight.</p>',
    'three-option multiple choice (A to C)', None, 'Who this CFM simulator is for',
    ['Facility managers preparing for the CFM credential.', 'Operations, property and maintenance managers moving into strategic FM roles.', 'FM consultants and service-provider managers.', 'Facility professionals in the Gulf region working towards CFM.'],
    'your weakest domains, because all ten carry the same weight', 120, 180, 'IFMA CFM',
    'Official IFMA resources and related Team Academy simulators',
    [f'IFMA: {a(CFM_PAGE, "CFM credential page")} · {a(CFM_HB, "CFM Candidate Handbook (PDF)")} · {a(CFM_PREP, "CFM Exam Preparation Resource (PDF)")}',
     f'More simulators: {R_CPHQ} · {RELATED[5]} · {R_ITIL4}'],
    ('CFM® and Certified Facility Manager® are registered marks of the International Facility Management Association (IFMA). All questions in Team Academy exam simulators are original practice questions '
     'written by Team Academy from the published exam outline; none are taken from an IFMA exam. Team Academy simulators are independent practice products, not official IFMA exams.'),
    [('How many questions are on the CFM exam, and how long is it?', 'The CFM exam has 120 three-option multiple-choice questions, 100 scored and 20 unscored, in 3 hours. The simulator uses the same number of questions and time.'),
     ('What is the passing score for CFM?', 'The exam is pass/fail. IFMA sets the passing standard through a criterion-referenced study and does not publish a numeric pass mark.'),
     ('Can I take the CFM exam online?', 'No. The exam is taken at Prometric test centres; live remote proctoring is no longer offered.'),
     ('What happens if I do not pass?', 'You may retake within 12 months of an unsuccessful attempt, with no limit on attempts. IFMA currently offers one free retake.'),
     ('Are these real IFMA exam questions?', 'No. All questions are original practice questions written by Team Academy from the published exam outline.'),
     ACCESS_FAQ2('IFMA CFM Exam Simulator')])


# ---------------- ISO Management Systems (PECB): 9001 LA, 45001 LA, 14001 LA, 27001 LI, 42001 LI, 31000 RM, 31000 LRM
PECB_KEYS = [('pecb-iso-9001-lead-auditor-exam-simulator', 'PECB ISO 9001 Lead Auditor Exam Simulator'),
             ('pecb-iso-45001-lead-auditor-exam-simulator', 'PECB ISO 45001 Lead Auditor Exam Simulator'),
             ('pecb-iso-14001-lead-auditor-exam-simulator', 'PECB ISO 14001 Lead Auditor Exam Simulator'),
             ('pecb-iso-iec-27001-lead-implementer-exam-simulator', 'PECB ISO/IEC 27001 Lead Implementer Exam Simulator'),
             ('pecb-iso-iec-42001-lead-implementer-exam-simulator', 'PECB ISO/IEC 42001 Lead Implementer Exam Simulator'),
             ('pecb-iso-31000-risk-manager-exam-simulator', 'PECB ISO 31000 Risk Manager Exam Simulator'),
             ('pecb-iso-31000-lead-risk-manager-exam-simulator', 'PECB ISO 31000 Lead Risk Manager Exam Simulator')]
RELATED += [a(f'{STORE}/products/{h}', t) for h, t in PECB_KEYS]
R_9001, R_45001, R_14001, R_27001, R_42001, R_RM, R_LRM = RELATED[34:41]
TA_ERM = a(f'{STORE}/products/enterprise-risk-management-iso-31000', 'ISO 31000 Enterprise Risk Management course')
PECB_RETAKE = a('https://support.pecb.com/what-is-the-retake-policy', 'PECB retake policy')
PECB_NOTICE = ('PECB and the PECB certification names are marks of PECB. ISO is a registered trademark of the International Organization for Standardization, and IEC is a registered trademark of the '
               'International Electrotechnical Commission. All questions in Team Academy exam simulators are original practice questions written by Team Academy from the published competency domains; '
               'none are taken from a PECB exam. Team Academy simulators are independent practice products, not official PECB exams, and are not endorsed by PECB, ISO or IEC.')


def pecb_page(key, short, handle, sku, title, seo_title, seo_desc, n, hours, extra_min, lead, intro2, domains_txt, about1, edition, rows, who, focus, page, hb, related, faq_extra):
    mins = hours * 60
    return gen_page(
        key, short, handle, sku, title, seo_title, seo_desc, f'{title} by Team Academy: {n} questions, {hours} hours',
        [f'The <b>{title}</b> by Team Academy is a full-length, timed practice exam for the <b>{lead}</b> certification. '
         f'You answer <b>{n} original three-option multiple-choice questions in {hours} hours</b>, as in the real exam, weighted like PECB\'s competency domains.', intro2],
        [['Questions', f'{n} three-option multiple-choice questions, stand-alone and scenario-based', f'{n} original questions, including one scenario with 5 questions'],
         ['Time', f'{hours} hours ({extra_min} extra minutes on request in a non-native language)', f'{hours} hours, with a countdown clock'],
         ['Domains', domains_txt, 'Same weighting'],
         ['Passing score', '70%', 'Explanations and a score report by domain'],
         ['Where', 'Online in the PECB Exams app with a remote invigilator, or on paper at a PECB partner', WHERE_TA]],
        f'About the {lead} certification',
        f'<p>{about1}</p><p>{edition}</p>'
        f'<p>The exam is open book: you may use a hard copy of the standard, the course materials and your personal notes. The pass mark is 70%, and online results are instant. '
        f'There is no limit on attempts, but you wait 15 days after a first attempt, 3 months after a second, 6 months after a third and 12 months after a fourth. '
        f'See the {a(page, "official PECB page")}, the {a(hb, "candidate handbook (PDF)")} and the {PECB_RETAKE}.</p>',
        rows, '<p>Domain weights are taken from the PECB candidate handbook and scaled to the simulator\'s question count.</p>',
        'three-option multiple choice (A to C), with a scenario set', None, f'Who this {short} simulator is for', who,
        focus, n, mins, title,
        'Official PECB resources and related Team Academy simulators',
        [f'PECB: {a(page, title.replace(" Exam Simulator", "") + " page")} · {a(hb, "candidate handbook (PDF)")} · {PECB_RETAKE}'] + related,
        PECB_NOTICE,
        [(f'How many questions are on the {short} exam, and how long is it?', f'The exam has {n} three-option multiple-choice questions in {hours} hours. Candidates taking it in a non-native language may ask for {extra_min} extra minutes. The simulator uses the same number of questions and time.'),
         (f'What is the passing score for the {short} exam?', 'PECB sets the pass mark at 70%. Online candidates see their result immediately.'),
         ('Is the exam open book?', 'Yes. You may use a hard copy of the standard, the official course materials and your personal notes.'),
         ('What happens if I do not pass?', 'There is no limit on attempts. You wait 15 days after a first attempt, 3 months after a second, 6 months after a third and 12 months after a fourth. Candidates trained by a PECB partner get one free retake within 12 months.'),
         faq_extra,
         (f'Are these real PECB exam questions?', 'No. All questions are original practice questions written by Team Academy from the published competency domains.'),
         ACCESS_FAQ2(title)])


LA_ROWS = lambda ms, std, w: [
    [f'Fundamental principles and concepts of {ms}', w[0][0], w[0][1], w[0][2]],
    [f'{ms[0].upper() + ms[1:]} requirements', w[1][0], w[1][1], w[1][2]],
    ['Fundamental audit concepts and principles', w[2][0], w[2][1], 'Audit types, audit principles, evidence, criteria, findings, sampling and grading nonconformities'],
    [f'Preparing an ISO {std} audit', w[3][0], w[3][1], 'Objectives, scope and criteria, feasibility, Stage 1, audit plan, work documents and team tasks'],
    [f'Conducting an ISO {std} audit', w[4][0], w[4][1], 'Opening meeting, interviews, observation, verifying evidence, writing nonconformities and handling obstacles'],
    [f'Closing an ISO {std} audit', w[5][0], w[5][1], 'Conclusions, closing meeting, audit report, corrective action plans, follow-up and certification recommendation'],
    [f'Managing an ISO {std} audit programme', w[6][0], w[6][1], 'Programme objectives and risks, certification cycle, auditor competence, multi-site and combined audits'],
]
LA_WHO = lambda role: [f'{role} who want to lead {"" if role.startswith("Internal") else "certification "}audits.', 'Consultants who support organizations through certification.',
                       'Managers responsible for an ISO management system.', 'Professionals in the Gulf region preparing for a PECB Lead Auditor exam.']
LA_FAQ = ('What does the Lead Auditor exam focus on?', 'More than half of the questions are about audit concepts and the audit cycle, based on ISO 19011 and ISO/IEC 17021-1 practice. The rest cover the standard\'s principles and requirements.')

ISO9001LA = pecb_page(
    'iso9001la', 'ISO 9001 Lead Auditor', 'pecb-iso-9001-lead-auditor-exam-simulator', 'ISO9001-LA-SIM', 'PECB ISO 9001 Lead Auditor Exam Simulator',
    'PECB ISO 9001 Lead Auditor Exam Simulator | Team Academy',
    'Practise for the PECB ISO 9001 Lead Auditor exam: 80 original three-option questions in 3 hours, weighted by domain, with a scenario. 90-day access.',
    80, 3, 30, 'PECB Certified ISO 9001 Lead Auditor',
    'Questions cover quality management principles, ISO 9001 requirements and the full audit cycle, from audit concepts and preparation to conducting, closing and managing an audit programme. Every question has an explanation. Access lasts <b>90 days</b>.',
    'Seven domains: QMS principles 10 · QMS requirements 11 · audit concepts 10 · preparing 10 · conducting 18 · closing 11 · audit programme 10',
    'The PECB Certified ISO 9001 Lead Auditor credential shows that you can plan, lead and report on quality management system audits using recognized audit principles.',
    'ISO 9001:2026 was published in September 2026. Questions focus on concepts and requirements common to the 2015 and 2026 editions; check which edition your PECB course and exam use.',
    LA_ROWS('a quality management system', '9001', [('12.5%', '10', 'Quality management principles, process approach, PDCA, risk-based thinking and key ISO 9000 terms'),
                                                 ('13.75%', '11', 'Context, leadership, planning, support, operation, performance evaluation and improvement requirements'),
                                                 ('12.5%', '10'), ('12.5%', '10'), ('22.5%', '18'), ('13.75%', '11'), ('12.5%', '10')]),
    LA_WHO('Quality professionals'), 'conducting an audit, the largest domain', 'https://pecb.com/en/education-and-certification-for-individuals/iso-9001/iso-9001-lead-auditor',
    'https://pecb.com/pdf/candidate-handbooks/pecb-candidate-handbook-iso-9001-lead-auditor-mc.pdf', [f'More simulators: {R_14001} · {R_45001} · {R_27001}'], LA_FAQ)

ISO45001LA = pecb_page(
    'iso45001la', 'ISO 45001 Lead Auditor', 'pecb-iso-45001-lead-auditor-exam-simulator', 'ISO45001-LA-SIM', 'PECB ISO 45001 Lead Auditor Exam Simulator',
    'PECB ISO 45001 Lead Auditor Exam Simulator | Team Academy',
    'Practise for the PECB ISO 45001 Lead Auditor exam: 80 original three-option questions in 3 hours, weighted by domain, with a scenario. 90-day access.',
    80, 3, 30, 'PECB Certified ISO 45001 Lead Auditor',
    'Questions cover OH&S principles, ISO 45001 requirements and the full audit cycle, from audit concepts and preparation to conducting, closing and managing an audit programme. Every question has an explanation. Access lasts <b>90 days</b>.',
    'Seven domains: OH&S principles 11.25% · requirements 12.5% · audit concepts 18.75% · preparing 12.5% · conducting 20% · closing 12.5% · audit programme 12.5%',
    'The PECB Certified ISO 45001 Lead Auditor credential shows that you can plan, lead and report on occupational health and safety management system audits.',
    'ISO 45001:2018 is the current edition. A revised edition is expected in 2027; this simulator follows the 2018 edition.',
    LA_ROWS('an OH&S management system', '45001', [('11.25%', '9', 'Hazards and risks, hierarchy of controls, incidents, worker participation and performance indicators'),
                                                  ('12.5%', '10', 'Leadership, policy, change management, contractors, emergencies, incident investigation and compliance'),
                                                  ('18.75%', '15'), ('12.5%', '10'), ('20%', '16'), ('12.5%', '10'), ('12.5%', '10')]),
    LA_WHO('Health and safety professionals'), 'audit concepts and conducting an audit, which together make up almost 40% of the exam',
    'https://pecb.com/en/education-and-certification-for-individuals/iso-45001/iso-45001-lead-auditor',
    'https://pecb.com/pdf/candidate-handbooks/pecb-candidate-handbook-iso-45001-lead-auditor-mc.pdf', [f'More simulators: {R_9001} · {R_14001} · {R_RM}'], LA_FAQ)

ISO14001LA = pecb_page(
    'iso14001la', 'ISO 14001 Lead Auditor', 'pecb-iso-14001-lead-auditor-exam-simulator', 'ISO14001-LA-SIM', 'PECB ISO 14001 Lead Auditor Exam Simulator',
    'PECB ISO 14001 Lead Auditor Exam Simulator | Team Academy',
    'Practise for the PECB ISO 14001 Lead Auditor exam: 80 original three-option questions in 3 hours, weighted by domain, with a scenario. 90-day access.',
    80, 3, 30, 'PECB Certified ISO 14001 Lead Auditor',
    'Questions cover environmental management principles, ISO 14001 requirements and the full audit cycle, from audit concepts and preparation to conducting, closing and managing an audit programme. Every question has an explanation. Access lasts <b>90 days</b>.',
    'Seven domains: EMS principles 11.25% · requirements 13.75% · audit concepts 15% · preparing 11.25% · conducting 22.5% · closing 13.75% · audit programme 12.5%',
    'The PECB Certified ISO 14001 Lead Auditor credential shows that you can plan, lead and report on environmental management system audits.',
    'ISO 14001:2026 was published in April 2026, with a three-year transition. Questions focus on concepts and requirements common to the 2015 and 2026 editions; check which edition your PECB course and exam use.',
    LA_ROWS('an environmental management system', '14001', [('11.25%', '9', 'Aspects and impacts, life cycle perspective, compliance obligations, prevention of pollution and PDCA'),
                                                        ('13.75%', '11', 'Context, policy, significant aspects, objectives, operational control, emergencies, compliance evaluation and review'),
                                                        ('15%', '12'), ('11.25%', '9'), ('22.5%', '18'), ('13.75%', '11'), ('12.5%', '10')]),
    LA_WHO('Environmental professionals'), 'conducting an audit, the largest domain', 'https://pecb.com/en/education-and-certification-for-individuals/iso-14001/iso-14001-lead-auditor',
    'https://pecb.com/pdf/candidate-handbooks/pecb-candidate-handbook-iso-14001-lead-auditor-mc.pdf', [f'More simulators: {R_9001} · {R_45001} · {R_42001}'], LA_FAQ)

ISO27001LI = pecb_page(
    'iso27001li', 'ISO/IEC 27001 Lead Implementer', 'pecb-iso-iec-27001-lead-implementer-exam-simulator', 'ISO27001-LI-SIM', 'PECB ISO/IEC 27001 Lead Implementer Exam Simulator',
    'ISO/IEC 27001 Lead Implementer Exam Simulator | Team Academy',
    'Practise for the PECB ISO/IEC 27001 Lead Implementer exam: 80 original three-option questions in 3 hours, weighted by domain, with a scenario.',
    80, 3, 30, 'PECB Certified ISO/IEC 27001 Lead Implementer',
    'Questions cover information security concepts, ISO/IEC 27001 requirements and Annex A, planning and implementing an ISMS, monitoring, continual improvement and preparing for certification. Every question has an explanation. Access lasts <b>90 days</b>.',
    'Seven domains: principles 18.75% · requirements 15% · planning 22.5% · implementation 17.5% · monitoring 12.5% · improvement 7.5% · certification audit 6.25%',
    'The PECB Certified ISO/IEC 27001 Lead Implementer credential shows that you can plan, implement, manage and improve an information security management system (ISMS).',
    'The simulator follows ISO/IEC 27001:2022, including Amendment 1:2024 on climate change, and the 93 Annex A controls in four themes.',
    [['Fundamental principles and concepts of an ISMS', '18.75%', '15', 'Confidentiality, integrity and availability, threats and vulnerabilities, control types and the ISO/IEC 27000 family'],
     ['ISMS requirements', '15%', '12', 'Clauses 4 to 10, Annex A themes, the Statement of Applicability and the 2024 amendment'],
     ['Planning an ISMS implementation', '22.5%', '18', 'Business case, gap analysis, scope, risk criteria, risk assessment and treatment, policy and objectives'],
     ['Implementing an ISMS', '17.5%', '14', 'Documented information, awareness, communication, incidents, continuity, cloud, suppliers and change management'],
     ['Monitoring and measurement of an ISMS', '12.5%', '10', 'Monitoring, internal audit, management review, metrics and grading nonconformities'],
     ['Continual improvement of an ISMS', '7.5%', '6', 'Root cause analysis, correction and corrective action, and improving the ISMS'],
     ['Preparing for the certification audit', '6.25%', '5', 'Stage 1 and Stage 2, surveillance, choosing a certification body and preparing staff']],
    ['Information security managers and analysts.', 'IT managers responsible for an ISMS project.', 'Consultants who implement ISO/IEC 27001.', 'Professionals in the Gulf region preparing for a PECB Lead Implementer exam.'],
    'planning an ISMS implementation, the largest domain', 'https://pecb.com/en/certification/iso-iec-27001-lead-implementer',
    'https://pecb.com/pdf/candidate-handbooks/pecb-candidate-handbook-iso-27001-lead-implementer-mc.pdf', [f'More simulators: {R_42001} · {RELATED[26]} · {RELATED[30]}'],
    ('Which edition of ISO/IEC 27001 does the simulator use?', 'ISO/IEC 27001:2022, including Amendment 1:2024, with the 93 Annex A controls grouped into organizational, people, physical and technological themes.'))

ISO42001LI = pecb_page(
    'iso42001li', 'ISO/IEC 42001 Lead Implementer', 'pecb-iso-iec-42001-lead-implementer-exam-simulator', 'ISO42001-LI-SIM', 'PECB ISO/IEC 42001 Lead Implementer Exam Simulator',
    'ISO/IEC 42001 Lead Implementer Exam Simulator | Team Academy',
    'Practise for the PECB ISO/IEC 42001 Lead Implementer exam: 80 original three-option questions in 3 hours on AI management systems, with a scenario.',
    80, 3, 30, 'PECB Certified ISO/IEC 42001 Lead Implementer',
    'Questions cover AI concepts and the EU AI Act risk levels, ISO/IEC 42001 requirements and annexes, AI impact and risk assessment, implementing AI controls, monitoring, improvement and certification. Every question has an explanation. Access lasts <b>90 days</b>.',
    'Six domains: AIMS principles 21.25% · AIMS 6.25% · planning 25% · implementation 22.5% · monitoring 12.5% · improvement and certification 12.5%',
    'The PECB Certified ISO/IEC 42001 Lead Implementer credential shows that you can plan, implement and manage an artificial intelligence management system (AIMS).',
    'The simulator follows ISO/IEC 42001:2023 and uses the AI terminology of ISO/IEC 22989.',
    [['Fundamental principles and concepts of an AIMS', '21.25%', '17', 'AI history, machine learning and deep learning, EU AI Act risk levels, ISO/IEC 22989 roles, bias, drift and explainability'],
     ['Artificial intelligence management system', '6.25%', '5', 'Harmonized structure, clauses 4 to 10, and Annexes A to D'],
     ['Planning an AIMS implementation', '25%', '20', 'Roles, scope, AI policy and objectives, impact assessment, risk criteria, risk treatment and the Statement of Applicability'],
     ['Implementing an AIMS', '22.5%', '18', 'Life cycle controls, data quality and provenance, human oversight, third parties, change control, logging and communication'],
     ['Monitoring and measurement of an AIMS', '12.5%', '10', 'AI metrics, internal audit, management review and grading nonconformities'],
     ['Continual improvement and certification preparation', '12.5%', '10', 'Root cause analysis, corrective action, Stage 1 and Stage 2, and choosing a certification body']],
    ['AI governance and risk professionals.', 'Data science and IT managers building responsible AI programmes.', 'Compliance and information security managers.', 'Professionals in the Gulf region preparing for a PECB Lead Implementer exam.'],
    'planning and implementing an AIMS, which together make up almost half of the exam', 'https://pecb.com/en/education-and-certification-for-individuals/iso-iec-42001/iso-iec-42001-lead-implementer',
    'https://pecb.com/pdf/candidate-handbooks/pecb-candidate-handbook-iso-iec-42001-lead-implementer.pdf', [f'More simulators: {R_27001} · {RELATED[15]} · {RELATED[20]}'],
    ('Does the exam cover the EU AI Act?', 'The fundamentals domain includes the EU\'s risk classification of AI systems, so the simulator includes questions on prohibited, high-risk and transparency obligations.'))

ISO31000RM = pecb_page(
    'iso31000rm', 'ISO 31000 Risk Manager', 'pecb-iso-31000-risk-manager-exam-simulator', 'ISO31000-RM-SIM', 'PECB ISO 31000 Risk Manager Exam Simulator',
    'PECB ISO 31000 Risk Manager Exam Simulator | Team Academy',
    'Practise for the PECB ISO 31000 Risk Manager exam: 60 original three-option questions in 2 hours, weighted by domain, with a scenario. 90-day access.',
    60, 2, 20, 'PECB Certified ISO 31000 Risk Manager',
    'Questions cover ISO 31000 principles and terms, the risk management framework, and the full process: context and criteria, risk assessment techniques, treatment, monitoring, recording and reporting. Every question has an explanation. Access lasts <b>90 days</b>.',
    'Three domains: principles and concepts 20% · establishing the framework 23.33% · implementing the process 56.67%',
    'The PECB Certified ISO 31000 Risk Manager credential shows that you understand risk management principles and can apply the ISO 31000 framework and process.',
    'ISO 31000:2018 is the current edition, and a revision is in progress. This simulator follows the 2018 edition.',
    [['Risk management principles and concepts', '20%', '12', 'Purpose, definition of risk, the eight principles, risk sources, events and likelihood'],
     ['Establishing the risk management framework', '23.33%', '14', 'Leadership and commitment, integration, design, context, roles, resources, implementation, evaluation and improvement'],
     ['Implementing the risk management process', '56.67%', '34', 'Scope, context and criteria, identification, analysis, evaluation, treatment options, techniques, monitoring and reporting']],
    ['Risk officers and analysts.', 'Managers who need to apply risk management in their area.', 'Project, quality and compliance professionals.', 'Participants in Team Academy\'s ISO 31000 course.'],
    'the risk management process, which makes up more than half of the exam', 'https://pecb.com/en/education-and-certification-for-individuals/iso-31000/iso-31000-risk-manager',
    'https://pecb.com/pdf/candidate-handbooks/pecb-candidate-handbook-iso-31000-risk-manager.pdf', [f'Team Academy: {TA_ERM}', f'More simulators: {R_LRM} · {RELATED[5]} · {R_27001}'],
    ('How is the Risk Manager exam different from the Lead Risk Manager exam?', 'The Risk Manager exam has 60 questions in 2 hours across three domains. The Lead Risk Manager exam has 80 questions in 3 hours across five domains and goes deeper into assessment, treatment and reporting.'))

ISO31000LRM = pecb_page(
    'iso31000lrm', 'ISO 31000 Lead Risk Manager', 'pecb-iso-31000-lead-risk-manager-exam-simulator', 'ISO31000-LRM-SIM', 'PECB ISO 31000 Lead Risk Manager Exam Simulator',
    'ISO 31000 Lead Risk Manager Exam Simulator | Team Academy',
    'Practise for the PECB ISO 31000 Lead Risk Manager exam: 80 original three-option questions in 3 hours, weighted by domain, with a scenario. 90-day access.',
    80, 3, 30, 'PECB Certified ISO 31000 Lead Risk Manager',
    'Questions cover ISO 31000 principles, the framework, risk assessment techniques from IEC 31010, treatment, recording and reporting, and monitoring, communication and consultation. Every question has an explanation. Access lasts <b>90 days</b>.',
    'Five domains: principles 15% · framework 17.5% · process initiation and assessment 31.25% · treatment, recording and reporting 20% · monitoring and communication 16.25%',
    'The PECB Certified ISO 31000 Lead Risk Manager credential shows that you can lead the design and implementation of risk management based on ISO 31000.',
    'ISO 31000:2018 is the current edition, and a revision is in progress. This simulator follows the 2018 edition. Its questions are separate from the Risk Manager simulator.',
    [['Fundamental principles and concepts', '15%', '12', 'Scope of ISO 31000, principles, uncertainty, controls, objectives and related standards'],
     ['Risk management framework', '17.5%', '14', 'Oversight bodies, policy, integration, governance, accountability, evaluation and adapting the framework'],
     ['Process initiation and risk assessment', '31.25%', '25', 'Scope, context and criteria, SWIFT, HAZOP, fault and event trees, matrices, analysis and evaluation'],
     ['Risk treatment, recording and reporting', '20%', '16', 'Treatment options and plans, residual risk, records and reporting to different audiences'],
     ['Monitoring, review, communication and consultation', '16.25%', '13', 'Key risk indicators, review, lessons learned, emerging risks, communication and consultation']],
    ['Risk managers and heads of risk.', 'Enterprise risk management and internal control leads.', 'Consultants who design risk management frameworks.', 'Participants in Team Academy\'s ISO 31000 course.'],
    'process initiation and risk assessment, the largest domain', 'https://pecb.com/en/education-and-certification-for-individuals/iso-31000/iso-31000-lead-risk-manager',
    'https://pecb.com/pdf/candidate-handbooks/pecb-candidate-handbook-iso-31000-lead-risk-manager.pdf', [f'Team Academy: {TA_ERM}', f'More simulators: {R_RM} · {RELATED[5]} · {R_42001}'],
    ('Does it repeat questions from the Risk Manager simulator?', 'No. The two simulators use separate question banks, so you can use both.'))


# ---------------- Project Scheduling: Oracle Primavera P6 EPPM (1Z0-1129)
RELATED += [a(f'{STORE}/products/primavera-p6-1z0-1129-exam-simulator', 'Primavera P6 1Z0-1129 Exam Simulator')]
R_P6 = RELATED[41]
P6_EXAM = 'https://mylearn.oracle.com/ou/exam/primavera-p6-enterprise-project-portfolio-management-professional-1z0-1129/107076/143256/232803'
P6_PATH = 'https://learn.oracle.com/ols/learning-path/p6-certification/37398/77601'
P6_RULES = 'https://www.oracle.com/education/certification/guidelines/'
TA_P6 = a(f'{STORE}/products/primavera-p6-course', 'Primavera P6 Project Planning & Controls course')

P6 = gen_page(
    'p6', 'Primavera P6', 'primavera-p6-1z0-1129-exam-simulator', 'P6-1Z0-1129-SIM', 'Primavera P6 1Z0-1129 Exam Simulator',
    'Primavera P6 1Z0-1129 Exam Simulator | Team Academy',
    'Practise for Oracle exam 1Z0-1129 (Primavera P6 EPPM Professional): 50 original questions in 90 minutes across all 19 topics, with explanations.',
    'Primavera P6 1Z0-1129 Exam Simulator by Team Academy: 50 questions, 90 minutes',
    ['The <b>Primavera P6 1Z0-1129 Exam Simulator</b> by Team Academy is a full-length, timed practice exam for Oracle\'s <b>Primavera P6 Enterprise Project Portfolio Management Professional</b> certification. '
     'You answer <b>50 original multiple-choice questions in 90 minutes</b>, as in the real exam, across all 19 exam topics.',
     'Questions cover the EPS and OBS, WBS, scheduling logic and float, constraints, calendars, resources and roles, leveling, baselines, updating and analysis, earned value, '
     'duration types, percent complete, portfolios, risks and issues. Every question has an explanation. Access lasts <b>90 days</b>.'],
    [['Questions', '50 multiple-choice questions, including some "choose two" items', '50 original questions, including "choose two" items'], ['Time', '90 minutes', '90 minutes, with a countdown clock'],
     ['Topics', '19 topics, from navigation and scheduling to resources, baselines and portfolios', 'Every topic covered, 2 to 4 questions each'],
     ['Passing score', 'Commonly published as 68%; check Oracle MyLearn before booking', 'Explanations and a score report by topic'], ['Where', 'Online with a proctor, booked through Oracle MyLearn', WHERE_TA]],
    'About the Primavera P6 EPPM Professional certification',
    '<p>Exam 1Z0-1129 leads to the Primavera P6 Enterprise Project Portfolio Management Certified Professional credential. It is for planners, schedulers and project controls staff who plan, '
    'schedule and control projects in P6 EPPM.</p>'
    f'<p>The exam is taken online and booked through Oracle MyLearn using an exam attempt. If you do not pass, Oracle\'s certification rules set a waiting period before a retake, and a passed exam cannot be retaken. '
    f'See the {a(P6_EXAM, "Oracle MyLearn exam page")}, the {a(P6_PATH, "P6 certification learning path")} and the {a(P6_RULES, "Oracle certification program guidelines")}.</p>',
    [['Overview and navigation', '–', '2', 'EPS, OBS and the P6 EPPM interface'], ['Developing a project', '–', '3', 'Activity types, data date and expenses'],
     ['Creating a Work Breakdown Structure', '–', '3', 'WBS purpose, WBS Summary activities and planning structure'], ['Scheduling the project', '–', '4', 'Relationships, lags, forward and backward pass, total float and critical activities'],
     ['Constraint types and applications', '–', '3', 'Start On or After, Finish On or Before and mandatory constraints'], ['Customizing activity views', '–', '2', 'Layouts and filters'],
     ['Assigning roles and resources', '–', '3', 'Labor, nonlabor and material resources, roles and resource calendars'], ['Optimizing the project plan', '–', '3', 'Fast tracking, crashing and the critical path'],
     ['Baselining the project plan', '–', '3', 'Project and user baselines and when to set them'], ['Analyzing the updated project', '–', '3', 'Variance, earned value and critical path review'],
     ['Managing calendars', '–', '3', 'Global, project and resource calendars'], ['Updating the project using timesheets', '–', '2', 'Timesheet approval and Progress Spotlight'],
     ['Managing allocation', '–', '2', 'Resource usage and overallocation'], ['Resource leveling', '–', '3', 'Leveling within float and leveling priorities'],
     ['Managing dashboards and portfolios', '–', '2', 'Portfolios and dashboard portlets'], ['Managing multiple projects', '–', '3', 'External relationships, codes and reflection projects'],
     ['Managing project risks and issues', '–', '2', 'Risk register and thresholds'], ['Using duration types', '–', '2', 'Fixed Units, Fixed Duration and Units/Time and others'],
     ['Calculating percent complete', '–', '2', 'Duration, units and physical percent complete']],
    '<p>Oracle does not publish topic weights, so the simulator spreads questions across all 19 topics.</p>',
    'multiple choice (A to D), including "choose two"', None, 'Who this Primavera P6 simulator is for',
    ['Planners and schedulers who use Primavera P6 EPPM.', 'Project controls engineers in construction, oil and gas and infrastructure.', 'Project managers who review P6 schedules.', 'Participants in Team Academy\'s Primavera P6 course.'],
    'scheduling logic, float and constraints, because they underpin most other topics', 50, 90, 'Primavera P6 1Z0-1129',
    'Official Oracle resources and related Team Academy programmes',
    [f'Oracle: {a(P6_EXAM, "1Z0-1129 exam page")} · {a(P6_PATH, "P6 certification learning path")} · {a(P6_RULES, "certification program guidelines")}', f'Team Academy: {TA_P6}', f'More simulators: {RELATED[0]} · {RELATED[5]} · {R_RM}'],
    ('Oracle and Primavera are registered trademarks of Oracle and/or its affiliates. All questions in Team Academy exam simulators are original practice questions written by Team Academy from the published exam topics; '
     'none are taken from an Oracle exam. Team Academy simulators are independent practice products, not official Oracle exams.'),
    [('How many questions are on the 1Z0-1129 exam, and how long is it?', 'The exam has 50 multiple-choice questions in 90 minutes. The simulator uses the same number of questions and time.'),
     ('What is the passing score for 1Z0-1129?', 'The passing score is commonly published as 68%. Check the Oracle MyLearn exam page for the current figure before you book.'),
     ('How is the exam taken?', 'Online with a proctor, booked through Oracle MyLearn using an exam attempt.'),
     ('Does the simulator need Primavera P6 installed?', 'No. The simulator runs in your browser. Hands-on practice in P6 is still the best way to prepare for scenario questions.'),
     ('Are these real Oracle exam questions?', 'No. All questions are original practice questions written by Team Academy from the published exam topics.'),
     ACCESS_FAQ2('Primavera P6 1Z0-1129 Exam Simulator')])


# ---------------- Python (Python Institute): PCEP-30-03, PCAP-31-04, PCPP1-32-102
PY_KEYS = [('pcep-30-03-python-exam-simulator', 'PCEP-30-03 Python Exam Simulator'), ('pcap-31-04-python-exam-simulator', 'PCAP-31-04 Python Exam Simulator'),
           ('pcpp1-32-102-python-exam-simulator', 'PCPP1-32-102 Python Exam Simulator')]
RELATED += [a(f'{STORE}/products/{h}', t) for h, t in PY_KEYS]
R_PCEP, R_PCAP, R_PCPP1 = RELATED[42:45]
TA_PY = a(f'{STORE}/products/certified-python-specialist', 'Certified Python Specialist course')
PY_NOTICE = ('PCEP™, PCAP™ and PCPP1™ are marks of the OpenEDG Python Institute. Python is a registered trademark of the Python Software Foundation. All questions in Team Academy exam simulators are original practice questions '
             'written by Team Academy from the published syllabus; none are taken from a Python Institute exam. Team Academy simulators are independent practice products, not official Python Institute exams.')


def py_page(key, short, handle, sku, title, seo_desc, n, mins, passmark, level_name, intro2, rows, about1, about2, retake, page, syllabus, who, focus, related, faq_extra):
    return gen_page(
        key, short, handle, sku, title, f'{title} | Team Academy', seo_desc, f'{title} by Team Academy: {n} questions, {mins} minutes',
        [f'The <b>{title}</b> by Team Academy is a full-length, timed practice exam for the <b>{level_name}</b> certification from the OpenEDG Python Institute. '
         f'You answer <b>{n} original questions in {mins} minutes</b>, weighted like the official syllabus, with real Python code to read and trace.', intro2],
        [['Questions', f'{n} questions: single-select, multiple-select, interactive and scenario-based', f'{n} original questions, single- and multiple-select, many with code'],
         ['Time', f'{mins} minutes' if key != 'pcpp1' else 'Not yet fixed by Python Institute', f'{mins} minutes, with a countdown clock'],
         ['Sections', f'{len(rows)} weighted sections', 'Same weighting'],
         ['Passing score', f'{passmark}%', 'Explanations and a score report by section'],
         ['Where', 'Online with OpenEDG TestNow proctoring, or at an OpenEDG testing partner', WHERE_TA]],
        f'About the {short} certification',
        f'<p>{about1}</p><p>{about2}</p><p>{retake} The credential is valid for 5 years. See the {a(page, "official certification page")} and the {a(syllabus, "exam syllabus")}.</p>',
        rows, '<p>Section weights and question counts are taken from the official Python Institute syllabus.</p>',
        'single- and multiple-select, with Python code', None, f'Who this {short} simulator is for', who,
        focus, n, mins, title,
        'Official Python Institute resources and related Team Academy programmes',
        [f'Python Institute: {a(page, short + " certification page")} · {a(syllabus, "exam syllabus")}', f'Team Academy: {TA_PY}'] + related,
        PY_NOTICE,
        [(f'How many questions are on the {short} exam, and how long is it?', faq_extra[0]),
         (f'What is the passing score for {short}?', f'The passing score is {passmark}%.'),
         ('Does the simulator include code questions?', 'Yes. Many questions show Python code and ask what it prints or what happens when it runs. Every answer was checked by running the code.'),
         ('What happens if I do not pass?', retake),
         faq_extra[1],
         ('Are these real Python Institute exam questions?', 'No. All questions are original practice questions written by Team Academy from the published syllabus.'),
         ACCESS_FAQ2(title)])


PCEP = py_page(
    'pcep', 'PCEP', 'pcep-30-03-python-exam-simulator', 'PCEP-30-03-SIM', 'PCEP-30-03 Python Exam Simulator',
    'Practise for the PCEP-30-03 Python exam: 35 original questions in 50 minutes, with code to trace and explanations, weighted like the syllabus.',
    35, 50, 70, 'PCEP™ – Certified Entry-Level Python Programmer',
    'Questions cover Python fundamentals, control flow, lists, tuples, sets, dictionaries and strings, functions and exceptions, and file handling and imports. Every question has an explanation. Access lasts <b>90 days</b>.',
    [['Computer Programming and Python Fundamentals', '17%', '6', 'Interpreters, names, literals, operators and precedence, input and type conversion'],
     ['Control Flow: Conditional Blocks and Loops', '23%', '8', 'if-elif-else, while and for loops, range(), the walrus operator, break, continue and pass'],
     ['Data Collections', '26%', '9', 'Lists, slicing and copying, 2D lists, tuples, sets, dictionaries, string methods and f-strings'],
     ['Functions and Exceptions', '20%', '7', 'Parameters and defaults, *args and **kwargs, return values, scope and try-except'],
     ['File Handling and Module Imports', '14%', '5', 'Text and CSV files, the with statement, and the math and random modules']],
    'PCEP is the Python Institute\'s entry-level certification. It shows that you can read, trace and write simple Python programs using the core language.',
    'PCEP-30-03 was released on 31 October 2026. The previous version, PCEP-30-02, stays available until 30 November 2027.',
    'If you do not pass, you wait 7 days before retaking, with no limit on attempts; a new voucher may be needed.',
    'https://pythoninstitute.org/pcep', 'https://pythoninstitute.org/pcep-exam-syllabus',
    ['Beginners who have finished a first Python course.', 'Students and career changers moving into programming or data.', 'Analysts who use Python for automation.', 'Participants in Team Academy\'s Python course.'],
    'data collections and control flow, which make up about half of the exam', [f'More simulators: {R_PCAP} · {R_PCPP1}'],
    ('The PCEP-30-03 exam has 35 questions in 50 minutes. The simulator uses the same number of questions and time.',
     ('Which version does the simulator follow?', 'PCEP-30-03, the current version released in October 2026.')))

PCAP = py_page(
    'pcap', 'PCAP', 'pcap-31-04-python-exam-simulator', 'PCAP-31-04-SIM', 'PCAP-31-04 Python Exam Simulator',
    'Practise for the PCAP-31-04 Python exam: 42 original questions in 65 minutes on OOP, exceptions, modules and more, with code and explanations.',
    42, 65, 72, 'PCAP™ – Certified Associate Python Programmer',
    'Questions cover modules and packages, exceptions, strings, object-oriented programming, comprehensions, pattern matching, closures and file I/O, plus testing, Git and responsible use of AI tools. Every question has an explanation. Access lasts <b>90 days</b>.',
    [['Modules and Packages', '12%', '5', 'Imports and aliases, sys.path and dir(), __name__, packages and virtual environments'],
     ['Exceptions', '12%', '5', 'try-except-else-finally, the exception hierarchy, raising and custom exceptions'],
     ['Strings', '9.5%', '4', 'Unicode code points, comparison, is...() methods, find, rfind and count'],
     ['Object-Oriented Programming', '28.5%', '12', 'Class and instance variables, name mangling, inheritance, super(), MRO, introspection and safe initialization'],
     ['Advanced Python Constructs and I/O', '24%', '10', 'Comprehensions, match-case, loop else, lambda, map and filter, closures, binary files and pathlib'],
     ['Testing, Debugging, Collaboration and AI Assistance', '14%', '6', 'Unit tests, debugging, branches, continuous integration and validating AI-generated code']],
    'PCAP is the Python Institute\'s associate-level certification. It shows that you can organize, write, test and debug intermediate Python programs, with a strong focus on object-oriented programming.',
    'PCAP-31-04 was released on 31 October 2026 and adds testing, collaboration and AI assistance. The previous version, PCAP-31-03, stays available until 30 November 2027.',
    'If you do not pass, you wait 15 days before retaking, with no limit on attempts; a new voucher may be needed.',
    'https://pythoninstitute.org/pcap', 'https://pythoninstitute.org/pcap-exam-syllabus',
    ['Developers with PCEP-level Python who want the next certification.', 'Data analysts and engineers who write reusable Python code.', 'Students preparing for programming roles.', 'Participants in Team Academy\'s Python course.'],
    'object-oriented programming, the largest section at 28.5%', [f'More simulators: {R_PCEP} · {R_PCPP1}'],
    ('The PCAP-31-04 exam has 42 questions in 65 minutes. The simulator uses the same number of questions and time.',
     ('Does the simulator cover the new AI assistance topics?', 'Yes. Section 6 includes questions on testing, version control and validating AI-generated code, as in the PCAP-31-04 syllabus.')))

PCPP1 = py_page(
    'pcpp1', 'PCPP1', 'pcpp1-32-102-python-exam-simulator', 'PCPP1-32-102-SIM', 'PCPP1-32-102 Python Exam Simulator',
    'Practise for the PCPP1-32-102 Python exam: 45 original questions on advanced OOP, metaclasses, data modelling, REST, logging and more.',
    45, 70, 72, 'PCPP1™ – Certified Professional Python Programmer',
    'Questions cover special methods, decorators, descriptors, abstract classes and metaclasses, exception groups, copying and serialization, dataclasses, regular expressions, PEP 8, REST and HTTP, sqlite3, logging, Git workflows and AI governance. Every question has an explanation. Access lasts <b>90 days</b>.',
    [['Advanced OOP and Core Syntax', '15%', '7', 'Special methods, decorators, class methods, properties and descriptors, subclassing built-ins'],
     ['Abstract Classes, Metaclasses and Exception Groups', '12%', '5', 'ABCs, type and metaclasses, exception chaining, ExceptionGroup and except*'],
     ['Data Modeling, Object Mechanics and Type Systems', '19%', '9', 'Shallow and deep copy, pickle, JSON, CSV and XML, type hints, dataclasses and context managers'],
     ['Text Processing, String Formatting and Security', '12%', '5', 'Immutability, regular expressions, f-strings and secure templating'],
     ['Code Development and Maintenance', '15%', '7', 'PEP 8, PEP 20, PEP 257, linters and formatters, and coverage'],
     ['Communication with Services and Logging', '15%', '7', 'HTTP and REST, requests, sqlite3 and parameterized queries, and logging'],
     ['Collaborative Engineering and AI-Assisted Development', '12%', '5', 'Trunk-based development, cherry-pick, decision records and AI governance']],
    'PCPP1 is the Python Institute\'s first professional-level certification. It shows that you can design and maintain larger Python applications using advanced language features and engineering practices.',
    'The PCPP1-32-102 blueprint (version 1.3, November 2026) replaces PCPP1-32-101. Python Institute has not yet fixed its exam time, so this simulator allows 70 minutes.',
    'Retakes follow the Python Institute testing policy for the voucher you buy.',
    'https://pythoninstitute.org/pcpp1', 'https://pythoninstitute.org/pcpp1-exam-syllabus',
    ['Experienced Python developers who want a professional-level credential.', 'Back-end and data engineers who build services in Python.', 'Technical leads who review Python code.', 'PCAP holders taking the next step.'],
    'data modelling and type systems, the largest section at 19%', [f'More simulators: {R_PCAP} · {R_PCEP}'],
    ('The PCPP1-32-102 exam has 45 questions. Python Institute has not yet fixed the final exam time; the simulator allows 70 minutes.',
     ('Which version does the simulator follow?', 'The new PCPP1-32-102 blueprint, version 1.3 of November 2026. Some training courses still prepare for PCPP1-32-101, so check which exam your voucher is for.')))


EXAMS = [PMP, CAPM, ACP, ITIL, PGMP, RMP, PBA, CBAP, ECBA, PL300, DP600, DP700, DP900, PL900, MO210, CPMAI, AI901, AI103, AI300, AB730, AIF, GAIL, PMLE, DATAPLUS, CLF, ITIL4, SEC8, SEC7, CEH, CCNA, CISSP, CPHQ, CPPS, CFM, ISO9001LA, ISO45001LA, ISO14001LA, ISO27001LI, ISO42001LI, ISO31000RM, ISO31000LRM, P6, PCEP, PCAP, PCPP1]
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
