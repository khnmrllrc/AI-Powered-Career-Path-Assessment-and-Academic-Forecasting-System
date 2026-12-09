from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math


OUT = Path(__file__).resolve().parent / 'IT_Capstone_2_System_Appendices_Complete.pdf'
W, H = 1500, 1050
NAVY = '#17365D'
BLUE = '#2869A6'
TEAL = '#138A91'
PALE = '#EAF2F8'
INK = '#243447'
MUTED = '#5B6B7A'
GOLD = '#F2B544'
GREEN = '#26846A'
RED = '#B74747'
WHITE = '#FFFFFF'
LINE = '#B6C7D8'

FONT_DIR = Path('C:/Windows/Fonts')
FONT = str(FONT_DIR / 'arial.ttf')
FONT_BOLD = str(FONT_DIR / 'arialbd.ttf')
FONT_ITALIC = str(FONT_DIR / 'ariali.ttf')


def font(size, bold=False, italic=False):
    path = FONT_BOLD if bold else FONT_ITALIC if italic else FONT
    return ImageFont.truetype(path, size)


def wrap_lines(draw, text, fnt, max_width):
    output = []
    for paragraph in str(text).split('\n'):
        words = paragraph.split()
        if not words:
            output.append('')
            continue
        line = ''
        for word in words:
            candidate = word if not line else line + ' ' + word
            if draw.textbbox((0, 0), candidate, font=fnt)[2] <= max_width:
                line = candidate
            else:
                if line:
                    output.append(line)
                line = word
        output.append(line)
    return output


def paragraph(draw, xy, text, fnt=None, fill=INK, width=1200, spacing=8):
    fnt = fnt or font(24)
    x, y = xy
    lines = wrap_lines(draw, text, fnt, width)
    line_h = fnt.size + spacing
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += line_h
    return y


def new_page(title, appendix, subtitle='', page_number=None):
    im = Image.new('RGB', (W, H), '#F7F9FC')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 112), fill=NAVY)
    d.text((56, 22), appendix.upper(), font=font(20, True), fill=GOLD)
    d.text((56, 49), title, font=font(36, True), fill=WHITE)
    if subtitle:
        d.text((W - 60, 67), subtitle, font=font(17), fill='#DDE9F4', anchor='ra')
    d.line((55, H - 58, W - 55, H - 58), fill=LINE, width=2)
    d.text((56, H - 45), 'AI-Powered Career Path Assessment and Academic Forecasting System', font=font(16), fill=MUTED)
    page_number = page_number or len(PAGES) + 1
    d.text((W - 56, H - 45), f'Appendices  |  {page_number}', font=font(16), fill=MUTED, anchor='ra')
    return im, d


def box(draw, xy, wh, title, body='', fill=WHITE, accent=BLUE, title_size=22, body_size=17, radius=16):
    x, y = xy
    w, h = wh
    draw.rounded_rectangle((x, y, x+w, y+h), radius=radius, fill=fill, outline=LINE, width=2)
    draw.rounded_rectangle((x, y, x+w, y+42), radius=radius, fill=accent)
    draw.rectangle((x, y+25, x+w, y+42), fill=accent)
    draw.text((x+14, y+8), title, font=font(title_size, True), fill=WHITE)
    if body:
        paragraph(draw, (x+14, y+54), body, font(body_size), INK, w-28, 4)
    return (x, y, x+w, y+h)


def arrow(draw, start, end, color=BLUE, width=4, label=None, label_xy=None, dashed=False):
    x1, y1 = start
    x2, y2 = end
    if dashed:
        dx, dy = x2-x1, y2-y1
        dist = max(1, math.hypot(dx, dy))
        ux, uy = dx/dist, dy/dist
        pos = 0
        while pos < dist-12:
            endpos = min(pos+13, dist-12)
            draw.line((x1+ux*pos, y1+uy*pos, x1+ux*endpos, y1+uy*endpos), fill=color, width=width)
            pos += 23
    else:
        draw.line((x1, y1, x2, y2), fill=color, width=width)
    angle = math.atan2(y2-y1, x2-x1)
    size = 14
    p1 = (x2, y2)
    p2 = (x2-size*math.cos(angle-0.48), y2-size*math.sin(angle-0.48))
    p3 = (x2-size*math.cos(angle+0.48), y2-size*math.sin(angle+0.48))
    draw.polygon([p1, p2, p3], fill=color)
    if label:
        lx, ly = label_xy or ((x1+x2)//2, (y1+y2)//2)
        bb = draw.textbbox((lx, ly), label, font=font(15, True))
        draw.rounded_rectangle((bb[0]-5, bb[1]-3, bb[2]+5, bb[3]+3), radius=5, fill='#F7F9FC')
        draw.text((lx, ly), label, font=font(15, True), fill=color)


def bullet_list(draw, x, y, items, width=1320, size=23, gap=12, color=INK, bullet=TEAL):
    fnt = font(size)
    for item in items:
        draw.ellipse((x, y+10, x+12, y+22), fill=bullet)
        y = paragraph(draw, (x+28, y), item, fnt, color, width-28, 5) + gap
    return y


def table(draw, x, y, widths, headers, rows, row_h=54, font_size=18, header_h=48):
    total = sum(widths)
    draw.rounded_rectangle((x, y, x+total, y+header_h), radius=9, fill=NAVY)
    cx = x
    for w, htext in zip(widths, headers):
        draw.text((cx+10, y+12), htext, font=font(font_size, True), fill=WHITE)
        cx += w
    yy = y + header_h
    for idx, row in enumerate(rows):
        bg = WHITE if idx % 2 == 0 else '#EEF3F8'
        draw.rectangle((x, yy, x+total, yy+row_h), fill=bg, outline=LINE, width=1)
        cx = x
        for w, value in zip(widths, row):
            lines = wrap_lines(draw, value, font(font_size), w-18)
            draw.multiline_text((cx+9, yy+7), '\n'.join(lines[:2]), font=font(font_size), fill=INK, spacing=2)
            cx += w
        yy += row_h
    return yy


PAGES = []


# Cover and document basis
im = Image.new('RGB', (W, H), '#F7F9FC')
d = ImageDraw.Draw(im)
d.rectangle((0, 0, W, 27), fill=TEAL)
d.rounded_rectangle((90, 90, W-90, H-105), radius=32, fill=WHITE, outline=LINE, width=3)
d.text((150, 170), 'IT CAPSTONE PROJECT 2', font=font(25, True), fill=TEAL)
paragraph(d, (150, 230), 'System Appendices and Architecture Diagrams', font(49, True), NAVY, 1180, 7)
paragraph(d, (150, 355), 'AI-Powered Career Path Assessment and Academic Forecasting System', font(31, True), INK, 1170, 8)
d.line((150, 475, 1280, 475), fill=GOLD, width=5)
paragraph(d, (150, 515), 'System design, database structure, workflows, and user guidance', font(24), MUTED, 1130, 9)
box(d, (150, 650), (1130, 125), 'Appendices included', 'Gantt Chart  |  Requirements  |  ERD  |  Database Structure  |  DFD  |  System and Program Flowcharts  |  Cost-Benefit  |  Use Case  |  User Manual  |  Activity  |  Communication  |  Sequence', accent=TEAL, body_size=20)
paragraph(d, (150, 825), 'IT Capstone Project 2 — Appendices', font(18, italic=True), MUTED, 1150, 5)
PAGES.append(im)


# Appendix A1 - Gantt Chart
im, d = new_page('Gantt Chart', 'Appendix A1', 'Proposed 16-week implementation plan')
paragraph(d, (60, 140), 'Planning baseline only; confirm dates against the team’s project log.', font(21), MUTED, 1370)
tasks = [
    ('Requirements and scope', 1, 2), ('System design and diagrams', 3, 4),
    ('Data model and database', 5, 6), ('Core Django implementation', 7, 10),
    ('Assessment and recommendations', 9, 11), ('Forecast and job matching', 10, 12),
    ('Integration and review', 12, 13), ('Documentation and user manual', 13, 15),
    ('Deployment and handover', 16, 16),
]
x0, y0, labelw, cw = 355, 265, 290, 50
for week in range(1, 17):
    xx = x0 + labelw + (week-1)*cw
    d.text((xx+17, y0-42), str(week), font=font(16, True), fill=NAVY)
    d.line((xx, y0-8, xx, y0+len(tasks)*64), fill='#DCE5EE', width=1)
d.text((x0+labelw, y0-78), 'WEEK OF PROJECT', font=font(16, True), fill=MUTED)
for i, (name, start, end) in enumerate(tasks):
    yy = y0+i*64
    d.text((x0, yy+12), name, font=font(18, True), fill=INK)
    d.rounded_rectangle((x0+labelw, yy+7, x0+labelw+16*cw, yy+51), radius=7, fill='#E8EEF5')
    bx = x0+labelw+(start-1)*cw+4
    ex = x0+labelw+end*cw-4
    d.rounded_rectangle((bx, yy+7, ex, yy+51), radius=7, fill=[BLUE,TEAL,GREEN,GOLD,BLUE,TEAL,NAVY,BLUE,GREEN][i])
    d.text((bx+10, yy+13), f'W{start}' if start == end else f'W{start}–{end}', font=font(16, True), fill=WHITE if i != 3 else NAVY)
    d.line((x0, yy+58, x0+labelw+16*cw, yy+58), fill=LINE, width=1)
box(d, (60, 870), (1380, 95), 'Milestone checkpoints', 'Design approved after Week 4  •  Core features integrated by Week 13  •  Documentation and deployment handover by Week 16', accent=TEAL, title_size=18, body_size=18)
PAGES.append(im)


# Appendix A2 - Requirements
im, d = new_page('Hardware and Software Requirements', 'Appendix A2', 'Code facts and recommended operating baseline')
table(d, 60, 155, [235, 555, 555], ['Area', 'System specification', 'Recommended baseline'], [
    ('Application', 'Django 5.2.13; Python 3.11+ (README); custom app: career', 'Python 3.11+; install careerpath/requirements.txt'),
    ('Database', 'SQLite backend; careerpath/db.sqlite3', 'SQLite for small deployment; scheduled backups and persistent storage'),
    ('Frontend', 'Django templates; Bootstrap 5.3.3; Font Awesome 6.4.0', 'Current Chrome, Edge, Firefox, or Safari; responsive display'),
    ('Python packages', 'Pillow, qrcode, python-decouple, pypdf, sqlparse, tzdata', 'Use pinned versions from careerpath/requirements.txt'),
    ('Server', 'Project docs describe PythonAnywhere deployment; settings use WSGI/ASGI', 'Linux host, 2 vCPU, 2 GB RAM, 20 GB persistent storage for small pilot'),
    ('Student device', 'Browser-based; no native mobile app in routes/templates', 'Smartphone or PC, 4 GB RAM, modern browser, stable internet'),
    ('Counselor device', 'Staff-protected counselor routes and admin upload screens', 'PC/laptop, modern browser, secure staff account'),
], row_h=83, font_size=17)
paragraph(d, (65, 825), 'Baseline server/device figures are planning recommendations, not measured production sizing. Actual hosting requirements depend on concurrent users, uploaded assessment files, retention, and backup policy.', font(18, italic=True), MUTED, 1360)
PAGES.append(im)


# Appendix A3 - ERD
im, d = new_page('Entity Relationship Diagram (ERD)', 'Appendix A3', 'Entities and cardinalities match career/models.py')
nodes = {
    'StudentUser': (570, 150, 360, 125, 'PK id\nstudent_id, username, email, qr_code'),
    'StudentAssessment': (60, 360, 340, 125, 'PK id  |  FK student_id\ncareer_category, status, total_score'),
    'StudentSkillProfile': (430, 360, 310, 125, 'PK id  |  FK student_id (unique)\nskills, strengths, weaknesses'),
    'CareerRecommendation': (770, 360, 340, 125, 'PK id  |  FK student_id (unique)\ncompatibility_score, generated_at'),
    'StudentReport': (1140, 360, 300, 125, 'PK id  |  FK student_id (unique)\nassessment_score, notes, is_flagged'),
    'AssessmentResponse': (60, 585, 340, 125, 'PK id  |  FK assessment_id\nFK question_id  |  unique pair'),
    'AcademicForecast': (430, 585, 310, 125, 'PK id  |  FK student_id (unique)\nFK selected_career_path_id'),
    'CareerPath': (770, 585, 340, 125, 'PK id  |  name (unique)\ncategory, required_skills, courses'),
    'InDemandCareer': (1140, 585, 300, 125, 'PK id  |  rank (unique)\ntitle, required_skills, growth'),
    'AssessmentQuestion': (250, 810, 340, 125, 'PK id  |  FK source_file_id (nullable)\nquestion_type, category, options'),
    'AssessmentLibraryFile': (650, 810, 340, 125, 'PK id  |  FK uploaded_by_id (nullable)\ncourse_category, file, answer_key'),
}
# Relationship connectors are drawn behind the entity boxes.
arrow(d, (750, 275), (230, 360), TEAL, label='1:N', label_xy=(430, 300))
arrow(d, (750, 275), (585, 360), TEAL, label='1:1', label_xy=(625, 305))
arrow(d, (750, 275), (930, 360), TEAL, label='1:1', label_xy=(850, 305))
arrow(d, (750, 275), (1285, 360), TEAL, label='1:1', label_xy=(1040, 305))
arrow(d, (230, 485), (230, 585), BLUE, label='1:N', label_xy=(240, 520))
arrow(d, (420, 810), (385, 710), BLUE, label='1:N', label_xy=(392, 755))
arrow(d, (650, 870), (590, 870), BLUE, label='1:N', label_xy=(605, 845))
arrow(d, (940, 485), (940, 585), BLUE, label='M:N', label_xy=(950, 520))
arrow(d, (770, 650), (740, 650), BLUE, label='1:N', label_xy=(742, 625))
arrow(d, (1110, 635), (1140, 635), BLUE, label='M:N', label_xy=(1112, 610))
arrow(d, (1140, 465), (1110, 590), BLUE, label='M:N', label_xy=(1115, 520))
for name, (x, y, w, h, body) in nodes.items():
    color = TEAL if name == 'StudentUser' else BLUE
    box(d, (x, y), (w, h), name, body, accent=color, title_size=19, body_size=16, radius=12)
paragraph(d, (60, 970), 'M:N relations use Django through tables: careerrecommendation_career_paths, studentreport_recommended_paths, and indemandcareer_related_careers.', font(15), MUTED, 1370)
PAGES.append(im)


# Appendix A4 - Database structure
im, d = new_page('Database Structure', 'Appendix A4', 'SQLite table names verified from careerpath/db.sqlite3')
table(d, 55, 145, [310, 510, 520], ['Django table', 'Primary fields / purpose', 'Key relationship'], [
    ('career_studentuser', 'id, student_id, username, email, qr_code, is_staff', 'Root user entity; auth groups/permissions M:N'),
    ('career_studentassessment', 'id, career_category, exam_level, status, scores, dates', 'FK student_id → StudentUser; one user has many attempts'),
    ('career_assessmentquestion', 'id, question_text, type, category, options, answer, order', 'FK source_file_id → AssessmentLibraryFile (nullable)'),
    ('career_assessmentresponse', 'id, selected_option, points_earned', 'FK assessment_id and question_id; unique pair'),
    ('career_assessmentlibraryfile', 'id, title, category, file, answer_key, active, dates', 'FK uploaded_by_id → StudentUser (nullable)'),
    ('career_careerpath', 'id, name, category, skills, courses, success_rate', 'Referenced by forecasts and M:N recommendation/report links'),
    ('career_careerrecommendation', 'id, recommendation_text, compatibility_score, dates', 'OneToOne student_id; M:N paths via through table'),
    ('career_academicforecast', 'id, predicted_success_rate, improvement_areas, subjects', 'OneToOne student_id; FK selected_career_path_id nullable'),
    ('career_indemandcareer', 'id, rank, title, salary, growth, required_skills', 'M:N CareerPath through related-careers table'),
    ('career_studentskillprofile', 'id, skills, strengths, weaknesses, last_updated', 'OneToOne student_id'),
    ('career_studentreport', 'id, assessment_score, notes, flagged, timestamps', 'OneToOne student_id; M:N recommended paths'),
], row_h=62, font_size=15, header_h=44)
paragraph(d, (60, 930), 'Django also creates auth_*, django_content_type, django_migrations, django_session, and career_* M:N intermediary tables. SQLite uses integer primary keys in this deployed database.', font(17), MUTED, 1360)
PAGES.append(im)


# Appendix A5 - DFD Context
im, d = new_page('Data Flow Diagram (DFD) — Context', 'Appendix A5', 'Level 0: system boundary and external entities')
box(d, (570, 390), (360, 200), 'CareerPath System', 'Assessment • recommendations\nacademic forecast • job matching\ncounselor reports • QR results', fill='#EAF2F8', accent=NAVY, title_size=25, body_size=21)
box(d, (65, 220), (300, 140), 'Student', 'Registration, credentials, answers, course choice', accent=TEAL, title_size=23)
box(d, (65, 650), (300, 140), 'Counselor / Staff', 'Assessment files, answer keys, review actions, notes', accent=GOLD, title_size=22)
box(d, (1130, 220), (300, 140), 'Public QR Viewer', 'QR link request; views published student summary', accent=GREEN, title_size=22)
box(d, (1130, 650), (300, 140), 'Market Data Maintainer', 'In-demand career data and required skills', accent=BLUE, title_size=21)
arrow(d, (365, 275), (570, 435), TEAL, label='Account, answers, selections', label_xy=(365, 340))
arrow(d, (570, 500), (365, 730), BLUE, label='Progress, results, forecasts', label_xy=(365, 570))
arrow(d, (930, 435), (1130, 275), GREEN, label='QR summary response', label_xy=(970, 330))
arrow(d, (1130, 330), (930, 455), GREEN, label='QR results request', label_xy=(970, 405))
arrow(d, (365, 700), (570, 540), GOLD, label='Question assets, review notes', label_xy=(385, 625))
arrow(d, (930, 540), (1130, 730), BLUE, label='Ranked career records', label_xy=(960, 650))
arrow(d, (1130, 700), (930, 520), BLUE, label='Career descriptions and skills', label_xy=(960, 580))
box(d, (510, 800), (480, 115), 'Persistent data store', 'SQLite: StudentUser, StudentAssessment, responses, CareerPath, forecasts, reports', accent=TEAL, title_size=20, body_size=17)
arrow(d, (700, 590), (700, 800), NAVY, label='Read / write records', label_xy=(715, 695))
PAGES.append(im)


# Appendix A5 - DFD Level 1
im, d = new_page('Data Flow Diagram (DFD) — Level 1', 'Appendix A5', 'Core student assessment and prediction flow')
box(d, (60, 445), (260, 140), 'Student', 'Credentials, course choice, answers; receives progress and suggestions', accent=TEAL, title_size=22, body_size=17)
box(d, (420, 145), (390, 105), '1. Authenticate', 'login_view / register_view', accent=BLUE, title_size=20, body_size=17)
box(d, (420, 350), (390, 125), '2. Take Assessment', 'start_assessment\nselect category, load questions, save answers', accent=TEAL, title_size=20, body_size=17)
box(d, (420, 575), (390, 125), '3. Score and Recommend', 'calculate_assessment_score\ngenerate_career_recommendations', accent=GREEN, title_size=19, body_size=17)
box(d, (420, 800), (390, 115), '4. Forecast and Job Match', 'academic_forecast / job_market_matching', accent=GOLD, title_size=19, body_size=17)
stores = [
    ('D1 StudentUser', 'credentials and access roles', (1030, 145), 100),
    ('D2 Question Library', 'AssessmentQuestion, AssessmentLibraryFile; active questions and answer key', (1030, 300), 100),
    ('D3 Attempts and Answers', 'StudentAssessment, AssessmentResponse; status, selected answers, points', (1030, 455), 110),
    ('D4 CareerPath', 'required skills and recommended courses', (1030, 620), 100),
    ('D5 Recommendations / Forecasts', 'CareerRecommendation, AcademicForecast; paths, score, improvement areas', (1030, 790), 115),
]
# Main process sequence
arrow(d, (615, 250), (615, 350), BLUE, label='authenticated session', label_xy=(630, 290))
arrow(d, (615, 475), (615, 575), TEAL, label='completed answers', label_xy=(630, 515))
arrow(d, (615, 700), (615, 800), GREEN, label='score and skill evidence', label_xy=(630, 740))
# Student inputs and returned outputs
arrow(d, (320, 480), (420, 405), TEAL, label='course and answers', label_xy=(325, 420))
arrow(d, (420, 860), (320, 550), BLUE, label='results and suggestions', label_xy=(330, 720))
# Persisted data flows are laid out on the right to keep each link readable.
arrow(d, (810, 195), (1030, 195), BLUE, label='account data', label_xy=(850, 165))
arrow(d, (810, 385), (1030, 350), TEAL, label='read questions', label_xy=(855, 330))
arrow(d, (810, 440), (1030, 495), TEAL, label='write attempt / answers', label_xy=(830, 475))
arrow(d, (810, 625), (1030, 510), GREEN, label='read responses', label_xy=(850, 565))
arrow(d, (810, 655), (1030, 670), GREEN, label='read career skills', label_xy=(850, 650))
arrow(d, (810, 680), (1030, 820), GREEN, label='save recommendation', label_xy=(850, 735))
arrow(d, (810, 850), (1030, 860), GOLD, label='save forecast', label_xy=(850, 825))
for name, body, (x, y), height in stores:
    box(d, (x, y), (390, height), name, body, fill='#F2F6FA', accent=MUTED, title_size=17, body_size=16)
PAGES.append(im)


# Appendix A6 - System flowchart
im, d = new_page('System Flowchart', 'Appendix A6', 'High-level application navigation')
box(d, (600, 145), (300, 85), 'Start', 'Open system', accent=NAVY, title_size=23, body_size=16)
box(d, (600, 285), (300, 95), 'Authentication', 'login_view / register_view', accent=BLUE, title_size=22, body_size=17)
box(d, (600, 445), (300, 95), 'Role check', 'is_staff?', accent=GOLD, title_size=22, body_size=18)
box(d, (100, 645), (340, 120), 'Counselor Dashboard', 'counselor_dashboard\nstudents_list • student_report\nassessment_tests_admin', accent=TEAL, title_size=20, body_size=16)
box(d, (560, 645), (340, 120), 'Student Dashboard', 'dashboard\nassessment_history • status', accent=BLUE, title_size=20, body_size=16)
box(d, (1030, 645), (340, 120), 'Public QR Results', 'public_assessment_results\nUUID link; no login required', accent=GREEN, title_size=20, body_size=16)
box(d, (560, 840), (340, 90), 'Student features', 'Assessment • Career Paths • Forecast • Job Market', accent=NAVY, title_size=19, body_size=16)
arrow(d, (750, 230), (750, 285), BLUE)
arrow(d, (750, 380), (750, 445), BLUE)
arrow(d, (650, 540), (270, 645), TEAL, label='staff', label_xy=(440, 580))
arrow(d, (750, 540), (730, 645), BLUE, label='student', label_xy=(770, 575))
arrow(d, (730, 765), (730, 840), BLUE)
arrow(d, (440, 705), (560, 705), TEAL, label='monitor/manage', label_xy=(435, 675))
d.line((900, 190, 1450, 190, 1450, 705), fill=GREEN, width=3)
arrow(d, (1450, 705), (1370, 705), GREEN, label='public UUID link', label_xy=(1340, 240), dashed=True)
PAGES.append(im)


# Appendix A7 - Program flowchart
im, d = new_page('Program Flowchart — start_assessment', 'Appendix A7', 'Question selection, save, and completion logic')
box(d, (570, 140), (360, 82), 'Request begins', 'GET or POST /assessment/start/', accent=NAVY, title_size=21, body_size=16)
box(d, (570, 265), (360, 88), 'New attempt?', 'GET new=1 with category', accent=GOLD, title_size=20, body_size=17)
box(d, (80, 430), (350, 95), 'Create attempt', 'Mark same-course in-progress attempt abandoned; create StudentAssessment', accent=TEAL, title_size=20, body_size=16)
box(d, (570, 430), (360, 95), 'Select / resume attempt', 'Find current in-progress StudentAssessment', accent=BLUE, title_size=19, body_size=16)
box(d, (1060, 430), (350, 95), 'Load question pool', 'get_assessment_questions_for_category\nget_randomized_assessment_questions', accent=BLUE, title_size=17, body_size=15)
box(d, (570, 600), (360, 90), 'Choose question', 'Requested question or adaptive next question', accent=TEAL, title_size=20, body_size=16)
box(d, (1060, 600), (350, 90), 'Question available?', 'Candidate returned by adaptive selector', accent=GOLD, title_size=20, body_size=16)
box(d, (570, 790), (360, 95), 'Render / validate answer', 'AssessmentQuestionForm', accent=BLUE, title_size=19, body_size=17)
box(d, (1060, 790), (350, 95), 'Save response', 'AssessmentResponse.update_or_create', accent=GREEN, title_size=19, body_size=16)
box(d, (80, 790), (350, 95), 'Complete & recommend', 'calculate_assessment_score\ngenerate_career_recommendations', accent=GREEN, title_size=18, body_size=16)
arrow(d, (750, 222), (750, 265), BLUE)
arrow(d, (570, 310), (430, 470), TEAL, label='yes', label_xy=(480, 365))
arrow(d, (750, 353), (750, 430), BLUE, label='no', label_xy=(765, 385))
arrow(d, (430, 478), (570, 478), TEAL)
arrow(d, (930, 478), (1060, 478), BLUE)
arrow(d, (1235, 525), (1235, 600), BLUE)
arrow(d, (930, 645), (1060, 645), BLUE, label='candidate', label_xy=(955, 615))
arrow(d, (1060, 645), (930, 837), GREEN, label='yes', label_xy=(970, 700))
d.line((1235, 690, 1235, 945, 430, 945), fill=GREEN, width=4)
arrow(d, (430, 945), (430, 885), GREEN, label='no', label_xy=(1170, 715))
arrow(d, (930, 837), (1060, 837), GREEN, label='valid', label_xy=(970, 805))
arrow(d, (1060, 820), (920, 650), GREEN, label='redirect / next question', label_xy=(960, 735))
PAGES.append(im)


# Appendix A8 - Cost benefit
im, d = new_page('Cost-Benefit Analysis', 'Appendix A8', 'Five-year financial projection (PHP)')
paragraph(d, (60, 140), 'Projection based on the development, operating cost, and benefit assumptions listed below.', font(20), MUTED, 1370)
table(d, 60, 230, [350, 300, 300, 300], ['Assumption', 'Amount / rule', 'Basis', 'Notes'], [
    ('Initial development and rollout', '₱150,000 one-time', 'Estimated project cost', 'Analysis, build, setup, handover'),
    ('Annual hosting and domain', '₱18,000 / year', '₱1,500 monthly estimate', 'Small pilot deployment'),
    ('Annual maintenance/support', '₱12,000 / year', '₱1,000 monthly estimate', 'Updates, backups, issue response'),
    ('Year 1 quantified benefit', '₱80,000', 'Staff time and paper/process savings', 'Confirm using school data'),
    ('Benefit growth', '10% / year', 'Planning assumption', 'Benefit escalates annually'),
], row_h=65, font_size=17)
costs = [180000, 30000, 30000, 30000, 30000]
benefits = [80000, 88000, 96800, 106480, 117128]
net = [b-c for b,c in zip(benefits,costs)]
cumulative = []
run = 0
for n in net:
    run += n
    cumulative.append(run)
rows = []
for i in range(5):
    rows.append((f'Year {i+1}', f'₱{benefits[i]:,.0f}', f'₱{costs[i]:,.0f}', f'₱{net[i]:,.0f}', f'₱{cumulative[i]:,.0f}'))
table(d, 60, 650, [200, 270, 270, 270, 340], ['Year', 'Benefits', 'Annual costs', 'Net annual', 'Cumulative net*'], rows, row_h=48, font_size=17, header_h=44)
paragraph(d, (65, 940), '*Year 1 cost includes ₱150,000 setup plus operations. Cumulative net sums annual net cash flows; no discount, inflation, tax, or residual value is included. Estimated payback: Year 3.', font(15, italic=True), MUTED, 1360)
PAGES.append(im)


# Appendix A9 - Use cases
im, d = new_page('Use Case Diagram', 'Appendix A9', 'Actors and use cases based on career/urls.py and access decorators')
d.rounded_rectangle((340, 160, 1450, 915), radius=22, fill='#F0F5FA', outline=BLUE, width=3)
d.text((375, 177), 'AI-Powered Career Path Assessment and Academic Forecasting System', font=font(21, True), fill=NAVY)
# actor figures
for x, y, name in [(140, 350, 'Student'), (140, 575, 'Counselor / Staff'), (140, 805, 'Public QR Viewer')]:
    d.ellipse((x+36, y, x+72, y+36), outline=INK, width=4)
    d.line((x+54, y+36, x+54, y+105), fill=INK, width=4)
    d.line((x+15, y+58, x+93, y+58), fill=INK, width=4)
    d.line((x+54, y+105, x+20, y+150), fill=INK, width=4)
    d.line((x+54, y+105, x+88, y+150), fill=INK, width=4)
    d.text((x-15, y+160), name, font=font(18, True), fill=NAVY)
usecases = [
    ('Register / log in', 455, 270), ('Take / retake assessment', 760, 270), ('View assessment history/results', 1110, 270),
    ('View all Career Paths', 455, 455), ('View Job Market Matching', 760, 455), ('Generate academic forecast', 1110, 455),
    ('View QR results', 455, 650), ('Manage students / reports', 760, 650), ('Upload assessment library', 1110, 650),
]
for label, x, y in usecases:
    d.ellipse((x-130, y-43, x+130, y+43), fill=WHITE, outline=TEAL, width=3)
    lines = wrap_lines(d, label, font(17, True), 220)
    d.multiline_text((x, y), '\n'.join(lines), font=font(17, True), fill=INK, anchor='mm', align='center', spacing=3)
# associations (simple, intentionally not include every line to avoid crossing)
for a,b in [((235,410),(355,305)),((235,410),(630,270)),((235,410),(980,270)),((235,410),(325,455)),((235,410),(630,455)),((235,410),(980,455)),((235,630),(630,650)),((235,630),(980,650)),((235,855),(430,693))]:
    d.line((a[0], a[1], b[0], b[1]), fill=MUTED, width=2)
paragraph(d, (360, 840), 'Access note: student and counselor features require authentication. Counselor routes check is_staff. Public QR results use the UUID route public_assessment_results.', font(17), MUTED, 1040)
PAGES.append(im)


# Appendix A10 - User manual
im, d = new_page('User Manual', 'Appendix A10', 'Student, counselor, and public QR workflows')
box(d, (60, 150), (670, 760), 'STUDENT QUICK GUIDE', '', accent=BLUE, title_size=24)
student_steps = [
    '1. Open the system and choose Register or Log In. Log in with Student ID, username, or email.',
    '2. From dashboard, open Assessment. Select a course category and answer each question. Your answers save as you continue.',
    '3. Use Previous Question to review an earlier answered item. Choose Leave Assessment to keep the attempt unfinished.',
    '4. Finish every question to complete the attempt. Review score and history on Assessment Results.',
    '5. Open Career Paths to see every available course path. Completed-course results appear first; unassessed courses show Take Assessment.',
    '6. Open Job Market Matching to browse the top 20 careers and required skills. Completed assessment results personalize match suggestions.',
    '7. In Academic Forecast, select a program with a completed assessment. If not assessed, confirm the centered prompt to take that assessment first.',
    '8. Open QR Profile to display/share the public results link. Anyone with the QR URL may view the published summary.',
]
yy = 220
for item in student_steps:
    yy = paragraph(d, (85, yy), item, font(18), INK, 620, 4) + 12
box(d, (770, 150), (670, 355), 'COUNSELOR / STAFF', '', accent=TEAL, title_size=23)
yy = 220
for item in [
    '1. Sign in with a staff account. Staff users are routed to counselor_dashboard.',
    '2. Open Students to review current assessment status and open student_report.',
    '3. Add counselor notes or flag a report, then save.',
    '4. Use Assessment Tests to upload question PDFs and matching answer keys, activate/deactivate files, or remove library entries.',
]:
    yy = paragraph(d, (795, yy), item, font(18), INK, 620, 4) + 7
box(d, (770, 555), (670, 355), 'PUBLIC QR VIEWER', '', accent=GOLD, title_size=23)
paragraph(d, (795, 625), 'Scan the student QR code or open the public_assessment_results URL. This view is read-only and should only be shared with intended viewers. A missing or invalid QR code cannot identify a profile.', font(19), INK, 610, 8)
paragraph(d, (795, 780), 'Route references: start_assessment, assessment_results, view_career_recommendations, job_market_matching, academic_forecast, qr_profile, public_assessment_results, counselor_dashboard, students_list, student_report, assessment_tests_admin.', font(16, italic=True), MUTED, 610, 5)
PAGES.append(im)


# Appendix A11 - Activity diagram
im, d = new_page('Activity Diagram', 'Appendix A11', 'Student assessment to outcome')
box(d, (590, 135), (320, 75), 'Initial node', 'Student logs in', accent=NAVY, title_size=21, body_size=16)
box(d, (590, 255), (320, 85), 'Dashboard', 'Choose Assessment', accent=BLUE, title_size=20)
box(d, (590, 395), (320, 90), 'Select category', 'Create / resume StudentAssessment', accent=TEAL, title_size=19)
box(d, (590, 545), (320, 90), 'Answer question', 'Validate and save AssessmentResponse', accent=BLUE, title_size=19)
box(d, (590, 700), (320, 85), 'More questions?', 'Adaptive next question', accent=GOLD, title_size=19)
box(d, (100, 850), (350, 95), 'Completed assessment', 'Score and generate recommendations', accent=GREEN, title_size=19)
box(d, (575, 850), (350, 95), 'Career Paths / Job Market', 'Show result-based suggestions', accent=TEAL, title_size=18)
box(d, (1050, 850), (350, 95), 'Academic Forecast', 'Select assessed program', accent=BLUE, title_size=19)
arrow(d, (750, 210), (750, 255), BLUE)
arrow(d, (750, 340), (750, 395), BLUE)
arrow(d, (750, 485), (750, 545), TEAL)
arrow(d, (750, 635), (750, 700), BLUE)
arrow(d, (590, 742), (450, 545), TEAL, label='yes', label_xy=(500, 655))
arrow(d, (750, 785), (275, 850), GREEN, label='no', label_xy=(480, 805))
arrow(d, (450, 895), (575, 895), GREEN)
arrow(d, (925, 895), (1050, 895), BLUE)
box(d, (1080, 555), (260, 105), 'Not assessed?', 'Prompt student to complete that category first', accent=GOLD, title_size=18, body_size=16)
arrow(d, (1210, 850), (1210, 660), GOLD, label='selected course has no result', label_xy=(1225, 740))
arrow(d, (1080, 608), (910, 440), GOLD, label='take assessment', label_xy=(975, 525))
PAGES.append(im)


# Appendix A12 - Communication diagram
im, d = new_page('Communication Diagram', 'Appendix A12', 'Assessment messages among system components')
com_nodes = [
    ('Student browser', (65, 220, 330, 140), 'Displays forms, progress, and results'),
    ('Django assessment view', (585, 220, 330, 140), 'start_assessment coordinates the attempt'),
    ('Assessment data', (1100, 220, 330, 140), 'StudentAssessment, Question, Response'),
    ('Scoring and recommendations', (585, 630, 330, 140), 'Scores answers and selects career paths'),
]
for name, (x,y,w,h), body in com_nodes:
    box(d, (x,y), (w,h), name, body, accent=TEAL if name == 'Assessment data' else BLUE, title_size=18, body_size=16)

arrow(d, (395, 250), (585, 250), TEAL, width=3, label='1. request / answer', label_xy=(410, 220))
arrow(d, (915, 250), (1100, 250), TEAL, width=3, label='2. load / save', label_xy=(940, 220))
arrow(d, (1100, 325), (915, 325), BLUE, width=3, label='3. return data', label_xy=(945, 335))
arrow(d, (750, 360), (750, 630), BLUE, width=3, label='4. calculate score', label_xy=(770, 465))
arrow(d, (915, 700), (1100, 330), GREEN, width=3, label='5. save recommendations', label_xy=(990, 530))
arrow(d, (585, 315), (395, 315), GREEN, width=3, label='6. render result', label_xy=(420, 325))
paragraph(d, (80, 890), 'The browser submits requests to Django. The assessment view reads and writes records, calls scoring and recommendation logic when the attempt is complete, then returns the rendered page.', font(19), MUTED, 1340)
PAGES.append(im)


# Appendix A13 - Sequence diagram
im, d = new_page('Sequence Diagram', 'Appendix A13', 'Complete one assessment attempt')
actors = [
    ('Student', 150), ('Browser', 410), ('start_assessment', 700), ('Assessment / Question / Response', 1010), ('Scoring / Recommendations', 1320),
]
top, bottom = 190, 910
for name, x in actors:
    d.rounded_rectangle((x-95, top-32, x+95, top+46), radius=14, fill=NAVY, outline=NAVY)
    d.multiline_text((x, top+7), name, font=font(17, True), fill=WHITE, anchor='mm', align='center', spacing=2)
    d.line((x, top+46, x, bottom), fill='#7E94AA', width=2)
events = [
    (260,0,1,'1. Choose category'), (325,1,2,'2. GET assessment/start'),
    (390,2,3,'3. Create/resume attempt; load questions'),
    (455,3,2,'4. Return next adaptive question'), (520,2,1,'5. Render assessment form'),
    (585,0,1,'6. Submit selected answer'), (650,1,2,'7. POST answer + CSRF'),
    (715,2,3,'8. Save AssessmentResponse'),
    (780,2,3,'9. No unanswered question remains'),
    (845,2,4,'10. calculate score; generate recommendations'),
    (900,2,1,'11. Redirect to assessment_results'),
]
for y, aidx, bidx, label in events:
    x1 = actors[aidx][1]
    x2 = actors[bidx][1]
    if x1 == x2:
        d.line((x1, y, x1+60, y), fill=TEAL, width=3)
        d.line((x1+60, y, x1+60, y+28), fill=TEAL, width=3)
        d.line((x1+60, y+28, x1, y+28), fill=TEAL, width=3)
    else:
        arrow(d, (x1,y), (x2,y), TEAL if aidx < bidx else BLUE, width=3)
    label_x = min(x1,x2)+12
    d.text((label_x, y-25), label, font=font(15, aidx < bidx), fill=INK)
PAGES.append(im)


PAGES[0].save(OUT, 'PDF', save_all=True, append_images=PAGES[1:], resolution=144.0, quality=90, optimize=True)
print(f'Created {OUT} with {len(PAGES)} pages ({OUT.stat().st_size:,} bytes)')
