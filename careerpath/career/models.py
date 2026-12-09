from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid
import qrcode
from io import BytesIO
import base64
import json
import re
from pathlib import Path
from PIL import Image, ImageDraw

COURSE_CATEGORY_CHOICES = [
    ('it', 'Information Technology'),
    ('engineering', 'Engineering'),
    ('education', 'Education'),
    ('hospitality', 'Hospitality Management (BSHRM)'),
    ('entrepreneurship', 'Entrepreneurship'),
    ('aviation', 'Aviation (Pilot)'),
    ('psychology', 'Psychology'),
    ('biology', 'Biology'),
    ('nursing', 'Nursing'),
    ('criminology', 'Criminology'),
    ('physical_therapy', 'Physical Therapy'),
    ('adtech', 'Agricultural Technology (ADTech)'),
    ('business', 'Business'),
    ('science', 'Science'),
]

EXAM_LEVEL_CHOICES = [
    ('beginner', 'Beginner'),
    ('intermediate', 'Intermediate'),
    ('advanced', 'Advanced'),
]

QUESTION_DIFFICULTY_CHOICES = [
    ('easy', 'Easy'),
    ('medium', 'Medium'),
    ('hard', 'Hard'),
]

QUESTION_CAREER_CATEGORY_MAP = {
    'Technical Skills': ['it', 'engineering', 'aviation'],
    'Academic Skills': ['engineering', 'aviation', 'biology', 'nursing', 'physical_therapy', 'adtech', 'science'],
    'Communication': ['education', 'hospitality', 'entrepreneurship', 'aviation', 'psychology', 'nursing', 'criminology', 'physical_therapy', 'business'],
    'Analytical Skills': ['it', 'engineering', 'entrepreneurship', 'psychology', 'biology', 'criminology', 'adtech', 'business', 'science'],
    'Work Style': ['it', 'education', 'entrepreneurship', 'psychology', 'biology', 'adtech', 'business', 'science'],
    'Interpersonal': ['education', 'hospitality', 'psychology', 'nursing', 'physical_therapy'],
    'Stress Management': ['hospitality', 'aviation', 'nursing', 'criminology', 'physical_therapy'],
    'Risk Attitude': ['entrepreneurship', 'business', 'adtech'],
    'Work Environment': ['education', 'hospitality', 'nursing', 'criminology', 'business'],
    'Mathematics': ['engineering', 'aviation', 'biology', 'adtech', 'science'],
    'Logical Reasoning': ['it', 'engineering', 'aviation', 'criminology', 'science'],
    'Language': ['education', 'psychology', 'biology', 'business'],
    'Verbal Reasoning': ['education', 'psychology', 'criminology', 'business'],
}

class StudentUser(AbstractUser):
    student_id = models.CharField(max_length=20, unique=True)
    first_name = models.CharField('first name', max_length=30, blank=True)
    middle_name = models.CharField(max_length=50, blank=True)
    suffix = models.CharField(max_length=10, blank=True)
    email = models.EmailField(unique=True)
    qr_code = models.UUIDField(null=True, blank=True, unique=True)
    
    # Override username to ensure it's never empty (required, non-null, unique)
    username = models.CharField(
        max_length=150,
        unique=True,
        null=False,
        blank=False,
        error_messages={'unique': 'A user with that username already exists.'},
    )

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email', 'first_name', 'last_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"
    
    def generate_qr_code(self, target_url=None):
        """Generate QR code for the student's assessment results page."""
        if not self.qr_code:
            self.qr_code = uuid.uuid4()
            self.save(update_fields=['qr_code'])

        qr = qrcode.QRCode(
            version=None,
            # High correction capacity helps scanners read the code with its
            # centered brand mark over the modules.
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=12,
            border=4,
        )
        qr.add_data(target_url or f"/student/{self.qr_code}/results/")
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

        # Embed the logo in the PNG itself so the QR profile has no separate
        # browser/static-file request that could fail to load.
        logo_path = Path(__file__).resolve().parent / 'static' / 'career' / 'aclc-logo-header.webp'
        if logo_path.is_file():
            with Image.open(logo_path) as source_logo:
                logo = source_logo.convert('RGBA')

            logo_size = max(1, int(img.width * 0.18))
            logo.thumbnail((logo_size, logo_size), Image.Resampling.LANCZOS)
            padding = max(4, int(logo_size * 0.12))
            badge_size = logo_size + padding * 2
            badge = Image.new('RGB', (badge_size, badge_size), 'white')
            draw = ImageDraw.Draw(badge)
            draw.rounded_rectangle(
                (0, 0, badge_size - 1, badge_size - 1),
                radius=max(2, padding // 2),
                fill='white',
            )
            badge.paste(logo, ((badge_size - logo.width) // 2, (badge_size - logo.height) // 2), logo)
            img.paste(badge, ((img.width - badge_size) // 2, (img.height - badge_size) // 2))
        
        # Convert to base64
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        return f"data:image/png;base64,{img_str}"


class CareerPath(models.Model):
    """Predefined career paths"""
    CATEGORIES = COURSE_CATEGORY_CHOICES
    
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=50, choices=CATEGORIES)
    description = models.TextField()
    required_skills = models.TextField(default='[]', help_text="JSON list of required skills")
    courses = models.TextField(default='[]', help_text="JSON list of recommended courses")
    success_rate = models.FloatField(default=0.0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def get_required_skills(self):
        try:
            return json.loads(self.required_skills)
        except:
            return []
    
    def set_required_skills(self, skills):
        self.required_skills = json.dumps(skills)
    
    def get_courses(self):
        try:
            return json.loads(self.courses)
        except:
            return []
    
    def set_courses(self, courses):
        self.courses = json.dumps(courses)


class AssessmentQuestion(models.Model):
    """Questions for the assessment"""
    QUESTION_TYPES = [
        ('skill', 'Skill Assessment'),
        ('personality', 'Personality'),
        ('aptitude', 'Aptitude'),
    ]
    
    question_text = models.TextField()
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES)
    difficulty = models.CharField(
        max_length=10,
        choices=QUESTION_DIFFICULTY_CHOICES,
        default='medium',
    )
    category = models.CharField(max_length=50)  # Science, IT, Engineering, etc.
    career_categories = models.TextField(default='[]', help_text='JSON list of career categories this question supports')
    options = models.TextField(help_text="JSON list of options")
    correct_option = models.CharField(max_length=1, blank=True, default='')
    source_file = models.ForeignKey(
        'AssessmentLibraryFile', on_delete=models.CASCADE, null=True, blank=True,
        related_name='questions',
    )
    order = models.IntegerField()
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order']
        unique_together = ['question_text', 'question_type']
    
    def __str__(self):
        return f"{self.category} - {self.question_text[:50]}"

    def is_section_heading(self):
        """Identify imported document headings such as 'PowerPoint PART III'."""
        return bool(re.match(
            r'^\s*(?:powerpoint\s+)?part\s+[ivxlcdm]+\b',
            self.question_text or '',
            flags=re.IGNORECASE,
        ))

    def get_display_question_text(self):
        return '' if self.is_section_heading() else self.question_text
    
    def get_options(self):
        try:
            return json.loads(self.options)
        except:
            return []

    def get_normalized_options(self):
        normalized = []

        for option in self.get_options():
            if isinstance(option, dict):
                text = option.get('text', '')
                cleaned_text = self._clean_option_text(text)
                if cleaned_text:
                    normalized.append({
                        'text': cleaned_text,
                        'points': option.get('points', {}) if isinstance(option.get('points', {}), dict) else {},
                    })
            else:
                cleaned_text = self._clean_option_text(option)
                if not cleaned_text:
                    continue
                normalized.append({
                    'text': cleaned_text,
                    'points': {},
                })

        return normalized

    @staticmethod
    def _clean_option_text(text):
        """Remove an accidentally imported section heading from an option."""
        cleaned = str(text or '').strip()
        cleaned = re.sub(
            r'\s+part\s+[ivxlcdm]+\b.*$',
            '',
            cleaned,
            flags=re.IGNORECASE,
        )
        cleaned = re.sub(
            r'\s*(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)?\s*'
            r'information\s+technology\s+qualification\s+assessment\s+page\s+\d+.*$',
            '',
            cleaned,
            flags=re.IGNORECASE,
        )
        course_labels = '|'.join(
            re.escape(label) for _, label in COURSE_CATEGORY_CHOICES
        )
        cleaned = re.sub(
            rf'\s+(?:{course_labels})\s+-\s+assessment\s+page\s+\d+.*$',
            '',
            cleaned,
            flags=re.IGNORECASE,
        )
        return cleaned.strip()
    
    def set_options(self, options):
        self.options = json.dumps(options)

    def get_career_categories(self):
        try:
            categories = json.loads(self.career_categories)
            return categories if isinstance(categories, list) else []
        except (TypeError, ValueError):
            return []

    def set_career_categories(self, categories):
        self.career_categories = json.dumps(categories)


class AssessmentLibraryFile(models.Model):
    """Files that counselors can distribute as assessment materials."""
    title = models.CharField(max_length=150)
    course_category = models.CharField(max_length=50, choices=COURSE_CATEGORY_CHOICES)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='assessment_library/')
    answer_key = models.FileField(upload_to='assessment_library/answer_keys/', default='')
    is_active = models.BooleanField(default=True)
    uploaded_by = models.ForeignKey(
        StudentUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='uploaded_assessment_files',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['course_category', 'title']

    def __str__(self):
        return f"{self.title} ({self.get_course_category_display()})"

    @property
    def filename(self):
        return self.file.name.rsplit('/', 1)[-1] if self.file else ''


class StudentAssessment(models.Model):
    """Student's assessment attempt"""
    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('abandoned', 'Abandoned'),
    ]
    
    student = models.ForeignKey(StudentUser, on_delete=models.CASCADE, related_name='assessments')
    career_category = models.CharField(max_length=50, choices=COURSE_CATEGORY_CHOICES, blank=True, default='')
    exam_level = models.CharField(
        max_length=20,
        choices=EXAM_LEVEL_CHOICES,
        default='intermediate',
    )
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_progress')
    total_score = models.FloatField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.student} - {self.status}"


class AssessmentResponse(models.Model):
    """Student's response to each question"""
    assessment = models.ForeignKey(StudentAssessment, on_delete=models.CASCADE, related_name='responses')
    question = models.ForeignKey(AssessmentQuestion, on_delete=models.CASCADE)
    selected_option = models.IntegerField()  # Index of selected option
    points_earned = models.TextField(default='{}', help_text="JSON dict of points")
    
    class Meta:
        unique_together = ['assessment', 'question']
    
    def __str__(self):
        return f"{self.assessment} - Q{self.question.order}"
    
    def get_points_earned(self):
        try:
            return json.loads(self.points_earned)
        except:
            return {}
    
    def set_points_earned(self, points):
        self.points_earned = json.dumps(points)


class CareerRecommendation(models.Model):
    """AI-generated career recommendations for student"""
    student = models.OneToOneField(StudentUser, on_delete=models.CASCADE, related_name='career_recommendation')
    career_paths = models.ManyToManyField(CareerPath)
    recommendation_text = models.TextField()
    compatibility_score = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    generated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.student} - Recommendations"


class AcademicForecast(models.Model):
    """Academic success prediction"""
    student = models.OneToOneField(StudentUser, on_delete=models.CASCADE, related_name='academic_forecast')
    selected_career_path = models.ForeignKey(CareerPath, on_delete=models.SET_NULL, null=True)
    predicted_success_rate = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    improvement_areas = models.TextField(default='[]', help_text="JSON list of areas to improve")
    recommended_subjects = models.TextField(default='[]', help_text="JSON list of recommended subjects")
    forecast_date = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.student} - Forecast for {self.selected_career_path}"
    
    def get_improvement_areas(self):
        try:
            return json.loads(self.improvement_areas)
        except:
            return []
    
    def set_improvement_areas(self, areas):
        self.improvement_areas = json.dumps(areas)
    
    def get_recommended_subjects(self):
        try:
            return json.loads(self.recommended_subjects)
        except:
            return []
    
    def set_recommended_subjects(self, subjects):
        self.recommended_subjects = json.dumps(subjects)


class InDemandCareer(models.Model):
    """Top in-demand careers in the job market"""
    SALARY_RANGES = [
        ('entry', 'Entry Level (0-2 years)'),
        ('mid', 'Mid Level (2-5 years)'),
        ('senior', 'Senior Level (5+ years)'),
    ]
    
    rank = models.IntegerField(unique=True)  # Top 1-20
    title = models.CharField(max_length=100)
    description = models.TextField()
    required_skills = models.TextField(default='[]', help_text="JSON list of required skills")
    average_salary = models.CharField(max_length=100)
    job_growth = models.CharField(max_length=50)  # e.g., "15% per year"
    related_careers = models.ManyToManyField(CareerPath, blank=True)
    
    class Meta:
        ordering = ['rank']
    
    def __str__(self):
        return f"#{self.rank} - {self.title}"
    
    def get_required_skills(self):
        try:
            return json.loads(self.required_skills)
        except:
            return []
    
    def set_required_skills(self, skills):
        self.required_skills = json.dumps(skills)


class StudentSkillProfile(models.Model):
    """Student's identified skills"""
    student = models.OneToOneField(StudentUser, on_delete=models.CASCADE, related_name='skill_profile')
    skills = models.TextField(default='{}', help_text="JSON dict of skills")
    strengths = models.TextField(default='[]', help_text="JSON list of strengths")
    weaknesses = models.TextField(default='[]', help_text="JSON list of weaknesses")
    last_updated = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.student} - Skills"
    
    def get_skills(self):
        try:
            return json.loads(self.skills)
        except:
            return {}
    
    def set_skills(self, skills_dict):
        self.skills = json.dumps(skills_dict)
    
    def get_strengths(self):
        try:
            return json.loads(self.strengths)
        except:
            return []
    
    def set_strengths(self, strengths_list):
        self.strengths = json.dumps(strengths_list)
    
    def get_weaknesses(self):
        try:
            return json.loads(self.weaknesses)
        except:
            return []
    
    def set_weaknesses(self, weaknesses_list):
        self.weaknesses = json.dumps(weaknesses_list)


class StudentReport(models.Model):
    """Comprehensive student report for counselors/admins"""
    student = models.OneToOneField(StudentUser, on_delete=models.CASCADE, related_name='student_report')
    assessment_score = models.FloatField(null=True, blank=True)
    recommended_paths = models.ManyToManyField(CareerPath)
    counselor_notes = models.TextField(blank=True)
    is_flagged = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Report - {self.student}"
