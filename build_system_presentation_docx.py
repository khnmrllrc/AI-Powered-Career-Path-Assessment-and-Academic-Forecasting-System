from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
from xml.sax.saxutils import escape


OUT = Path(__file__).resolve().parent / 'CareerPath_System_Presentation_Guide.docx'


slides = [
    {
        'title': 'The challenge for students',
        'subtitle': 'Why career and academic guidance matters',
        'points': [
            'Students may be unsure which college field fits their interests and strengths.',
            'It can be hard to connect assessment results with career options and useful subjects.',
            'Counselors need a clear way to review student progress and share guidance.',
        ],
        'notes': 'Choosing a college field is a big decision. Students need a way to reflect on their strengths and see how those strengths connect to possible study and career paths. Counselors also need a practical way to review progress.',
        'visual': 'Show a simple student-to-guidance illustration: student questions → assessment → useful options.',
        'takeaway': 'The system brings assessment and guidance together in one place.',
    },
    {
        'title': 'Introducing CareerPath AI',
        'subtitle': 'A web system for assessment and academic guidance',
        'points': [
            'Students complete an assessment for a selected college field.',
            'The system presents results, career recommendations, and an academic forecast.',
            'Students can also explore in-demand careers and share a results summary by QR code.',
        ],
        'notes': 'CareerPath AI is a browser-based system. A student chooses a field, completes its assessment, and can then use the results to explore career suggestions and academic guidance. Counselors have tools to review student records.',
        'visual': 'Use a four-step overview: Choose a field → Answer questions → Review results → Explore options.',
        'takeaway': 'One system supports students from assessment to next-step planning.',
    },
    {
        'title': 'Who uses the system?',
        'subtitle': 'Three user groups with different tasks',
        'points': [
            'Students: register, take assessments, and review guidance.',
            'Counselors and staff: review student records and manage assessment materials.',
            'Public QR viewers: open a read-only results summary shared by a student.',
        ],
        'notes': 'Students and counselors sign in to use their features. Staff accounts have access to counselor tools. A QR link lets a viewer see a published summary without editing student records.',
        'visual': 'Show three labeled user icons: Student, Counselor/Staff, and QR Viewer.',
        'takeaway': 'Each user sees tools suited to their role.',
    },
    {
        'title': 'A student’s journey',
        'subtitle': 'From account creation to useful guidance',
        'points': [
            'Register with a unique student ID, then sign in.',
            'Choose a college field and complete its assessment questions.',
            'Review results and explore career paths, forecasts, and job-market matches.',
            'Use the QR profile when a shareable results summary is needed.',
        ],
        'notes': 'The student begins by creating an account with a student ID. After signing in, the student chooses a field and completes the questions. Results then connect to career paths, an academic forecast, and job-market information.',
        'visual': 'A horizontal journey with four steps: Register → Assess → Explore → Share.',
        'takeaway': 'The student controls the process and can return to review results.',
    },
    {
        'title': 'What does the assessment cover?',
        'subtitle': 'Three areas build a broader student profile',
        'points': [
            'Aptitude: academic, logical, and verbal reasoning.',
            'Skills: subject knowledge and practical strengths.',
            'Personality: work style, teamwork, and preferences.',
            'Questions are connected to the selected college field.',
        ],
        'notes': 'The assessment combines aptitude, skills, and personality questions. The student first chooses a college field. The system presents questions available for that field and saves answers as the student proceeds.',
        'visual': 'Three simple cards labeled Aptitude, Skills, and Personality, followed by “Selected college field.”',
        'takeaway': 'Results consider more than one kind of strength or preference.',
    },
    {
        'title': 'Assessment results and career paths',
        'subtitle': 'Turn answers into options to explore',
        'points': [
            'Completed assessments show scores and an assessment history.',
            'Career Paths displays available study and career options.',
            'Recommendations can show compatibility scores, skills, and suggested courses.',
            'Students can compare options and decide what to explore next.',
        ],
        'notes': 'After completing the questions, the student can review the result and previous attempts. Career suggestions provide a starting point for exploration, including related skills and courses. The student should consider these alongside personal goals and counselor advice.',
        'visual': 'A sample results card connected to two example career-path cards.',
        'takeaway': 'Recommendations are guidance for exploration, not a fixed decision.',
    },
    {
        'title': 'Academic forecast',
        'subtitle': 'See a forecast for an assessed field',
        'points': [
            'The student selects a college field with a completed assessment.',
            'The system displays a success-rate forecast for the selected path.',
            'It also lists improvement areas and recommended subjects.',
            'If the field has not been assessed, the student is prompted to complete it first.',
        ],
        'notes': 'The academic forecast connects assessment information with a selected career path. It shows a forecast score and areas or subjects to consider. It is intended to support planning; it cannot guarantee academic outcomes.',
        'visual': 'A forecast card with a sample percentage, improvement areas, and recommended subjects. Mark sample values as illustrative.',
        'takeaway': 'The forecast helps students identify areas to work on.',
    },
    {
        'title': 'Job-market matching and QR profile',
        'subtitle': 'Connect student interests with career information',
        'points': [
            'Job Market lists in-demand careers, required skills, salary information, and growth details.',
            'Assessment results can personalize career-match suggestions.',
            'A student’s QR profile opens a read-only results summary.',
            'Only share the QR link with people who should see the summary.',
        ],
        'notes': 'The job-market page gives students another way to explore careers and the skills those careers require. A QR profile makes a results summary easy to open. Anyone with the public QR link may be able to view that summary, so students should share it thoughtfully.',
        'visual': 'Pair a career listing card with a QR-code graphic and “Read-only summary.”',
        'takeaway': 'Students can compare their profile with career information and share a summary.',
    },
    {
        'title': 'Counselor and staff tools',
        'subtitle': 'Review progress and manage assessment materials',
        'points': [
            'The counselor dashboard summarizes student records and assessment status.',
            'Staff can open student reports, add notes, and flag records for follow-up.',
            'Authorized staff can upload assessment files and matching answer keys.',
        ],
        'notes': 'Counselors use a staff account to review student records and reports. They can add notes or flag a record for follow-up. The assessment library lets authorized staff manage question files and answer keys used by the system.',
        'visual': 'A counselor dashboard mock-up with three areas: Student Records, Reports, and Assessment Library.',
        'takeaway': 'The system supports counselor review alongside student self-service.',
    },
    {
        'title': 'How the system works',
        'subtitle': 'A simple view of the technical design',
        'points': [
            'The interface runs in a web browser and uses responsive Bootstrap layouts.',
            'Django handles accounts, assessment workflows, recommendations, and reports.',
            'SQLite stores student, question, answer, career-path, and forecast records.',
            'The application is written in Python and uses Django templates.',
        ],
        'notes': 'The browser sends requests to the Django application. Django checks access, reads or updates records in SQLite, and returns a page to the browser. The same web interface can be used on desktop, tablet, and phone screens.',
        'visual': 'A three-part diagram: Browser ↔ Django application ↔ SQLite database.',
        'takeaway': 'The system uses a standard web application structure.',
    },
    {
        'title': 'Privacy, access, and responsible use',
        'subtitle': 'Important points for students and staff',
        'points': [
            'Student accounts are protected by sign-in; counselor tools require a staff account.',
            'Sessions expire after one hour without activity.',
            'A public QR results link is read-only, but viewers with the link can see its summary.',
            'Assessment and forecast results are guidance and should be discussed with a counselor.',
        ],
        'notes': 'Students should keep their sign-in details private and share QR links carefully. Counselor tools are limited to staff accounts. Results are useful for discussion and planning, but they do not replace a student’s own judgment or a counselor’s advice.',
        'visual': 'Three small reminders: Sign in securely, Share QR carefully, Discuss results.',
        'takeaway': 'Use the information thoughtfully and protect shared links.',
    },
    {
        'title': 'Closing: a guide for next steps',
        'subtitle': 'A practical starting point for student planning',
        'points': [
            'Assessments help students reflect on skills, aptitude, and preferences.',
            'Career paths and job-market details provide options to explore.',
            'Forecasts highlight areas for further preparation.',
            'Questions and discussion',
        ],
        'notes': 'CareerPath AI gives students and counselors a shared place to review assessment information and explore possible next steps. The most useful next step is to discuss the results, compare options, and make a plan that fits the student.',
        'visual': 'End with three words: Reflect → Explore → Plan.',
        'takeaway': 'Thank you. What questions do you have?',
    },
]


def run(text, props=''):
    return f'<w:r>{props}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def paragraph(text='', style=None, color=None, bold=False, size=None, align=None, before=0, after=100):
    ppr = []
    if style:
        ppr.append(f'<w:pStyle w:val="{style}"/>')
    if align:
        ppr.append(f'<w:jc w:val="{align}"/>')
    spacing = f'<w:spacing w:before="{before}" w:after="{after}"/>'
    ppr.append(spacing)
    props = []
    if color:
        props.append(f'<w:color w:val="{color}"/>')
    if bold:
        props.append('<w:b/>')
    if size:
        props.append(f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>')
    rpr = f'<w:rPr>{"".join(props)}</w:rPr>' if props else ''
    return f'<w:p><w:pPr>{"".join(ppr)}</w:pPr>{run(text, rpr)}</w:p>'


def bullet(text):
    return ('<w:p><w:pPr><w:pStyle w:val="BulletText"/><w:numPr>'
            '<w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>'
            '<w:spacing w:after="135"/></w:pPr>' + run(text) + '</w:p>')


def label(text, color):
    return paragraph(text.upper(), color=color, bold=True, size=19, before=220, after=90)


def slide_page(number, slide):
    chunks = []
    chunks.append(paragraph(f'SLIDE {number:02d}', color='168C91', bold=True, size=20, after=70))
    chunks.append(paragraph(slide['title'], style='SlideTitle', color='17365D', bold=True, size=34, after=50))
    chunks.append(paragraph(slide['subtitle'], color='607286', size=21, after=210))
    chunks.append(label('On the slide', '168C91'))
    chunks.extend(bullet(point) for point in slide['points'])
    chunks.append(label('What to say', 'C18B22'))
    chunks.append(paragraph(slide['notes'], style='NotesText', size=21, after=120))
    chunks.append(label('Suggested visual', '168C91'))
    chunks.append(paragraph(slide['visual'], size=19, after=180))
    chunks.append(paragraph('KEY TAKEAWAY', color='17365D', bold=True, size=18, before=150, after=80))
    chunks.append(paragraph(slide['takeaway'], color='17365D', bold=True, size=23, after=0))
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>' + ''.join(chunks)


body = []
body.append('<w:p><w:pPr><w:spacing w:before="2600" w:after="250"/><w:jc w:val="center"/></w:pPr>'
            '<w:r><w:rPr><w:b/><w:color w:val="168C91"/><w:sz w:val="27"/></w:rPr>'
            '<w:t>IT CAPSTONE PROJECT 2</w:t></w:r></w:p>')
body.append('<w:p><w:pPr><w:spacing w:after="220"/><w:jc w:val="center"/></w:pPr>'
            '<w:r><w:rPr><w:b/><w:color w:val="17365D"/><w:sz w:val="40"/></w:rPr>'
            '<w:t>System Presentation Guide</w:t></w:r></w:p>')
body.append('<w:p><w:pPr><w:spacing w:after="350"/><w:jc w:val="center"/></w:pPr>'
            '<w:r><w:rPr><w:b/><w:color w:val="243447"/><w:sz w:val="28"/></w:rPr>'
            '<w:t>AI-Powered Career Path Assessment and Academic Forecasting System</w:t></w:r></w:p>')
body.append(paragraph('A clear, slide-by-slide guide with simple speaker notes', color='607286', size=23, align='center', after=500))
body.append(paragraph('12 slides  |  About 8–10 minutes', color='168C91', bold=True, size=22, align='center', after=450))
body.append(paragraph('Presenter: __________________________________________', color='607286', size=20, align='center', after=180))
body.append(paragraph('Course / section: _____________________________________', color='607286', size=20, align='center', after=180))
body.append(paragraph('Date: _______________________________________________', color='607286', size=20, align='center', after=0))
body.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
body.append(paragraph('How to use this guide', style='SlideTitle', color='17365D', bold=True, size=32, after=220))
body.append(paragraph('Each page is one presentation slide. “On the slide” gives short points to show. “What to say” gives a plain-language explanation you can read or adapt. The suggested visual is an idea for a simple slide image.', size=22, after=180))
body.append(paragraph('Keep the slide itself brief. Use the notes to explain details, and pause between sections so the audience can follow the system journey.', size=22, after=180))
body.append(paragraph('The forecast and recommendation results are guidance for discussion. Avoid presenting them as guarantees.', color='17365D', bold=True, size=22, after=0))

for i, slide in enumerate(slides, start=1):
    body.append(slide_page(i, slide))

document_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
 xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
 <w:body>''' + ''.join(body) + '''
 <w:sectPr><w:headerReference w:type="default" r:id="rId2"/><w:footerReference w:type="default" r:id="rId3"/>
 <w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="900" w:right="900" w:bottom="900" w:left="900" w:header="420" w:footer="420" w:gutter="0"/>
 </w:sectPr></w:body></w:document>'''

styles_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
 <w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Aptos" w:hAnsi="Aptos"/><w:color w:val="243447"/><w:sz w:val="22"/></w:rPr></w:rPrDefault>
 <w:pPrDefault><w:pPr><w:spacing w:after="100" w:line="290" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>
 <w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
 <w:style w:type="paragraph" w:styleId="SlideTitle"><w:name w:val="Slide Title"/><w:basedOn w:val="Normal"/><w:qFormat/>
  <w:pPr><w:keepNext/></w:pPr></w:style>
 <w:style w:type="paragraph" w:styleId="NotesText"><w:name w:val="Speaker Notes"/><w:basedOn w:val="Normal"/><w:pPr><w:keepLines/></w:pPr></w:style>
 <w:style w:type="paragraph" w:styleId="BulletText"><w:name w:val="Presentation Bullet"/><w:basedOn w:val="Normal"/><w:pPr><w:ind w:left="420" w:hanging="220"/><w:keepLines/></w:pPr></w:style>
</w:styles>'''

numbering_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:numbering xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
 <w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="singleLevel"/>
  <w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="•"/><w:lvlJc w:val="left"/>
   <w:pPr><w:tabs><w:tab w:val="num" w:pos="420"/></w:tabs><w:ind w:left="420" w:hanging="220"/></w:pPr>
   <w:rPr><w:rFonts w:ascii="Aptos" w:hAnsi="Aptos"/></w:rPr>
  </w:lvl></w:abstractNum><w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>
</w:numbering>'''

header_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:pPr><w:jc w:val="right"/></w:pPr>
 <w:r><w:rPr><w:color w:val="607286"/><w:sz w:val="16"/></w:rPr><w:t>CAREERPATH AI  |  SYSTEM PRESENTATION GUIDE</w:t></w:r></w:p></w:hdr>'''

footer_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:pPr><w:jc w:val="center"/></w:pPr>
 <w:r><w:rPr><w:color w:val="607286"/><w:sz w:val="16"/></w:rPr><w:t>IT Capstone Project 2  •  </w:t></w:r>
 <w:fldSimple w:instr="PAGE"><w:r><w:t>1</w:t></w:r></w:fldSimple></w:p></w:ftr>'''

rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
 <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header.xml"/>
 <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer.xml"/>
 <Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>
</Relationships>'''

root_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
 <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
 <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>'''

content_types = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
 <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
 <Default Extension="xml" ContentType="application/xml"/>
 <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
 <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
 <Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>
 <Override PartName="/word/header.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>
 <Override PartName="/word/footer.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
 <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
 <Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
</Types>'''

core_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
 xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/"
 xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
 <dc:title>CareerPath AI System Presentation Guide</dc:title><dc:subject>IT Capstone Project 2</dc:subject>
 <dc:creator></dc:creator><cp:lastModifiedBy></cp:lastModifiedBy>
</cp:coreProperties>'''

app_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"
 xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
 <Application>Microsoft Word</Application><DocSecurity>0</DocSecurity><ScaleCrop>false</ScaleCrop>
 <Company></Company><LinksUpToDate>false</LinksUpToDate><SharedDoc>false</SharedDoc><HyperlinksChanged>false</HyperlinksChanged><AppVersion>16.0000</AppVersion>
</Properties>'''

with ZipFile(OUT, 'w', ZIP_DEFLATED) as docx:
    docx.writestr('[Content_Types].xml', content_types)
    docx.writestr('_rels/.rels', root_rels)
    docx.writestr('word/document.xml', document_xml)
    docx.writestr('word/styles.xml', styles_xml)
    docx.writestr('word/numbering.xml', numbering_xml)
    docx.writestr('word/header.xml', header_xml)
    docx.writestr('word/footer.xml', footer_xml)
    docx.writestr('word/_rels/document.xml.rels', rels_xml)
    docx.writestr('docProps/core.xml', core_xml)
    docx.writestr('docProps/app.xml', app_xml)

print(f'Created {OUT} ({OUT.stat().st_size:,} bytes; {len(slides)} slides plus cover and guide)')
