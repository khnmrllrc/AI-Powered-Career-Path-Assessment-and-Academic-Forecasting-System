import re

from django.core.exceptions import ValidationError
from pypdf import PdfReader
from .models import COURSE_CATEGORY_CHOICES


QUESTION_PATTERN = re.compile(r'^(\d+)\.\s+(.+)$')
OPTION_PATTERN = re.compile(r'^([A-E])\.\s+(.+)$')
ANSWER_PATTERN = re.compile(
    r'(?<!\w)(?:(?:question|q|answer|no\.?)\s*)?'
    r'(\d+)\s*(?:[.)\-:：]|(?=\s+[A-E]\b))\s*([A-E])\b',
    re.IGNORECASE,
)
SECTION_HEADING_PATTERN = re.compile(r'^(?:powerpoint\s+)?part\s+[ivxlcdm]+\b', re.IGNORECASE)
SECTION_MARKER_PATTERN = re.compile(r'\bpart\s+[ivxlcdm]+\b.*$', re.IGNORECASE)
PAGE_FOOTER_PATTERN = re.compile(
    r'(?:'
    r'(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)?\s*'
    r'information\s+technology\s+qualification\s+assessment\s+page\s+\d+'
    r'|'
    + r'(?:'
    + '|'.join(re.escape(label) for _, label in COURSE_CATEGORY_CHOICES)
    + r')\s+-\s+assessment\s+page\s+\d+'
    r').*$',
    re.IGNORECASE,
)


def _pdf_text(upload):
    upload.seek(0)
    text = '\n'.join(page.extract_text() or '' for page in PdfReader(upload).pages)
    upload.seek(0)
    return text


def parse_assessment_documents(question_file, answer_key_file):
    questions = _parse_questions(_pdf_text(question_file))
    answers = _parse_answers(_pdf_text(answer_key_file))

    if not questions:
        raise ValidationError('The question PDF does not contain numbered questions.')
    if not answers:
        raise ValidationError('The answer-key PDF does not contain numbered answers.')
    if [item['number'] for item in questions] != list(answers):
        raise ValidationError(
            'Question numbers and answer-key numbers must match exactly and be in the same order.'
        )

    for question in questions:
        answer = answers[question['number']]
        if answer not in question['options']:
            raise ValidationError(
                f"Question {question['number']} has answer '{answer}', "
                f"but its options are {', '.join(question['options'])}."
            )
        question['correct_option'] = answer
    return questions


def _parse_questions(text):
    questions = []
    current = None
    current_option = None
    for raw_line in text.splitlines():
        line = ' '.join(raw_line.strip().split())
        if not line:
            continue
        # A standalone section heading is document structure, not an option.
        if SECTION_HEADING_PATTERN.match(line) and current_option is None:
            current_option = None
            continue
        if PAGE_FOOTER_PATTERN.match(line) and current_option is None:
            current_option = None
            continue
        # PDF page breaks sometimes append the next section heading to an option.
        line = SECTION_MARKER_PATTERN.sub('', line).strip()
        line = PAGE_FOOTER_PATTERN.sub('', line).strip()
        if not line:
            current_option = None
            continue
        question_match = QUESTION_PATTERN.match(line)
        option_match = OPTION_PATTERN.match(line)
        if question_match:
            if current:
                _finish_question(current, questions)
            question_text = question_match.group(2)
            if SECTION_HEADING_PATTERN.match(question_text):
                current = None
                current_option = None
                continue
            current = {
                'number': int(question_match.group(1)),
                'question_text': question_text,
                'options': {},
            }
            current_option = None
        elif option_match and current:
            current_option = option_match.group(1)
            current['options'][current_option] = option_match.group(2)
        elif current:
            if current_option:
                current['options'][current_option] += f' {line}'
            else:
                current['question_text'] += f' {line}'
    if current:
        _finish_question(current, questions)
    return questions


def _finish_question(question, questions):
    option_labels = list(question['options'])
    if option_labels not in [list('ABCD'), list('ABCDE')]:
        raise ValidationError(
            f"Question {question['number']} must have consecutive A-D or A-E options."
        )
    questions.append(question)


def _parse_answers(text):
    answers = {}
    for raw_line in text.splitlines():
        line = ' '.join(raw_line.strip().split())
        for match in ANSWER_PATTERN.finditer(line):
            number = int(match.group(1))
            # Repeated entries can occur in uploaded answer keys. Keep the
            # first listed answer for that number and continue parsing.
            answers.setdefault(number, match.group(2).upper())
    return answers
