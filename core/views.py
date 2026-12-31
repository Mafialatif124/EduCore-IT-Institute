from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db.models import Sum
from django.http import HttpResponse, HttpResponseForbidden
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import (Profile, Course, Admission, Enrollment, Lesson, LessonProgress,
    Attendance, Assignment, Submission, Quiz, Question, QuizAttempt, FeeRecord,
    Certificate, Notice, News, ContactInquiry, Subject, Notification)
from .forms import RegisterForm, AdmissionForm, ContactForm, SubmissionForm

def home(request):
    return render(request, 'core/home.html', {
        'courses': Course.objects.filter(published=True).order_by('id')[:10],
        'news': News.objects.filter(published=True)[:3],
        'notices': Notice.objects.filter(published=True)[:4],
    })

def courses(request):
    return render(request, 'core/courses.html', {'courses': Course.objects.filter(published=True)})

def course_detail(request, slug):
    return render(request, 'core/course_detail.html', {'course': get_object_or_404(Course, slug=slug, published=True)})

def admission(request):
    form = AdmissionForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save(); messages.success(request, 'Your admission application has been submitted.'); return redirect('admission')
    return render(request, 'core/admission.html', {'form': form})

def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save(); messages.success(request, 'Thank you. Your inquiry has been received.'); return redirect('contact')
    return render(request, 'core/contact.html', {'form': form})

def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        Profile.objects.update_or_create(user=user, defaults={'phone': form.cleaned_data.get('phone', ''), 'role': 'student'})
        login(request, user)
        messages.success(request, 'Your student account is ready.')
        return redirect('dashboard')
    return render(request, 'core/auth.html', {'form': form, 'heading': 'Create student account', 'button': 'Register'})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('/admin/' if request.user.is_staff else 'dashboard')
    if request.method == 'POST':
        entered_username = request.POST.get('username', '').strip()
        # Resolve username without case sensitivity, then authenticate with its
        # exact stored spelling (Django's default username backend is case-sensitive).
        matched_user = User.objects.filter(username__iexact=entered_username).first()
        username = matched_user.username if matched_user else entered_username
        user = authenticate(request, username=username, password=request.POST.get('password', ''))
        if user is not None:
            login(request, user)
            return redirect('/admin/' if user.is_staff else 'dashboard')
        messages.error(request, 'Username or password is incorrect. For the Admin Panel, use the superuser account created with createsuperuser.')
    return render(request, 'core/login.html')

def teacher_login(request):
    if request.user.is_authenticated:
        profile = getattr(request.user, 'profile', None)
        return redirect('dashboard' if profile and profile.role == 'teacher' else 'login')
    if request.method == 'POST':
        entered_username = request.POST.get('username', '').strip()
        matched_user = User.objects.filter(username__iexact=entered_username).first()
        username = matched_user.username if matched_user else entered_username
        user = authenticate(request, username=username, password=request.POST.get('password', ''))
        profile = getattr(user, 'profile', None) if user else None
        if user and profile and profile.role == 'teacher':
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Teacher account not found or credentials are incorrect. Please use a teacher account.')
    return render(request, 'core/teacher_login.html')


@require_POST
@login_required
def logout_view(request):
    logout(request); return redirect('home')

def is_staff_user(user):
    return user.is_authenticated and (user.is_staff or (hasattr(user, 'profile') and user.profile.role in ['teacher', 'admin']))

def staff_required(view):
    return login_required(user_passes_test(is_staff_user)(view))

@login_required
def dashboard(request):
    profile = getattr(request.user, 'profile', None)
    role = profile.role if profile else ('admin' if request.user.is_staff else 'student')
    if role in ['admin', 'teacher'] or request.user.is_staff:
        return render(request, 'core/staff_dashboard.html', {
            'students': User.objects.filter(profile__role='student').count(),
            'teachers': User.objects.filter(profile__role='teacher').count(),
            'courses': Course.objects.count(), 'subjects': Subject.objects.count(),
            'assignments': Assignment.objects.count(), 'quizzes': Quiz.objects.count(),
            'applications': Admission.objects.filter(status='pending').count(),
            'enrollments': Enrollment.objects.count(),
            'recent_apps': Admission.objects.select_related('course').order_by('-submitted_at')[:6],
        })
    enrollments = Enrollment.objects.filter(student=request.user).select_related('course').prefetch_related('course__subjects', 'course__assignments', 'course__quizzes')
    course_ids = enrollments.values_list('course_id', flat=True)
    attempts = QuizAttempt.objects.filter(student=request.user).select_related('quiz').order_by('-attempted_at')[:5]
    assignments = Assignment.objects.filter(course_id__in=course_ids).select_related('course').order_by('due_date')
    subjects = Subject.objects.filter(course_id__in=course_ids).select_related('course')
    submissions = {s.assignment_id: s for s in Submission.objects.filter(student=request.user, assignment__course_id__in=course_ids)}
    progress_total = Lesson.objects.filter(course_id__in=course_ids).count()
    progress_done = LessonProgress.objects.filter(student=request.user, lesson__course_id__in=course_ids, completed=True).count()
    return render(request, 'core/dashboard.html', {
        'enrollments': enrollments, 'attempts': attempts,
        'fees': FeeRecord.objects.filter(student=request.user).select_related('course'),
        'notices': Notice.objects.filter(published=True)[:5],
        'subjects': subjects, 'assignments': assignments, 'submissions': submissions, 'submitted_ids': list(submissions.keys()),
        'progress_total': progress_total, 'progress_done': progress_done,
        'progress_percent': round(progress_done / progress_total * 100) if progress_total else 0,
        'notifications': Notification.objects.filter(user=request.user)[:5],
    })

@login_required
@require_POST
def enroll(request, course_id):
    course = get_object_or_404(Course, id=course_id, published=True)
    enrollment, created = Enrollment.objects.get_or_create(student=request.user, course=course)
    messages.success(request, 'You are enrolled in ' + course.title + '.' if created else 'You are already enrolled in this course.')
    return redirect('dashboard')

@login_required
def learn(request, course_id):
    enrollment = get_object_or_404(Enrollment.objects.select_related('course'), student=request.user, course_id=course_id)
    lessons = enrollment.course.lessons.all()
    progress = {p.lesson_id: p.completed for p in LessonProgress.objects.filter(student=request.user, lesson__course=enrollment.course)}
    total = lessons.count(); done = sum(1 for value in progress.values() if value)
    assignments = enrollment.course.assignments.all()
    submissions = {s.assignment_id: s for s in Submission.objects.filter(student=request.user, assignment__in=assignments)}
    return render(request, 'core/learn.html', {
        'enrollment': enrollment, 'lessons': lessons, 'progress': round(done / total * 100) if total else 0,
        'lesson_progress': progress, 'completed_lesson_ids': [key for key, value in progress.items() if value], 'assignments': assignments, 'submissions': submissions, 'submitted_ids': list(submissions.keys()),
        'quizzes': enrollment.course.quizzes.prefetch_related('questions').all(),
        'subjects': enrollment.course.subjects.all(),
    })

@login_required
@require_POST
def complete_lesson(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)
    if not Enrollment.objects.filter(student=request.user, course=lesson.course).exists():
        return HttpResponseForbidden('Enrollment required')
    LessonProgress.objects.update_or_create(student=request.user, lesson=lesson, defaults={'completed': True, 'completed_at': timezone.now()})
    messages.success(request, 'Lesson marked complete.')
    return redirect('learn', course_id=lesson.course_id)

@login_required
def take_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz.objects.select_related('course'), id=quiz_id)
    if not Enrollment.objects.filter(student=request.user, course=quiz.course).exists():
        return HttpResponseForbidden('Enroll in this course first.')
    # Keep the learner-facing quiz to ten questions.
    questions = list(quiz.questions.all()[:10])
    if request.method == 'POST':
        total = len(questions)
        score = sum(1 for q in questions if request.POST.get(str(q.id)) == q.correct)
        QuizAttempt.objects.create(quiz=quiz, student=request.user, score=score, total=total)
        return render(request, 'core/quiz_result.html', {'quiz': quiz, 'score': score, 'total': total, 'percent': round(score / total * 100) if total else 0})
    return render(request, 'core/quiz.html', {'quiz': quiz, 'questions': questions})

@login_required
def submit_assignment(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)
    if not Enrollment.objects.filter(student=request.user, course=assignment.course).exists():
        return HttpResponseForbidden('Enrollment required')
    form = SubmissionForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        obj, created = Submission.objects.update_or_create(assignment=assignment, student=request.user, defaults={'answer': form.cleaned_data['answer'], 'file': form.cleaned_data['file']})
        messages.success(request, 'Assignment submitted.')
        return redirect('learn', course_id=assignment.course_id)
    return render(request, 'core/submit.html', {'form': form, 'assignment': assignment})

@login_required
def fees(request):
    return render(request, 'core/fees.html', {'fees': FeeRecord.objects.filter(student=request.user).select_related('course')})

@login_required
def attendance(request):
    return render(request, 'core/attendance.html', {'records': Attendance.objects.filter(student=request.user).select_related('course').order_by('-date')})

@login_required
def certificates(request):
    return render(request, 'core/certificates.html', {'certificates': Certificate.objects.filter(student=request.user).select_related('course')})

@login_required
def certificate_pdf(request, cert_id):
    cert = get_object_or_404(Certificate, id=cert_id, student=request.user)
    try:
        from reportlab.pdfgen import canvas
        response = HttpResponse(content_type='application/pdf'); response['Content-Disposition'] = f'attachment; filename="{cert.certificate_code}.pdf"'
        pdf = canvas.Canvas(response); pdf.setTitle('EduCore Certificate')
        pdf.setFont('Helvetica-Bold', 24); pdf.drawCentredString(300, 740, 'EduCore IT Institute')
        pdf.setFont('Helvetica', 16); pdf.drawCentredString(300, 680, 'Certificate of Completion')
        pdf.drawCentredString(300, 620, 'This certifies that')
        pdf.setFont('Helvetica-Bold', 22); pdf.drawCentredString(300, 575, cert.student.get_full_name() or cert.student.username)
        pdf.setFont('Helvetica', 15); pdf.drawCentredString(300, 525, 'has successfully completed')
        pdf.setFont('Helvetica-Bold', 18); pdf.drawCentredString(300, 485, cert.course.title)
        pdf.setFont('Helvetica', 10); pdf.drawCentredString(300, 420, f'Certificate ID: {cert.certificate_code}')
        pdf.drawCentredString(300, 390, cert.issued_at.strftime('%d %B %Y')); pdf.save(); return response
    except ImportError:
        return HttpResponse('Install reportlab to download PDF certificates.', status=501)

@staff_required
def manage_admissions(request):
    return render(request, 'core/manage_admissions.html', {'applications': Admission.objects.select_related('course').order_by('-submitted_at')})

@staff_required
@require_POST
def admission_decision(request, app_id, decision):
    app = get_object_or_404(Admission, id=app_id)
    if decision not in ['approved', 'rejected']:
        return HttpResponseForbidden()
    app.status = decision; app.save(update_fields=['status'])
    if decision == 'approved':
        user = User.objects.filter(email__iexact=app.email).first()
        if user:
            Enrollment.objects.get_or_create(student=user, course=app.course)
            Notification.objects.create(user=user, title='Admission approved', message=f'Your admission for {app.course.title} has been approved.')
    messages.success(request, f'Application marked {decision}.')
    return redirect('manage_admissions')

@staff_required
def reports(request):
    return render(request, 'core/reports.html', {
        'students': User.objects.filter(profile__role='student').count(),
        'teachers': User.objects.filter(profile__role='teacher').count(),
        'courses': Course.objects.count(), 'enrollments': Enrollment.objects.count(),
        'fees': FeeRecord.objects.aggregate(total=Sum('paid'))['total'] or 0,
        'attendance': Attendance.objects.count(), 'assignments': Assignment.objects.count(),
        'quizzes': Quiz.objects.count(), 'subjects': Subject.objects.count(),
    })

@staff_required
def create_notice(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip(); body = request.POST.get('body', '').strip()
        if title and body:
            Notice.objects.create(title=title, body=body)
            Notification.objects.create(user=None, title=title, message=body)
            messages.success(request, 'Notice published.'); return redirect('dashboard')
        messages.error(request, 'Please enter both title and notice text.')
    return render(request, 'core/create_notice.html')
