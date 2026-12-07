from django.db import migrations
import json


def seed_assessment_questions(apps, schema_editor):
    AssessmentQuestion = apps.get_model('career', 'AssessmentQuestion')

    questions = [
        ('How comfortable are you with programming languages?', 'skill', 'easy', 'Technical Skills', ['Very uncomfortable', 'Somewhat uncomfortable', 'Neutral', 'Somewhat comfortable', 'Very comfortable'], ''),
        ('Rate your mathematical abilities', 'skill', 'easy', 'Academic Skills', ['Poor', 'Below Average', 'Average', 'Above Average', 'Excellent'], ''),
        ('How well do you communicate orally?', 'skill', 'easy', 'Communication', ['Very poor', 'Poor', 'Average', 'Good', 'Excellent'], ''),
        ('How are your analytical skills?', 'skill', 'medium', 'Analytical Skills', ['Very weak', 'Weak', 'Average', 'Strong', 'Very strong'], ''),
        ('I prefer working independently rather than in teams', 'personality', 'easy', 'Work Style', ['Strongly disagree', 'Disagree', 'Neutral', 'Agree', 'Strongly agree'], ''),
        ('I enjoy helping others and providing support', 'personality', 'easy', 'Interpersonal', ['Strongly disagree', 'Disagree', 'Neutral', 'Agree', 'Strongly agree'], ''),
        ('I am comfortable with high-pressure situations', 'personality', 'medium', 'Stress Management', ['Strongly disagree', 'Disagree', 'Neutral', 'Agree', 'Strongly agree'], ''),
        ('I like to take risks and try new things', 'personality', 'medium', 'Risk Attitude', ['Strongly disagree', 'Disagree', 'Neutral', 'Agree', 'Strongly agree'], ''),
        ('I prefer structured and organized environments', 'personality', 'easy', 'Work Environment', ['Strongly disagree', 'Disagree', 'Neutral', 'Agree', 'Strongly agree'], ''),
        ('Solve: If 5 apples cost $2, how many apples can you buy with $10?', 'aptitude', 'easy', 'Mathematics', ['10', '15', '20', '25', '30'], 'D'),
        ('What is the next number in this sequence: 2, 4, 8, 16, ?', 'aptitude', 'medium', 'Logical Reasoning', ['20', '24', '30', '32', '40'], 'D'),
        ('Which word is spelled correctly?', 'aptitude', 'easy', 'Language', ['Occassion', 'Occasion', 'Ocasion', 'Occassion', 'Ocassioon'], 'B'),
        ('Complete the analogy: Dog is to Bark as Cat is to __?', 'aptitude', 'medium', 'Verbal Reasoning', ['Run', 'Jump', 'Meow', 'Sleep', 'Eat'], 'C'),
    ]

    for order, (text, question_type, difficulty, category, options, correct_option) in enumerate(questions, start=1):
        AssessmentQuestion.objects.update_or_create(
            question_text=text,
            question_type=question_type,
            defaults={
                'difficulty': difficulty,
                'category': category,
                'career_categories': '[]',
                'options': json.dumps(options),
                'correct_option': correct_option,
                'source_file': None,
                'order': order,
                'is_active': True,
            },
        )


def remove_seeded_assessment_questions(apps, schema_editor):
    AssessmentQuestion = apps.get_model('career', 'AssessmentQuestion')
    seeded_texts = [
        'How comfortable are you with programming languages?',
        'Rate your mathematical abilities',
        'How well do you communicate orally?',
        'How are your analytical skills?',
        'I prefer working independently rather than in teams',
        'I enjoy helping others and providing support',
        'I am comfortable with high-pressure situations',
        'I like to take risks and try new things',
        'I prefer structured and organized environments',
        'Solve: If 5 apples cost $2, how many apples can you buy with $10?',
        'What is the next number in this sequence: 2, 4, 8, 16, ?',
        'Which word is spelled correctly?',
        'Complete the analogy: Dog is to Bark as Cat is to __?',
    ]
    AssessmentQuestion.objects.filter(
        source_file__isnull=True,
        question_text__in=seeded_texts,
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('career', '0009_assessmentquestion_difficulty_and_more'),
    ]

    operations = [
        migrations.RunPython(seed_assessment_questions, remove_seeded_assessment_questions),
    ]
