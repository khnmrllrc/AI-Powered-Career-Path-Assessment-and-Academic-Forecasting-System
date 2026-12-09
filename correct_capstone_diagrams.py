"""Replace appendix diagram pages with versions checked against the Django app."""
from pathlib import Path
from runpy import run_path


source = run_path(str(Path(__file__).with_name('build_capstone_appendices.py')))
pages = source['PAGES']
new_page = source['new_page']
box = source['box']
arrow = source['arrow']
paragraph = source['paragraph']
wrap_lines = source['wrap_lines']
font = source['font']
W = source['W']
H = source['H']
NAVY = source['NAVY']
BLUE = source['BLUE']
TEAL = source['TEAL']
GREEN = source['GREEN']
GOLD = source['GOLD']
RED = source['RED']
INK = source['INK']
MUTED = source['MUTED']
WHITE = source['WHITE']
LINE = source['LINE']


def decision(draw, center, size, text):
    x, y = center
    w, h = size
    draw.polygon([(x, y-h//2), (x+w//2, y), (x, y+h//2), (x-w//2, y)],
                 fill=GOLD, outline=LINE)
    lines = wrap_lines(draw, text, font(17, True), int(w*.62))
    draw.multiline_text((x, y), '\n'.join(lines), font=font(17, True), fill=INK,
                        anchor='mm', align='center', spacing=2)


def terminator(draw, center, size, text, fill=NAVY):
    x, y = center
    w, h = size
    draw.ellipse((x-w//2, y-h//2, x+w//2, y+h//2), fill=fill)
    draw.text((x, y), text, font=font(17, True), fill=WHITE, anchor='mm')


def actor(draw, x, y, name):
    draw.ellipse((x-17, y-55, x+17, y-21), outline=INK, width=4)
    draw.line((x, y-21, x, y+38), fill=INK, width=4)
    draw.line((x-32, y, x+32, y), fill=INK, width=4)
    draw.line((x, y+38, x-25, y+75), fill=INK, width=4)
    draw.line((x, y+38, x+25, y+75), fill=INK, width=4)
    draw.text((x, y+94), name, font=font(16, True), fill=NAVY, anchor='mm')


# Appendix A3 — current entities and their actual FK cardinalities.
im, d = new_page('Entity Relationship Diagram (ERD)', 'Appendix A3',
                 'Current entities and foreign-key cardinalities', page_number=4)
nodes = [
    ('StudentUser', (575,145,350,100), 'PK id | unique student_id, username, email'),
    ('StudentAssessment', (40,350,260,105), 'FK student_id | category, status, score'),
    ('StudentSkillProfile', (340,350,250,105), 'OneToOne student | skills, strengths'),
    ('CareerRecommendation', (630,350,260,105), 'OneToOne student | M:N CareerPath'),
    ('StudentReport', (920,350,250,105), 'OneToOne student | notes, flagged, M:N paths'),
    ('AcademicForecast', (1200,350,250,105), 'OneToOne student | nullable FK path'),
    ('AssessmentResponse', (40,610,240,105), 'FK attempt + question | unique pair'),
    ('AssessmentQuestion', (340,610,240,105), 'Nullable FK source file | type, options'),
    ('AssessmentLibraryFile', (640,610,250,105), 'FK uploader nullable | question/answer PDFs'),
    ('CareerPath', (950,610,240,105), 'Unique name | category, skills, courses'),
    ('InDemandCareer', (1260,610,220,105), 'Unique rank | market data'),
]
# Student one-to-one and one-to-many records branch from StudentUser.
d.line((750,245,750,285), fill=TEAL, width=3)
d.line((170,285,1325,285), fill=TEAL, width=3)
for x, cardinality in [(170,'1:N'),(465,'1:1'),(760,'1:1'),(1045,'1:1'),(1325,'1:1')]:
    d.line((x,285,x,350), fill=TEAL, width=3)
    d.polygon([(x-6,342),(x+6,342),(x,352)], fill=TEAL)
    d.text((x+8,310), cardinality, font=font(14,True), fill=TEAL)
arrow(d,(170,455),(170,610),BLUE,label='1:N',label_xy=(180,520))
arrow(d,(340,662),(280,662),BLUE,label='1:N',label_xy=(285,635))
arrow(d,(640,662),(580,662),BLUE,label='1:N',label_xy=(585,635))
arrow(d,(760,455),(1070,610),BLUE,label='M:N',label_xy=(895,520))
arrow(d,(1045,455),(1080,610),BLUE,label='M:N',label_xy=(1085,520))
arrow(d,(1200,405),(1190,610),BLUE,label='1:N',label_xy=(1200,520))
arrow(d,(1190,662),(1260,662),BLUE,label='M:N',label_xy=(1190,635))
for title,(x,y,w,h),body in nodes:
    box(d,(x,y),(w,h),title,body,accent=TEAL if title=='StudentUser' else BLUE,
        title_size=16,body_size=13,radius=10)
paragraph(d,(60,770),'CareerRecommendation, StudentReport, and InDemandCareer link to CareerPath through Django many-to-many tables. AssessmentResponse joins one attempt to one question.',font(16),MUTED,1370)
paragraph(d,(60,820),'AssessmentLibraryFile.uploaded_by is optional. Each AssessmentQuestion can have no source file or one source file.',font(16),MUTED,1370)
pages[3] = im


# Appendix A5 — context DFD (external entities only; no internal data store).
im, d = new_page('Data Flow Diagram (DFD) — Context','Appendix A5',
                 'System boundary and external data flows',page_number=6)
box(d,(540,365),(420,235),'CareerPath System',
    'Assessment and results\nCareer-path suggestions\nAcademic forecasts\nJob-market matching\nCounselor reports and QR summaries',
    fill='#EAF2F8',accent=NAVY,title_size=23,body_size=19)
box(d,(55,205),(300,150),'Student','Account details, field choice, answers, path selection',accent=TEAL,title_size=21,body_size=16)
box(d,(55,660),(300,150),'Counselor / Staff','Report actions, notes, assessment files and answer keys',accent=GOLD,title_size=20,body_size=16)
box(d,(1145,395),(300,150),'Public QR Viewer','UUID link request for a read-only results summary',accent=GREEN,title_size=20,body_size=16)
arrow(d,(355,265),(540,420),TEAL,label='account / answers',label_xy=(365,330))
arrow(d,(540,520),(355,325),BLUE,label='questions / results',label_xy=(365,470))
arrow(d,(355,700),(540,550),GOLD,label='files / report updates',label_xy=(365,620))
arrow(d,(540,570),(355,760),BLUE,label='student reports',label_xy=(365,690))
arrow(d,(960,430),(1145,445),GREEN,label='published summary',label_xy=(980,395))
arrow(d,(1145,510),(960,520),GREEN,label='UUID request',label_xy=(990,535))
paragraph(d,(60,875),'The QR viewer does not sign in. CareerPath and in-demand career reference records are stored in the application database and loaded during setup or staff administration.',font(16),MUTED,1370)
pages[5] = im


# Appendix A5 — level 1 data flow for assessment and guidance.
im, d = new_page('Data Flow Diagram (DFD) — Level 1','Appendix A5',
                 'Assessment results and selected-path forecast',page_number=7)
box(d,(45,445),(250,140),'Student','Selects field / path\nsubmits answers',accent=TEAL,title_size=21,body_size=16)
box(d,(400,305),(390,125),'P1. Assess student','Create attempt; present questions; save answers',accent=BLUE,title_size=19,body_size=15)
box(d,(820,305),(300,125),'P2. Build results','Score attempt; generate recommendations',accent=TEAL,title_size=18,body_size=15)
box(d,(820,625),(300,125),'P3. Forecast / match','Use selected path and completed assessment',accent=GREEN,title_size=18,body_size=15)
box(d,(1190,305),(260,155),'D1. Student records','StudentAssessment, AssessmentResponse, SkillProfile, Recommendation, AcademicForecast',fill='#F2F6FA',accent=MUTED,title_size=16,body_size=13)
box(d,(1190,625),(260,155),'D2. Reference data','AssessmentQuestion, CareerPath, InDemandCareer',fill='#F2F6FA',accent=MUTED,title_size=16,body_size=13)
arrow(d,(295,475),(400,365),TEAL,label='field / answers',label_xy=(300,410))
arrow(d,(790,365),(820,365),BLUE,label='complete',label_xy=(770,280))
# Persist attempts and responses on a routed line below the result process.
d.line((600,430,600,485,1320,485),fill=BLUE,width=3)
arrow(d,(1320,485),(1320,460),BLUE)
d.text((850,465),'attempts / responses',font=font(14,True),fill=BLUE)
# Question and career reference reads use separate lanes under the processes.
d.line((650,430,650,535,1320,535),fill=BLUE,width=3)
arrow(d,(1320,535),(1320,625),BLUE,label='questions',label_xy=(1330,570))
d.line((970,430,970,565,1200,565),fill=TEAL,width=3)
arrow(d,(1200,565),(1200,625),TEAL)
d.text((1000,545),'career paths',font=font(14,True),fill=TEAL)
# Results are saved from P2; the P3 process reads completed assessment data
# and writes forecast data to the same student record store. A single
# two-way data-store link keeps the diagram legible.
arrow(d,(1120,360),(1190,360),TEAL)
d.text((1125,280),'results',font=font(14,True),fill=TEAL)
d.line((1190,440,1150,480,1150,670,1120,700),fill=GREEN,width=3)
arrow(d,(1150,670),(1120,700),GREEN)
arrow(d,(1120,715),(1165,675),BLUE)
arrow(d,(1165,675),(1190,455),BLUE)
arrow(d,(820,720),(295,550),GREEN,label='results / forecast / matches',label_xy=(410,660))
paragraph(d,(55,900),'P3 reads completed assessment data and saves its forecast to D1. Counselor reports and public QR viewing are separate flows; the QR view is read-only.',font(15),MUTED,1380)
pages[6] = im


# Appendix A6 — actual entry points and role-based navigation.
im, d = new_page('System Flowchart','Appendix A6','Main entry points and role-based pages',page_number=8)
terminator(d,(730,145),(210,58),'Start')
box(d,(600,220),(260,80),'Home page','Register or sign in',accent=BLUE,title_size=19,body_size=15)
decision(d,(730,365),(230,105),'Sign-in valid?')
decision(d,(730,520),(230,105),'Staff account?')
box(d,(90,690),(420,140),'Counselor dashboard','Student list and reports\nAssessment library\nDjango admin for authorized staff',accent=TEAL,title_size=19,body_size=16)
box(d,(550,690),(390,140),'Student dashboard','Assessment and results\nCareer Paths and Job Market\nAcademic Forecast and QR Profile',accent=BLUE,title_size=18,body_size=15)
box(d,(1120,285),(320,130),'Public QR results','Open UUID link\nRead-only summary; no sign-in',accent=GREEN,title_size=19,body_size=16)
arrow(d,(730,174),(730,220),BLUE)
arrow(d,(730,300),(730,312),BLUE)
arrow(d,(730,417),(730,467),BLUE,label='yes',label_xy=(745,435))
arrow(d,(615,365),(420,365),RED,label='no',label_xy=(500,335))
d.line((420,365,420,260,600,260),fill=RED,width=3)
arrow(d,(500,260),(600,260),RED,label='retry',label_xy=(520,230))
arrow(d,(615,540),(510,690),TEAL,label='yes',label_xy=(535,600))
arrow(d,(845,540),(740,690),BLUE,label='no',label_xy=(800,600))
terminator(d,(1280,165),(250,60),'Scan / open UUID link',fill=GREEN)
arrow(d,(1280,195),(1280,285),GREEN)
paragraph(d,(100,875),'Student and counselor pages require authentication. Counselor views check is_staff. Public QR results use a UUID route and do not require login.',font(16),MUTED,1300)
pages[7] = im


# Appendix A7 — start_assessment request and response logic.
im, d = new_page('Program Flowchart — start_assessment','Appendix A7',
                 'Attempt, question, answer, and completion logic',page_number=9)
terminator(d,(750,150),(190,56),'Request')
decision(d,(750,245),(250,95),'New attempt?')
box(d,(65,335),(400,105),'Create fresh attempt','Abandon same-field in-progress attempt; save new attempt',accent=TEAL,title_size=17,body_size=14)
box(d,(1035,335),(400,105),'Resume attempt','Find latest in-progress attempt',accent=BLUE,title_size=17,body_size=14)
decision(d,(750,485),(255,95),'Category assigned?')
box(d,(65,585),(400,105),'Show category form','Valid POST saves category and redirects',accent=GOLD,title_size=17,body_size=14)
box(d,(545,585),(410,105),'Build question pool','Active file + matching general questions; dedupe and randomize',accent=BLUE,title_size=17,body_size=14)
decision(d,(750,755),(250,95),'Unanswered question?')
box(d,(1035,670),(400,115),'Render / validate question','GET displays saved answer; valid POST saves response',accent=TEAL,title_size=17,body_size=14)
box(d,(545,875),(410,90),'Complete attempt','Mark complete, calculate score, generate recommendations, show results',accent=GREEN,title_size=16,body_size=13)
arrow(d,(750,178),(750,198),BLUE)
arrow(d,(625,245),(465,385),TEAL,label='yes',label_xy=(520,295))
arrow(d,(875,245),(1035,385),BLUE,label='no',label_xy=(950,295))
arrow(d,(465,385),(620,485),TEAL)
arrow(d,(1035,385),(880,485),BLUE)
arrow(d,(620,485),(465,640),GOLD,label='no',label_xy=(520,540))
arrow(d,(750,533),(750,585),BLUE,label='yes',label_xy=(765,550))
arrow(d,(465,640),(545,640),GOLD,label='saved field',label_xy=(470,560))
arrow(d,(750,690),(750,707),BLUE)
arrow(d,(875,755),(1035,725),TEAL,label='yes',label_xy=(935,720))
arrow(d,(750,803),(750,875),GREEN,label='no',label_xy=(765,835))
# After saving a response, the view redirects and loads the question pool again.
d.line((1235,785,1455,785,1455,555,955,555),fill=GREEN,width=3)
arrow(d,(955,555),(955,585),GREEN,label='redirect / next question',label_xy=(1100,525))
paragraph(d,(65,965),'Requested questions can be revisited. Otherwise, the configured selector chooses the next unanswered question for the field. An abandon POST marks the attempt abandoned and returns to the dashboard.',font(14),MUTED,1370)
pages[8] = im


# Appendix A9 — role-specific use cases.
im, d = new_page('Use Case Diagram','Appendix A9','Student, counselor/staff, and public QR viewer',page_number=11)
d.rounded_rectangle((385,150,1450,925),radius=22,fill='#F0F5FA',outline=BLUE,width=3)
d.text((420,170),'CareerPath System',font=font(22,True),fill=NAVY)
actor(d,180,285,'Student')
actor(d,180,575,'Counselor / Staff')
actor(d,180,825,'Public QR Viewer')
cases=[('Register / sign in',660,265),('Complete assessment and view results',1050,265),
       ('Explore career paths and job matches',660,435),('Create academic forecast',1050,435),
       ('View / share QR profile',660,605),('Review students and update reports',1050,605),
       ('Manage assessment library',1050,775),('View public QR summary',660,815)]
for text_value,x,y in cases:
    d.ellipse((x-175,y-42,x+175,y+42),fill=WHITE,outline=TEAL,width=3)
    lines=wrap_lines(d,text_value,font(16,True),300)
    d.multiline_text((x,y),'\n'.join(lines),font=font(16,True),fill=INK,anchor='mm',align='center',spacing=2)
for start,end in [((220,270),(485,265)),((220,285),(875,265)),((220,300),(485,435)),
                  ((220,310),(875,435)),((220,325),(485,605)),((220,565),(875,605)),
                  ((220,590),(875,775)),((220,815),(485,815))]:
    d.line((start[0],start[1],end[0],end[1]),fill=MUTED,width=2)
paragraph(d,(420,875),'Counselor features require a signed-in is_staff account. Public QR viewing is read-only and uses a UUID link.',font(16),MUTED,980)
pages[10]=im


# Appendix A11 — the core student assessment activity.
im, d = new_page('Activity Diagram','Appendix A11','Student assessment from sign-in to results',page_number=13)
terminator(d,(750,150),(72,52),'Start')
box(d,(590,195),(320,72),'Sign in / open dashboard','',accent=BLUE,title_size=18)
box(d,(590,305),(320,78),'Choose college field','Create or resume attempt',accent=TEAL,title_size=18,body_size=15)
box(d,(590,425),(320,85),'Answer and submit','Validate response and save',accent=BLUE,title_size=18,body_size=15)
decision(d,(750,565),(260,100),'Questions remain?')
box(d,(590,685),(320,82),'Complete assessment','Calculate score and recommendations',accent=GREEN,title_size=18,body_size=15)
box(d,(590,810),(320,72),'Review results','',accent=BLUE,title_size=18)
terminator(d,(750,940),(72,48),'End',fill=INK)
arrow(d,(750,176),(750,195),BLUE)
arrow(d,(750,267),(750,305),BLUE)
arrow(d,(750,383),(750,425),BLUE)
arrow(d,(750,510),(750,515),BLUE)
arrow(d,(620,565),(590,468),TEAL,label='yes',label_xy=(505,520))
arrow(d,(750,615),(750,685),GREEN,label='no',label_xy=(765,645))
arrow(d,(750,767),(750,810),BLUE)
arrow(d,(750,882),(750,916),INK)
paragraph(d,(60,965),'Students can open Career Paths, Job Market, Academic Forecast, and QR Profile separately from the dashboard. Forecast generation requires a completed assessment for the selected field.',font(15),MUTED,1370)
pages[12]=im


# Appendix A12 — numbered messages among application components.
im, d = new_page('Communication Diagram','Appendix A12','Assessment object messages',page_number=14)
comm_nodes=[
    ('Student',(50,250,230,125),'Chooses field; submits answers'),
    ('Browser / template',(365,250,285,125),'Displays forms and results'),
    ('Assessment view',(735,250,285,125),'start_assessment'),
    ('Models / SQLite',(1105,250,330,125),'Attempts, questions, responses'),
    ('Scoring / recommendations',(735,650,380,125),'Scores and selects paths'),
]
for title,(x,y,w,h),body in comm_nodes:
    box(d,(x,y),(w,h),title,body,accent=TEAL if 'SQLite' in title else BLUE,title_size=16,body_size=14)
arrow(d,(280,280),(365,280),TEAL,label='1. input',label_xy=(290,220))
arrow(d,(650,280),(735,280),TEAL,label='2. request',label_xy=(660,220))
arrow(d,(1020,280),(1105,280),BLUE,label='3. load / save',label_xy=(1025,220))
arrow(d,(1105,345),(1020,345),BLUE,label='4. data',label_xy=(1035,355))
arrow(d,(875,375),(875,650),GREEN,label='5. score',label_xy=(890,490))
arrow(d,(1115,710),(1270,375),GREEN,label='6. save results',label_xy=(1150,530))
arrow(d,(735,345),(650,345),GREEN,label='7. render',label_xy=(660,355))
paragraph(d,(70,875),'The assessment view coordinates reads and writes. After the final unanswered question, scoring and recommendation logic runs before the browser shows results.',font(16),MUTED,1360)
pages[13]=im


# Appendix A13 — one attempt from category choice through the result redirect.
im, d = new_page('Sequence Diagram','Appendix A13','One attempt from category choice to results',page_number=15)
actors=[('Student',135),('Browser',430),('start_assessment view',735),('Models / SQLite',1040),('Scoring / recommendations',1360)]
top,bottom=185,920
for name,x in actors:
    d.rounded_rectangle((x-100,top-30,x+100,top+42),radius=12,fill=NAVY)
    lines=wrap_lines(d,name,font(15,True),180)
    d.multiline_text((x,top+6),'\n'.join(lines),font=font(15,True),fill=WHITE,anchor='mm',align='center',spacing=1)
    d.line((x,top+42,x,bottom),fill='#7E94AA',width=2)
events=[
    (260,0,1,'1. choose field'),(310,1,2,'2. GET assessment/start'),
    (360,2,3,'3. create / resume attempt'),(410,2,3,'4. load questions / saved responses'),
    (460,2,1,'5. render question'),(520,0,1,'6. submit answer'),
    (570,1,2,'7. POST answer'),(620,2,3,'8. validate and save response'),
    (670,2,1,'9. redirect to next question'),
    (730,2,3,'10. no unanswered question; complete and score'),
    (785,2,4,'11. generate recommendations'),
    (835,4,3,'12. save recommendation / profile'),
    (885,2,1,'13. redirect to results'),
]
for y,aidx,bidx,message in events:
    x1,x2=actors[aidx][1],actors[bidx][1]
    arrow(d,(x1,y),(x2,y),TEAL if aidx<bidx else BLUE,width=2)
    d.text((min(x1,x2)+10,y-20),message,font=font(13,aidx<bidx),fill=INK)
paragraph(d,(60,955),'Steps 6–9 repeat while unanswered questions remain. An abandon action instead marks the attempt abandoned and returns to the dashboard.',font(14),MUTED,1380)
pages[14]=im


out=Path(source['OUT'])
pages[0].save(out,'PDF',save_all=True,append_images=pages[1:],resolution=144.0,quality=90,optimize=True)
print(f'Updated {out} with corrected diagrams ({len(pages)} pages; {out.stat().st_size:,} bytes)')
