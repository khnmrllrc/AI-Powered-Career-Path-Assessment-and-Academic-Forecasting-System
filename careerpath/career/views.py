from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from django.urls import reverse
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse, FileResponse, Http404
from django.views.decorators.http import require_http_methods
from django.views.decorators.cache import cache_control
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.db.models import Avg, Count, Q, Case, When, IntegerField
from datetime import datetime
import json
import socket
import uuid
import random
from pathlib import Path
from urllib.parse import urlsplit


from django.db import IntegrityError, transaction
from .forms import (
    LoginForm,
    RegisterForm,
    AssessmentQuestionForm,
    AssessmentCategoryForm,
    AssessmentLibraryFileForm,
    CareerPathSelectionForm,
    CounselorNotesForm,
)
from .models import (
    StudentUser, StudentAssessment, AssessmentResponse, AssessmentQuestion,
    CareerRecommendation, AcademicForecast, InDemandCareer, StudentSkillProfile,
    StudentReport, CareerPath, AssessmentLibraryFile, COURSE_CATEGORY_CHOICES,
    QUESTION_CAREER_CATEGORY_MAP,
)

LOGO_PATH = Path(__file__).resolve().parent / 'static' / 'career' / 'aclc-logo.png'


def get_lan_ip_address():
    """Return the IPv4 address used for outbound network traffic."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as network_socket:
            network_socket.connect(('8.8.8.8', 80))
            return network_socket.getsockname()[0]
    except OSError:
        try:
            return socket.gethostbyname(socket.gethostname())
        except OSError:
            return '127.0.0.1'


def get_qr_results_url(request, student):
    """Build a QR URL using the configured public address or LAN fallback."""
    path = reverse('public_assessment_results', args=[student.qr_code])
    if settings.QR_PUBLIC_BASE_URL:
        return f"{settings.QR_PUBLIC_BASE_URL.rstrip('/')}{path}"

    host = request.get_host()
    parsed_host = urlsplit(f'//{host}')
    hostname = parsed_host.hostname

    if hostname in {'localhost', '127.0.0.1', '0.0.0.0', '::1'}:
        hostname = get_lan_ip_address()
        host = f'{hostname}:{parsed_host.port}' if parsed_host.port else hostname
        return f'{request.scheme}://{host}{path}'

    return request.build_absolute_uri(path)

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'home.html')


@cache_control(public=True, max_age=86400)
def aclc_logo(request):
    """Serve the ACLC logo without depending on staticfiles configuration."""
    if not LOGO_PATH.exists():
        raise Http404('Logo file not found.')
    return FileResponse(LOGO_PATH.open('rb'), content_type='image/png')

from django.contrib.auth import logout as auth_logout

@require_http_methods(["POST"])
def logout_view(request):
    auth_logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('home')

@never_cache
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        submitted_student_id = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = StudentUser.objects.filter(
            Q(student_id=submitted_student_id) |
            Q(username=submitted_student_id) |
            Q(email__iexact=submitted_student_id)
        ).first()

        auth_username = user.username if user and user.username else submitted_student_id
        form = LoginForm(request, data={
            'username': auth_username,
            'password': password,
        })

        if form.is_valid():
            authenticated_user = form.get_user()
            login(request, authenticated_user)
            messages.success(request, 'Login successful!')
            return redirect('dashboard')

        if user and user.check_password(password):
            login(request, user)
            messages.success(request, 'Login successful!')
            return redirect('dashboard')

        if user and user.password == password:
            user.set_password(password)
            if not user.username:
                user.username = user.student_id or user.email
            user.save(update_fields=['password', 'username'])
            login(request, user)
            messages.success(request, 'Login successful!')
            return redirect('dashboard')

        if not user:
            form.add_error('username', 'No account found for that Student ID, username, or email.')
        else:
            form.add_error('password', 'Invalid student ID or password.')

        if not form.errors:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = LoginForm()
    return render(request, 'registration/login.html', {'form': form})

@never_cache
def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
                # Create associated records
                StudentSkillProfile.objects.create(student=user)
                StudentReport.objects.create(student=user)
                
                messages.success(request, 'Registration successful! Please login.')
                return redirect('login')
            except IntegrityError:
                messages.error(request, 'Registration failed. Student ID or email already exists. Please use different values.')
                form.add_error(None, 'Database error: Student ID or email already taken.')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})


@login_required(login_url='login')
def dashboard(request):
    """Main dashboard for student"""
    student = request.user

    if student.is_staff:
        return redirect('counselor_dashboard')
    
    # Get assessment status
    assessment = StudentAssessment.objects.filter(student=student).order_by('-started_at', '-pk').first()
    assessment_history = StudentAssessment.objects.filter(
        student=student,
        status__in=['completed', 'abandoned'],
    ).order_by('-started_at', '-pk')
    assessment_complete = bool(assessment and assessment.status == 'completed')
    
    # Get recommendations
    recommendation = CareerRecommendation.objects.filter(student=student).first() if assessment_complete else None
    
    # Get forecast
    forecast = AcademicForecast.objects.filter(student=student).first() if assessment_complete else None
    
    # Get top in-demand careers
    top_careers = InDemandCareer.objects.all()[:5]
    
    # Get skill profile
    skill_profile = StudentSkillProfile.objects.filter(student=student).first() if assessment_complete else None
    
    context = {
        'assessment': assessment,
        'assessment_history': assessment_history,
        'recommendation': recommendation,
        'forecast': forecast,
        'top_careers': top_careers,
        'skill_profile': skill_profile,
    }
    return render(request, 'dashboard.html', context)


@login_required(login_url='login')
@never_cache
def start_assessment(request):
    """Start or resume assessment"""
    student = request.user

    # A retake from the results page is a clean attempt for that same course.
    # Keep prior attempts in history, but do not resume answers from an
    # unfinished attempt in the same category.
    if request.method == 'GET' and request.GET.get('new') == '1':
        career_category = request.GET.get('category', '')
        if career_category in get_available_assessment_categories():
            StudentAssessment.objects.filter(
                student=student,
                status='in_progress',
                career_category=career_category,
            ).update(status='abandoned')
            assessment = StudentAssessment.objects.create(
                student=student,
                career_category=career_category,
                exam_level='intermediate',
            )
            return redirect('start_assessment')
    
    # Get or create assessment
    assessment = StudentAssessment.objects.filter(student=student, status='in_progress').order_by('-started_at').first()
    if assessment is None or not assessment.career_category:
        available_categories = get_available_assessment_categories()
        category_form = AssessmentCategoryForm(available_categories, request.POST or None)
        if request.method == 'POST' and category_form.is_valid():
            if assessment is None:
                assessment = StudentAssessment(student=student)
            assessment.career_category = category_form.cleaned_data['career_category']
            assessment.exam_level = 'intermediate'
            assessment.save()
            return redirect('start_assessment')
        return render(request, 'assessment/select_category.html', {
            'form': category_form,
            'available_categories': available_categories,
        })
    
    # Keep the full ordered list so a student can reopen and edit an answer.
    answered_questions = AssessmentResponse.objects.filter(
        assessment=assessment
    ).values_list('question_id', flat=True)
    
    available_questions = get_assessment_questions_for_category(assessment.career_category)
    if not available_questions:
        assessment.status = 'abandoned'
        assessment.save(update_fields=['status'])
        messages.warning(request, 'No assessment questions are available for this category.')
        return redirect('start_assessment')
    available_questions = get_randomized_assessment_questions(
        request,
        assessment,
        available_questions,
    )
    requested_question_id = request.GET.get('question') or request.POST.get('question')
    questions_by_id = {str(question.id): question for question in available_questions}
    next_question = questions_by_id.get(str(requested_question_id)) if requested_question_id else None

    if next_question is None:
        answered_ids = set(answered_questions)
        next_question = get_next_adaptive_question(assessment, available_questions, answered_ids)
    
    if not next_question:
        # All questions answered - complete assessment
        assessment.status = 'completed'
        assessment.completed_at = datetime.now()
        assessment.total_score = calculate_assessment_score(assessment)
        assessment.save()
        
        # Generate recommendations
        generate_career_recommendations(student, assessment)
        
        messages.success(request, 'Assessment completed!')
        return redirect('assessment_results')
    
    if request.method == 'POST':
        if request.POST.get('action') == 'abandon':
            assessment.status = 'abandoned'
            assessment.save(update_fields=['status'])
            messages.info(request, 'Assessment left unfinished. Your saved answers are kept in this attempt.')
            return redirect('dashboard')

        form = AssessmentQuestionForm(next_question, request.POST)
        if form.is_valid():
            selected_option = int(form.cleaned_data['answer'])
            options = next_question.get_normalized_options()
            selected_points = {}

            if 0 <= selected_option < len(options):
                selected_points = options[selected_option].get('points', {})
            if next_question.correct_option:
                selected_points = {
                    'Assessment Score': 5
                    if chr(65 + selected_option).upper() == next_question.correct_option.strip().upper() else 0
                }
            if not selected_points:
                selected_points = score_assessment_answer(next_question, selected_option)
            
            # Save response
            AssessmentResponse.objects.update_or_create(
                assessment=assessment,
                question=next_question,
                defaults={
                    'selected_option': selected_option,
                    'points_earned': json.dumps(selected_points)
                }
            )
            
            return redirect('start_assessment')
    else:
        saved_response = AssessmentResponse.objects.filter(
            assessment=assessment,
            question=next_question,
        ).first()
        form = AssessmentQuestionForm(
            next_question,
            initial={'answer': saved_response.selected_option} if saved_response else None,
        )
    
    total_questions = len(get_assessment_questions_for_category(assessment.career_category))
    answered_ids = set(answered_questions)
    # Adaptive selection can choose questions from different positions in the
    # randomized pool. Number by the student's answer sequence instead of the
    # question's pool position, so the displayed counter stays consecutive.
    current_question = len(answered_ids - {next_question.id}) + 1
    # The bar tracks answers completed in this attempt. A fresh retake has no
    # responses yet, so it starts at zero instead of carrying old progress.
    progress_percentage = round(
        (len(answered_ids) / total_questions) * 100, 2
    ) if total_questions else 0
    assessment_library_files = AssessmentLibraryFile.objects.filter(
        course_category=assessment.career_category,
        is_active=True,
    ).order_by('title')

    context = {
        'form': form,
        'question': next_question,
        'current_question': current_question,
        'total_questions': total_questions,
        'progress_percentage': progress_percentage,
        'career_category': assessment.get_career_category_display(),
        'analysis_type': next_question.get_question_type_display(),
        'assessment_library_files': assessment_library_files,
        'previous_question': next(
            (question for question in reversed(available_questions)
             if question.id in answered_ids and question.id != next_question.id),
            None,
        ),
    }
    return render(request, 'assessment/take_assessment.html', context)


def get_assessment_questions_for_category(career_category):
    active_file = AssessmentLibraryFile.objects.filter(
        course_category=career_category,
        is_active=True,
        questions__is_active=True,
    ).order_by('-created_at', '-pk').first()

    questions = []
    if active_file:
        questions.extend([
            question for question in active_file.questions.filter(is_active=True).order_by('order')
            if not question.is_section_heading()
        ])

    general_questions = AssessmentQuestion.objects.filter(
        is_active=True,
        source_file__isnull=True,
    ).order_by('order', 'pk')
    for question in general_questions:
        if question_matches_career(question, career_category):
            questions.append(question)

    unique_questions = []
    seen_ids = set()
    seen_texts = set()
    for question in questions:
        normalized_text = ' '.join((question.question_text or '').split()).lower()
        if question.id in seen_ids or normalized_text in seen_texts:
            continue
        seen_ids.add(question.id)
        seen_texts.add(normalized_text)
        unique_questions.append(question)
    return unique_questions


def get_randomized_assessment_questions(request, assessment, questions):
    """Keep one randomized question sequence stable throughout one assessment attempt."""
    session_key = f'assessment_question_order_{assessment.pk}'
    saved_ids = request.session.get(session_key)
    questions_by_id = {question.id: question for question in questions}

    if isinstance(saved_ids, list):
        randomized = [
            questions_by_id[question_id]
            for question_id in saved_ids
            if question_id in questions_by_id
        ]
        if len(randomized) == len(questions):
            return randomized

    randomized = list(questions)
    random.shuffle(randomized)
    request.session[session_key] = [question.id for question in randomized]
    return randomized


def get_next_adaptive_question(assessment, questions, answered_ids):
    """Adjust question difficulty by one level after each keyed response."""
    unanswered = [question for question in questions if question.id not in answered_ids]
    if not unanswered:
        return None

    difficulty_order = ['easy', 'medium', 'hard']
    level_to_difficulty = {
        'beginner': 'easy',
        'intermediate': 'medium',
        'advanced': 'hard',
    }
    target = level_to_difficulty.get(assessment.exam_level, 'medium')
    response_by_question = {
        response.question_id: response
        for response in assessment.responses.select_related('question')
    }
    # The displayed question sequence is stable for the attempt. Use the last
    # answered question in that sequence to set the next target difficulty.
    latest_response = next(
        (response_by_question[question.id] for question in reversed(questions)
         if question.id in response_by_question),
        None,
    )
    if latest_response and latest_response.question.correct_option:
        previous_level = latest_response.question.difficulty
        current_index = difficulty_order.index(
            previous_level if previous_level in difficulty_order else target
        )
        is_correct = (
            chr(65 + latest_response.selected_option).upper()
            == latest_response.question.correct_option.strip().upper()
        )
        target = difficulty_order[
            min(current_index + 1, 2) if is_correct else max(current_index - 1, 0)
        ]

    target_index = difficulty_order.index(target)
    fallback_order = [
        target_index,
        target_index - 1,
        target_index + 1,
        target_index - 2,
        target_index + 2,
    ]
    return min(
        unanswered,
        key=lambda question: (
            fallback_order.index(difficulty_order.index(question.difficulty))
            if difficulty_order.index(question.difficulty) in fallback_order
            else len(fallback_order),
            questions.index(question),
        ),
    )


def get_available_assessment_categories():
    categories = set(
        AssessmentLibraryFile.objects.filter(
            is_active=True,
            questions__is_active=True,
        ).values_list('course_category', flat=True)
    )
    for question in AssessmentQuestion.objects.filter(is_active=True, source_file__isnull=True):
        categories.update(
            category for category in question.get_career_categories()
            if category
        )
        if not question.get_career_categories():
            categories.update(
                category for category in QUESTION_CAREER_CATEGORY_MAP.get(question.category, [])
            )
    return categories


@login_required(login_url='login')
def assessment_results(request, assessment_id=None):
    """Display assessment results"""
    student = request.user
    attempts = StudentAssessment.objects.filter(
        student=student,
        status__in=['completed', 'abandoned'],
    ).order_by('-started_at', '-pk')
    completed_attempts = attempts.filter(status='completed')
    assessment = get_object_or_404(attempts, pk=assessment_id) if assessment_id else (
        completed_attempts.first() or attempts.first()
    )
    latest_assessment = StudentAssessment.objects.filter(student=student).order_by('-started_at', '-pk').first()
    
    if not assessment:
        messages.warning(request, 'Please start an assessment first.')
        return redirect('start_assessment')
    
    is_latest_completed = assessment == latest_assessment
    recommendation = CareerRecommendation.objects.filter(student=student).first() if is_latest_completed else None
    skill_profile = StudentSkillProfile.objects.filter(student=student).first() if is_latest_completed else None
    
    context = {
        'assessment': assessment,
        'recommendation': recommendation,
        'skill_profile': skill_profile,
        'assessment_analysis': get_assessment_analysis(assessment),
        'assessment_history': attempts,
    }
    return render(request, 'assessment/results.html', context)


@login_required(login_url='login')
def view_career_recommendations(request):
    """Show every career path, with results where an assessment exists."""
    student = request.user
    completed_assessments = StudentAssessment.objects.filter(
        student=student,
        status='completed',
        career_category__gt='',
        responses__isnull=False,
    ).distinct().order_by('-started_at', '-pk')
    latest_by_category = {}
    for assessment in completed_assessments:
        if assessment.career_category in latest_by_category:
            continue
        assessment.total_score = calculate_assessment_score(assessment)
        assessment.save(update_fields=['total_score'])
        latest_by_category[assessment.career_category] = assessment

    paths_by_category = {}
    for path in CareerPath.objects.all():
        paths_by_category.setdefault(path.category, []).append(path)

    assessment_results = []
    all_recommended_paths = []
    category_labels = dict(COURSE_CATEGORY_CHOICES)
    for category, career_paths in paths_by_category.items():
        assessment = latest_by_category.get(category)
        if assessment:
            skill_scores = get_assessment_skill_scores(assessment, category)
            for path in career_paths:
                path.compatibility_score = calculate_career_path_compatibility(
                    assessment, path, skill_scores
                )
            career_paths.sort(
                key=lambda path: (
                    path.compatibility_score,
                    path.success_rate,
                    path.name.lower(),
                ),
                reverse=True,
            )
            all_recommended_paths.extend(career_paths)
        else:
            for path in career_paths:
                path.compatibility_score = None
        assessment_results.append({
            'assessment': assessment,
            'career_category': category,
            'career_category_display': category_labels.get(category, category),
            'best_career_path': career_paths[0] if assessment and career_paths else None,
            'career_paths': career_paths,
        })

    # Put categories with completed assessment results before unassessed ones.
    assessment_results.sort(key=lambda result: result['assessment'] is None)

    related_in_demand = InDemandCareer.objects.filter(
        related_careers__in=all_recommended_paths
    ).distinct()
    
    context = {
        'assessment_results': assessment_results,
        'related_in_demand': related_in_demand,
    }
    return render(request, 'career/recommendations.html', context)


@login_required(login_url='login')
@never_cache
def academic_forecast(request):
    """Generate or view academic forecast"""
    student = request.user
    latest_assessment = StudentAssessment.objects.filter(
        student=student, status='completed'
    ).order_by('-started_at', '-pk').first()
    if not latest_assessment:
        messages.warning(request, 'Complete an assessment before generating an academic forecast.')
        return redirect('start_assessment')

    latest_assessment.total_score = calculate_assessment_score(latest_assessment)
    latest_assessment.save(update_fields=['total_score'])
    
    # Forecasting must allow every career/course, not only the recommendation
    # paths from the previous assessment result.
    available_paths = CareerPath.objects.annotate(
        category_priority=Case(
            When(category=latest_assessment.career_category, then=0),
            default=1,
            output_field=IntegerField(),
        )
    ).order_by('category_priority', 'name')
    assessed_categories = set(
        StudentAssessment.objects.filter(
            student=student,
            status='completed',
            career_category__gt='',
            responses__isnull=False,
        ).values_list('career_category', flat=True).distinct()
    )
    unassessed_path_categories = {
        str(path.pk): {
            'category': path.category,
            'label': path.get_category_display(),
        }
        for path in available_paths
        if path.category not in assessed_categories
    }

    if request.method == 'POST':
        form = CareerPathSelectionForm(available_paths, request.POST)
        if form.is_valid():
            selected_path = form.cleaned_data['career_path']
            forecast_assessment = get_completed_assessment_for_category(
                student, selected_path.category
            )
            if not forecast_assessment:
                messages.warning(
                    request,
                    f"Take the {selected_path.get_category_display()} assessment first to generate its academic forecast.",
                )
                return redirect(
                    f"{reverse('start_assessment')}?new=1&category={selected_path.category}"
                )
            compatibility_score = calculate_career_path_compatibility(
                forecast_assessment,
                selected_path,
                get_assessment_skill_scores(forecast_assessment, selected_path.category),
            )
            
            # Generate forecast
            forecast, created = AcademicForecast.objects.update_or_create(
                student=student,
                defaults={
                    'selected_career_path': selected_path,
                    'predicted_success_rate': compatibility_score,
                }
            )
            
            # Only suggest improvements when there is positive compatibility evidence.
            improvement_areas = (
                get_improvement_areas(student, selected_path, forecast_assessment)
                if compatibility_score > 0 else []
            )
            forecast.set_improvement_areas(improvement_areas)
            forecast.set_recommended_subjects(selected_path.get_courses())
            forecast.save()
            
            messages.success(request, 'Academic forecast generated!')
            return redirect('view_academic_forecast')
    else:
        form = CareerPathSelectionForm(available_paths)
    
    context = {
        'form': form,
        'assessment': latest_assessment,
        'assessment_category': latest_assessment.get_career_category_display(),
        'unassessed_path_categories': unassessed_path_categories,
    }
    return render(request, 'forecast/academic_forecast.html', context)


@login_required(login_url='login')
def view_academic_forecast(request):
    """View academic forecast results"""
    student = request.user
    latest_assessment = StudentAssessment.objects.filter(
        student=student, status='completed'
    ).order_by('-started_at', '-pk').first()
    if not latest_assessment:
        messages.warning(request, 'Complete an assessment before viewing an academic forecast.')
        return redirect('start_assessment')

    forecast = AcademicForecast.objects.filter(student=student).first()
    
    if not forecast:
        messages.warning(request, 'No forecast yet. Please select a career path.')
        return redirect('academic_forecast')

    forecast_assessment = get_completed_assessment_for_category(
        student, forecast.selected_career_path.category
    ) if forecast.selected_career_path else latest_assessment
    forecast_assessment = forecast_assessment or latest_assessment
    forecast_assessment.total_score = calculate_assessment_score(forecast_assessment)
    forecast_assessment.save(update_fields=['total_score'])
    compatibility_score = calculate_career_path_compatibility(
        forecast_assessment,
        forecast.selected_career_path,
        get_assessment_skill_scores(
            forecast_assessment, forecast.selected_career_path.category
        ) if forecast.selected_career_path else {},
    ) if forecast.selected_career_path else 0
    
    context = {
        'forecast': forecast,
        'assessment': forecast_assessment,
        'response_details': get_assessment_response_details(forecast_assessment),
        'compatibility_score': compatibility_score,
        'improvement_areas': forecast.get_improvement_areas() if compatibility_score > 0 else [],
        'recommended_subjects': forecast.get_recommended_subjects(),
        'required_skills': forecast.selected_career_path.get_required_skills() if forecast.selected_career_path else []
    }
    return render(request, 'forecast/forecast_results.html', context)


@login_required(login_url='login')
def qr_profile(request):
    """Display student QR profile"""
    student = request.user

    if not student.qr_code:
        student.qr_code = uuid.uuid4()
        student.save(update_fields=['qr_code'])
    
    # Get all student data
    assessment = StudentAssessment.objects.filter(
        student=student, status='completed'
    ).order_by('-started_at', '-pk').first()
    has_completed_latest = bool(assessment and assessment.status == 'completed')
    recommendation = CareerRecommendation.objects.filter(student=student).first() if has_completed_latest else None
    forecast = AcademicForecast.objects.filter(student=student).first() if has_completed_latest else None
    qr_results_url = get_qr_results_url(request, student)
    
    context = {
        'qr_code': student.generate_qr_code(qr_results_url),
        'qr_results_url': qr_results_url,
        'assessment': assessment,
        'recommendation': recommendation,
        'forecast': forecast,
    }
    return render(request, 'profile/qr_profile.html', context)


def public_assessment_results(request, qr_code):
    """Public QR destination for a student's completed assessment results."""
    student = get_object_or_404(StudentUser, qr_code=qr_code)
    completed_assessments = StudentAssessment.objects.filter(
        student=student,
        status='completed',
        career_category__gt='',
        responses__isnull=False,
    ).distinct().order_by('-started_at', '-pk')
    assessment = completed_assessments.first()
    forecast = AcademicForecast.objects.filter(student=student).first() if assessment else None
    skill_profile = StudentSkillProfile.objects.filter(student=student).first() if assessment else None

    career_recommendations = []
    seen_categories = set()
    for course_assessment in completed_assessments:
        if course_assessment.career_category in seen_categories:
            continue
        seen_categories.add(course_assessment.career_category)
        skill_scores = get_assessment_skill_scores(
            course_assessment, course_assessment.career_category
        )
        course_paths = list(CareerPath.objects.filter(
            category=course_assessment.career_category
        ))
        for path in course_paths:
            path.compatibility_score = calculate_career_path_compatibility(
                course_assessment, path, skill_scores
            )
            path.assessment_category_display = course_assessment.get_career_category_display()
        course_paths.sort(
            key=lambda path: (
                path.compatibility_score,
                path.success_rate,
                path.name.lower(),
            ),
            reverse=True,
        )
        career_recommendations.extend(course_paths[:3])

    career_recommendations.sort(
        key=lambda path: (
            path.compatibility_score,
            path.success_rate,
            path.name.lower(),
        ),
        reverse=True,
    )

    context = {
        'student': student,
        'assessment': assessment,
        'career_recommendations': career_recommendations,
        'forecast': forecast,
        'skill_profile': skill_profile,
        'skills': skill_profile.get_skills() if skill_profile else {},
        'strengths': skill_profile.get_strengths() if skill_profile else [],
        'weaknesses': skill_profile.get_weaknesses() if skill_profile else [],
        'improvement_areas': forecast.get_improvement_areas() if forecast else [],
        'recommended_subjects': forecast.get_recommended_subjects() if forecast else [],
        'forecast_required_skills': (
            forecast.selected_career_path.get_required_skills()
            if forecast and forecast.selected_career_path else []
        ),
    }
    return render(request, 'profile/public_assessment_results.html', context)


@login_required(login_url='login')
def view_in_demand_careers(request):
    """View top in-demand careers"""
    careers = InDemandCareer.objects.all()
    
    context = {'careers': careers}
    return render(request, 'career/in_demand_careers.html', context)


@login_required(login_url='login')
def job_market_matching(request):
    """Always show top in-demand careers and personalize matches when possible."""
    student = request.user
    latest_assessment = StudentAssessment.objects.filter(
        student=student,
        status='completed',
        responses__isnull=False,
    ).order_by('-started_at', '-pk').first()
    student_skills = (
        get_assessment_skill_scores(latest_assessment)
        if latest_assessment else {}
    )
    if latest_assessment:
        latest_assessment.total_score = calculate_assessment_score(latest_assessment)
        latest_assessment.save(update_fields=['total_score'])

    # Match jobs against the student's assessed/recommended skills.
    # Compare against the configured top 20 opportunities and keep every one
    # visible, including careers with no exact skill overlap yet.
    all_careers = InDemandCareer.objects.order_by('rank')[:20]
    matched_careers = []

    for career in all_careers:
        required_skills = career.get_required_skills()
        matched_skills = []
        if student_skills and required_skills:
            normalized_scores = {
                str(skill).strip().lower(): min(5.0, max(0.0, float(score)))
                for skill, score in student_skills.items()
            }
            matched_skills = [
                skill for skill in required_skills
                if normalized_scores.get(str(skill).strip().lower(), 0) > 0
            ]
            match_score = round(
                sum(
                    normalized_scores.get(str(skill).strip().lower(), 0)
                    for skill in required_skills
                ) / (len(required_skills) * 5) * 100,
                2,
            )
        elif latest_assessment:
            # Imported tests may only have an answer key. Use related paths
            # from the assessed category when no named skill ratings exist.
            related_paths = [
                path for path in career.related_careers.all()
                if path.category == latest_assessment.career_category
            ]
            match_score = max((
                calculate_career_path_compatibility(
                    latest_assessment,
                    path,
                    get_assessment_skill_scores(latest_assessment, path.category),
                )
                for path in related_paths
            ), default=0)
        else:
            match_score = 0

        matched_careers.append({
            'career': career,
            'match_score': match_score,
            'required_skills': required_skills,
            'matched_skills': matched_skills,
        })

    # Sort by match score
    matched_careers.sort(
        key=lambda item: (item['match_score'], -item['career'].rank),
        reverse=True,
    )

    context = {
        'matched_careers': matched_careers,
        'has_assessment_results': latest_assessment is not None,
    }
    return render(request, 'career/job_market_matching.html', context)


# ===== ADMIN/COUNSELOR VIEWS =====

@login_required(login_url='login')
def counselor_dashboard(request):
    """Counselor dashboard for monitoring students"""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard')
    
    # Get statistics
    total_students = StudentUser.objects.filter(is_superuser=False, is_staff=False).count()
    completed_students = StudentAssessment.objects.filter(
        status='completed',
        student__is_superuser=False,
        student__is_staff=False,
    ).values('student_id').distinct().count()
    flagged_reports = StudentReport.objects.filter(is_flagged=True).count()
    
    # Get recent reports
    recent_reports = StudentReport.objects.all().order_by('-updated_at')[:10]
    
    context = {
        'total_students': total_students,
        'completed_students': completed_students,
        'flagged_reports': flagged_reports,
        'recent_reports': recent_reports,
    }
    return render(request, 'admin/counselor_dashboard.html', context)


@login_required(login_url='login')
@never_cache
def student_report(request, student_id):
    """View detailed student report"""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard')
    
    student = get_object_or_404(StudentUser, id=student_id)
    report = StudentReport.objects.get(student=student)
    assessment = StudentAssessment.objects.filter(student=student).order_by('-started_at', '-pk').first()
    recommendation = CareerRecommendation.objects.filter(student=student).first()
    forecast = AcademicForecast.objects.filter(student=student).first()
    
    if request.method == 'POST':
        form = CounselorNotesForm(request.POST)
        if form.is_valid():
            report.counselor_notes = form.cleaned_data['notes']
            report.is_flagged = form.cleaned_data['is_flagged']
            report.save()
            messages.success(request, 'Notes updated successfully!')
    else:
        form = CounselorNotesForm(initial={
            'notes': report.counselor_notes,
            'is_flagged': report.is_flagged,
        })
    
    context = {
        'student': student,
        'report': report,
        'assessment': assessment,
        'recommendation': recommendation,
        'forecast': forecast,
        'forecast_improvement_areas': forecast.get_improvement_areas() if forecast else [],
        'forecast_recommended_subjects': forecast.get_recommended_subjects() if forecast else [],
        'form': form,
    }
    return render(request, 'admin/student_report.html', context)


@login_required(login_url='login')
def students_list(request):
    """List all students for counselor/admin"""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard')
    
    students = list(
        StudentUser.objects.filter(is_superuser=False, is_staff=False)
        .order_by('-date_joined')
    )
    latest_assessments = {}
    for assessment in StudentAssessment.objects.filter(
        student_id__in=[student.pk for student in students]
    ).order_by('-started_at', '-pk'):
        latest_assessments.setdefault(assessment.student_id, assessment)
    for student in students:
        # StudentAssessment is a one-to-many relation; the student's current
        # status should reflect their most recent attempt.
        student.assessment = latest_assessments.get(student.pk)

    status = request.GET.get('status')
    if status == 'completed':
        students = [
            student for student in students
            if student.assessment and student.assessment.status == 'completed'
        ]
    elif status == 'pending':
        students = [
            student for student in students
            if not student.assessment or student.assessment.status != 'completed'
        ]
    
    context = {'students': students}
    return render(request, 'admin/students_list.html', context)


@login_required(login_url='login')
@never_cache
def delete_student(request, student_id):
    """Allow staff to remove a student record after an explicit confirmation."""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard')

    student = get_object_or_404(
        StudentUser,
        pk=student_id,
        is_staff=False,
        is_superuser=False,
    )
    if request.method == 'POST':
        student_name = student.get_full_name() or student.student_id
        student.delete()
        messages.success(request, f'Student record for {student_name} was deleted.')
        return redirect('students_list')

    return render(request, 'admin/delete_student.html', {'student': student})


@login_required(login_url='login')
@never_cache
def assessment_tests_admin(request):
    """Staff interface for managing assessment library files."""
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard')

    library_form = AssessmentLibraryFileForm(initial={'is_active': True})

    if request.method == 'POST' and request.POST.get('form_type') == 'library_file':
        library_form = AssessmentLibraryFileForm(request.POST, request.FILES)
        if library_form.is_valid():
            library_file = library_form.save(commit=False)
            library_file.uploaded_by = request.user
            parsed_questions = library_form.parsed_questions
            with transaction.atomic():
                AssessmentQuestion.objects.filter(
                    source_file__course_category=library_file.course_category,
                    source_file__is_active=True,
                ).update(is_active=False)
                AssessmentLibraryFile.objects.filter(
                    course_category=library_file.course_category,
                    is_active=True,
                ).update(is_active=False)
                library_file.save()
                for parsed in parsed_questions:
                    question = AssessmentQuestion(
                        question_text=parsed['question_text'],
                        question_type='aptitude',
                        category=library_file.get_course_category_display(),
                        career_categories=json.dumps([library_file.course_category]),
                        order=parsed['number'],
                        correct_option=parsed['correct_option'],
                        source_file=library_file,
                        is_active=True,
                    )
                    question.set_options([
                        {'text': text, 'points': {}}
                        for text in parsed['options'].values()
                    ])
                    question.save()
            messages.success(request, f'"{library_file.title}" was added to the assessment library.')
            return redirect('/counselor/assessment-tests/')
        messages.error(request, 'Please correct the library file form below.')
    elif request.method == 'POST':
        messages.error(request, 'Adding assessment tests is disabled on this page.')
        return redirect('/counselor/assessment-tests/')

    files_by_category = {label: [] for _, label in COURSE_CATEGORY_CHOICES}
    for library_file in AssessmentLibraryFile.objects.select_related('uploaded_by'):
        files_by_category.setdefault(library_file.get_course_category_display(), []).append(library_file)

    context = {
        'library_form': library_form,
        'files_by_category': files_by_category,
        'file_count': AssessmentLibraryFile.objects.count(),
        'active_file_count': AssessmentLibraryFile.objects.filter(is_active=True).count(),
        'library_category_count': sum(bool(files) for files in files_by_category.values()),
    }
    return render(request, 'admin/assessment_tests.html', context)


@login_required(login_url='login')
@require_http_methods(["POST"])
@csrf_protect
def toggle_assessment_library_file_status(request, file_id):
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard')

    library_file = get_object_or_404(AssessmentLibraryFile, id=file_id)
    library_file.is_active = not library_file.is_active
    library_file.save(update_fields=['is_active'])

    status_label = 'activated' if library_file.is_active else 'archived'
    messages.success(request, f'"{library_file.title}" {status_label}.')
    return redirect('/counselor/assessment-tests/')


@login_required(login_url='login')
@require_http_methods(["POST"])
@csrf_protect
def delete_assessment_library_file(request, file_id):
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard')

    library_file = get_object_or_404(AssessmentLibraryFile, id=file_id)
    title = library_file.title
    if library_file.file:
        library_file.file.delete(save=False)
    if library_file.answer_key:
        library_file.answer_key.delete(save=False)
    library_file.delete()

    messages.success(request, f'"{title}" was deleted from the assessment library.')
    return redirect('/counselor/assessment-tests/')


@login_required(login_url='login')
def download_assessment_library_file(request, file_id):
    """Download an active library file for the student's selected category."""
    library_file = get_object_or_404(
        AssessmentLibraryFile,
        pk=file_id,
        is_active=True,
    )
    has_matching_assessment = StudentAssessment.objects.filter(
        student=request.user,
        status='in_progress',
        career_category=library_file.course_category,
    ).exists()
    if not has_matching_assessment:
        raise Http404('This assessment material is not available for your assessment.')

    return FileResponse(
        library_file.file.open('rb'),
        as_attachment=True,
        filename=library_file.filename,
    )


# ===== HELPER FUNCTIONS =====

def calculate_assessment_score(assessment):
    """Calculate the assessment result as the percentage answered correctly."""
    responses = list(
        AssessmentResponse.objects.filter(assessment=assessment).select_related('question')
    )
    keyed_responses = [
        response for response in responses if response.question.correct_option
    ]

    if keyed_responses:
        total_weight = sum(get_question_difficulty_weight(response.question) for response in keyed_responses)
        earned_weight = sum(
            get_question_difficulty_weight(response.question)
            for response in keyed_responses
            if chr(65 + response.selected_option).upper()
            == response.question.correct_option.strip().upper()
        )
        return round((earned_weight / total_weight) * 100, 2) if total_weight else 0

    scored_responses = [
        response for response in responses
        if 'Assessment Score' in response.get_points_earned()
    ]

    if scored_responses:
        correct_count = sum(
            response.get_points_earned().get('Assessment Score') == 5
            for response in scored_responses
        )
        return round((correct_count / len(scored_responses)) * 100, 2)

    # Older self-rating attempts stored skill points (1-5) without a separate
    # assessment score. Convert their mean rating to a real percentage.
    ratings = []
    for response in responses:
        points = response.get_points_earned()
        if isinstance(points, dict):
            for skill, value in points.items():
                if skill == 'Assessment Score':
                    continue
                try:
                    ratings.append(float(value))
                except (TypeError, ValueError):
                    continue
    if not ratings:
        return 0
    normalized_ratings = [min(5.0, max(0.0, rating)) for rating in ratings]
    return round((sum(normalized_ratings) / (len(normalized_ratings) * 5)) * 100, 2)


def get_question_difficulty_weight(question):
    """Use the exam's 1/2/3 point weighting for easy, medium, and hard items."""
    return {'easy': 1, 'medium': 2, 'hard': 3}.get(question.difficulty, 2)


def get_assessment_analysis(assessment):
    """Build separate aptitude, skills, and personality result summaries."""
    labels = {
        'aptitude': 'Aptitude Analysis',
        'skill': 'Skills Analysis',
        'personality': 'Personality Analysis',
    }
    grouped = {
        key: {
            'key': key,
            'label': label,
            'total': 0,
            'correct': 0,
            'keyed_total': 0,
            'points': {},
        }
        for key, label in labels.items()
    }

    for response in assessment.responses.select_related('question'):
        group = grouped.get(response.question.question_type)
        if not group:
            continue
        group['total'] += 1
        if response.question.correct_option:
            group['keyed_total'] += 1
            is_correct = (
                chr(65 + response.selected_option).upper()
                == response.question.correct_option.strip().upper()
            )
            group['correct'] += int(is_correct)

        for dimension, value in response.get_points_earned().items():
            if dimension == 'Assessment Score':
                continue
            try:
                group['points'][dimension] = group['points'].get(dimension, 0) + float(value)
            except (TypeError, ValueError):
                continue

    results = []
    for group in grouped.values():
        if not group['total']:
            continue
        if group['keyed_total']:
            keyed_responses = [
                response for response in assessment.responses.select_related('question')
                if response.question.question_type == group['key'] and response.question.correct_option
            ]
            total_weight = sum(get_question_difficulty_weight(response.question) for response in keyed_responses)
            earned_weight = sum(
                get_question_difficulty_weight(response.question)
                for response in keyed_responses
                if chr(65 + response.selected_option).upper()
                == response.question.correct_option.strip().upper()
            )
            group['score'] = round((earned_weight / total_weight) * 100, 2) if total_weight else 0
        elif group['points']:
            dimension_scores = [
                min(100, (value / (group['total'] * 5)) * 100)
                for value in group['points'].values()
            ]
            group['score'] = round(sum(dimension_scores) / len(dimension_scores), 2)
        else:
            group['score'] = 0
        group['top_dimensions'] = sorted(
            group['points'].items(), key=lambda item: item[1], reverse=True
        )[:5]
        results.append(group)
    return results


def get_assessment_response_details(assessment):
    """Return every completed answer with its selected and correct result."""
    response_details = []
    responses = assessment.responses.select_related('question').order_by('question__order')

    for response in responses:
        options = response.question.get_normalized_options()
        selected_answer = (
            options[response.selected_option]['text']
            if 0 <= response.selected_option < len(options)
            else 'Answer unavailable'
        )
        correct_index = (
            ord(response.question.correct_option.strip().upper()) - 65
            if response.question.correct_option else None
        )
        correct_answer = (
            options[correct_index]['text']
            if correct_index is not None and 0 <= correct_index < len(options)
            else 'Not provided'
        )
        is_correct = (
            correct_index is not None and response.selected_option == correct_index
        )
        response_details.append({
            'response': response,
            'selected_answer': selected_answer,
            'correct_answer': correct_answer,
            'is_correct': is_correct,
            'has_answer_key': correct_index is not None,
            'points_earned': response.get_points_earned(),
        })

    return response_details


def question_matches_career(question, career_category):
    """Check whether an assessment question belongs to a career category."""
    category = str(career_category or '').strip().lower()
    linked_categories = {
        str(value).strip().lower() for value in question.get_career_categories()
    }
    if linked_categories:
        return category in linked_categories

    mapped_categories = QUESTION_CAREER_CATEGORY_MAP.get(question.category, [])
    return category in {str(value).strip().lower() for value in mapped_categories}


def get_assessment_skill_scores(assessment, career_category=None):
    """Average named skill evidence on its original 1-5 rating scale."""
    skill_scores = {}
    skill_counts = {}
    responses = assessment.responses.select_related('question').all()
    if career_category:
        responses = [
            response for response in responses
            if question_matches_career(response.question, career_category)
        ]
    for response in responses:
        points = response.get_points_earned()
        if isinstance(points, dict):
            for skill, score in points.items():
                if skill != 'Assessment Score':
                    try:
                        numeric_score = float(score)
                    except (TypeError, ValueError):
                        continue
                    skill_scores[skill] = skill_scores.get(skill, 0) + numeric_score
                    skill_counts[skill] = skill_counts.get(skill, 0) + 1
    return {
        skill: round(total / skill_counts[skill], 2)
        for skill, total in skill_scores.items()
    }


def get_connected_assessment_score(assessment, career_category):
    """Return the answer-key percentage for questions linked to one career."""
    responses = [
        response for response in assessment.responses.select_related('question').all()
        if question_matches_career(response.question, career_category)
    ]
    keyed_responses = [response for response in responses if response.question.correct_option]
    if keyed_responses:
        total_weight = sum(get_question_difficulty_weight(response.question) for response in keyed_responses)
        earned_weight = sum(
            get_question_difficulty_weight(response.question)
            for response in keyed_responses
            if chr(65 + response.selected_option).upper()
            == response.question.correct_option.strip().upper()
        )
        return round((earned_weight / total_weight) * 100, 2) if total_weight else 0

    scored_responses = [
        response for response in responses
        if 'Assessment Score' in response.get_points_earned()
    ]
    if scored_responses:
        correct_count = sum(
            response.get_points_earned().get('Assessment Score') == 5
            for response in scored_responses
        )
        return round((correct_count / len(scored_responses)) * 100, 2)
    return 0


def rank_recommended_career_paths(career_paths, skill_profile=None):
    """Put the strongest recommendation first using assessed skills and outcomes."""
    paths = list(career_paths)
    if isinstance(skill_profile, dict):
        skill_scores = skill_profile
    else:
        skill_scores = skill_profile.get_skills() if skill_profile else {}
    skill_scores = {
        str(skill).strip().lower(): float(score)
        for skill, score in skill_scores.items()
        if skill != 'Assessment Score'
    }

    def path_score(path):
        matched_score = sum(
            skill_scores.get(str(skill).strip().lower(), 0)
            for skill in path.get_required_skills()
        )
        return matched_score, path.success_rate

    return sorted(paths, key=path_score, reverse=True)


def sort_career_paths_by_compatibility(assessment, career_paths):
    """Return displayed career paths from highest compatibility to lowest."""
    paths = list(career_paths)
    if not assessment:
        return paths

    for path in paths:
        path.compatibility_score = calculate_career_path_compatibility(
            assessment,
            path,
            get_assessment_skill_scores(assessment, path.category),
        )

    return sorted(
        paths,
        key=lambda path: (
            path.compatibility_score,
            path.success_rate,
            path.name.lower(),
        ),
        reverse=True,
    )


def calculate_career_path_compatibility(assessment, career_path, skill_scores=None):
    """Calculate compatibility for one career path, not the overall test score."""
    if not career_path:
        return 0

    if skill_scores is None:
        skill_profile = StudentSkillProfile.objects.filter(student=assessment.student).first()
        skill_scores = skill_profile.get_skills() if skill_profile else {}

    named_skills = {
        str(skill).strip().lower(): float(score)
        for skill, score in skill_scores.items()
        if skill != 'Assessment Score'
    }
    required_skills = career_path.get_required_skills()

    if named_skills and required_skills:
        matched_score = sum(
            named_skills.get(str(skill).strip().lower(), 0)
            for skill in required_skills
        )
        maximum_score = len(required_skills) * 5
        return round(min(100, (matched_score / maximum_score) * 100), 2)

    # Imported answer-key assessments do not always map questions to named
    # skills. Scale the assessment result by this path's relative outcome rate
    # so the displayed value remains path-specific rather than copying the
    # overall assessment percentage.
    assessment_score = get_connected_assessment_score(
        assessment, career_path.category
    )
    if career_path.success_rate:
        return round(min(100, assessment_score * career_path.success_rate / 100), 2)
    return round(min(100, assessment_score), 2)


def generate_career_recommendations(student, assessment):
    """Generate AI-based career recommendations"""
    # Aggregate skill scores from responses
    skill_scores = {}
    responses = AssessmentResponse.objects.filter(assessment=assessment)
    
    for response in responses:
        points = response.get_points_earned()
        if isinstance(points, dict):
            for skill, score in points.items():
                if skill != 'Assessment Score':
                    skill_scores[skill] = skill_scores.get(skill, 0) + score
    
    # Find matching career paths
    career_paths = CareerPath.objects.filter(category=assessment.career_category)
    recommendations = []
    
    for path in career_paths:
        match_score = 0
        required_skills = path.get_required_skills()
        matched_skills = []
        
        for skill in required_skills:
            if skill in skill_scores:
                match_score += skill_scores[skill]
                matched_skills.append(skill)
        
        if match_score > 0:
            recommendations.append((path, match_score, matched_skills))

    # Aptitude uploads can include an answer key without mapping each question
    # to a named skill. Keep those recommendations inside the assessed category.
    if not recommendations:
        assessment_score = assessment.total_score or calculate_assessment_score(assessment)
        recommendations = [
            (path, assessment_score, [])
            for path in career_paths.order_by('-success_rate', 'name')
        ]
    
    # Sort by the same compatibility value shown to the user so the first
    # recommendation is always the strongest career match.
    recommendations.sort(
        key=lambda item: (
            calculate_career_path_compatibility(assessment, item[0], skill_scores),
            item[1],
            len(item[2]),
            item[0].name.lower(),
        ),
        reverse=True,
    )
    top_paths = [x[0] for x in recommendations[:3]]
    
    # Update skill profile
    skill_profile, _ = StudentSkillProfile.objects.get_or_create(student=student)
    skill_profile.set_skills(skill_scores)
    strength_list = sorted(skill_scores.items(), key=lambda x: x[1], reverse=True)[:5]
    skill_profile.set_strengths(strength_list)
    skill_profile.save()

    compatibility_score = (
        calculate_career_path_compatibility(
            assessment, top_paths[0], skill_scores
        ) if top_paths else 0
    )
    
    # Create or update recommendation
    recommendation, _ = CareerRecommendation.objects.update_or_create(
        student=student,
        defaults={
            'recommendation_text': generate_recommendation_text(recommendations[:3], skill_scores),
            'compatibility_score': min(compatibility_score, 100),
        }
    )
    recommendation.career_paths.set(top_paths)


def score_assessment_answer(question, selected_option):
    """Translate an answer into career skill evidence for the recommendation engine."""
    category = question.category.lower()
    text = question.question_text.lower()
    skills_by_category = {
        'technical skills': ['Python', 'JavaScript', 'Programming', 'Problem Solving'],
        'academic skills': ['Mathematics', 'Statistics', 'Physics', 'Analytical Thinking'],
        'communication': ['Communication', 'Report Writing', 'Customer Service', 'Teaching'],
        'analytical skills': ['Analysis', 'Problem Solving', 'Critical Thinking', 'Attention to Detail'],
        'work style': ['Research', 'Analysis', 'Problem Solving'],
        'interpersonal': ['Empathy', 'Compassion', 'Customer Service', 'Teaching'],
        'stress management': ['Decision Making', 'Attention to Detail', 'Problem Solving'],
        'risk attitude': ['Risk Management', 'Innovation', 'Business Acumen'],
        'work environment': ['Organization', 'Attention to Detail', 'Compliance'],
        'mathematics': ['Mathematics', 'Statistics', 'Problem Solving'],
        'logical reasoning': ['Logical Reasoning', 'Analysis', 'Critical Thinking'],
        'language': ['Communication', 'Report Writing'],
        'verbal reasoning': ['Communication', 'Analysis'],
    }
    skills = skills_by_category.get(category, [])

    # The aptitude questions have one correct option. Give correct answers full
    # evidence and incorrect answers a small amount so the result stays useful.
    correct_answers = {
        'solve: if 5 apples': 3,
        'what is the next number': 3,
        'which word is spelled correctly': 1,
        'complete the analogy': 2,
    }
    correct_index = next((index for prompt, index in correct_answers.items() if text.startswith(prompt)), None)
    if correct_index is not None:
        value = 5 if selected_option == correct_index else 1
    else:
        # Self-ratings use the selected level (1 to 5) as evidence strength.
        value = min(5, max(1, selected_option + 1))

    return {skill: value for skill in skills}


def generate_recommendation_text(recommendations, skill_scores):
    """Explain which answer signals support the suggested career paths."""
    if not recommendations:
        return (
            'Your answers did not strongly match the skills listed for a specific career path yet. '
            'Review your skill profile and explore the available paths to find areas you would like to develop.'
        )

    strongest_skills = sorted(skill_scores.items(), key=lambda item: item[1], reverse=True)[:3]
    strength_text = ', '.join(skill for skill, _ in strongest_skills)
    path_reasons = []
    for path, _score, matched_skills in recommendations:
        path_reasons.append(f"{path.name} (matches: {', '.join(matched_skills[:3])})")

    opening = f"Your strongest assessment signals were {strength_text}. " if strength_text else ''
    return opening + 'Career paths that align with those answers: ' + '; '.join(path_reasons) + '.'


def get_completed_assessment_for_category(student, career_category):
    """Get the completed attempt whose answers belong to a selected career."""
    return StudentAssessment.objects.filter(
        student=student,
        status='completed',
        career_category=career_category,
    ).order_by('-started_at', '-pk').first()


def generate_success_prediction(student, career_path, assessment=None):
    """Predict student's success in a career path"""
    assessment = assessment or get_completed_assessment_for_category(
        student, career_path.category
    )
    if not assessment:
        return 0.0

    return calculate_career_path_compatibility(
        assessment,
        career_path,
        get_assessment_skill_scores(assessment, career_path.category),
    )


def get_improvement_areas(student, career_path, assessment=None):
    """Identify areas for improvement"""
    assessment = assessment or get_completed_assessment_for_category(
        student, career_path.category
    )
    if not assessment:
        return career_path.get_required_skills()
    
    improvements = []
    required_skills = career_path.get_required_skills()
    student_skills = get_assessment_skill_scores(assessment, career_path.category)
    
    for req_skill in required_skills:
        if req_skill not in student_skills or student_skills.get(req_skill, 0) < 3:
            improvements.append(req_skill)
    
    return improvements[:5]


def calculate_skill_match(student_skills, required_skills_json_str):
    """Calculate percentage match between student skills and required skills"""
    if isinstance(required_skills_json_str, str):
        import json
        try:
            required_skills = json.loads(required_skills_json_str)
        except:
            required_skills = []
    else:
        required_skills = required_skills_json_str
    
    if not required_skills:
        return 0
    
    normalized_student_skills = {str(skill).strip().lower() for skill in student_skills}
    matches = 0
    for skill in required_skills:
        if str(skill).strip().lower() in normalized_student_skills:
            matches += 1
    
    return (matches / len(required_skills)) * 100
