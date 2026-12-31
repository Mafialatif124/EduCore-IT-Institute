from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('courses/', views.courses, name='courses'),
    path('courses/<slug:slug>/', views.course_detail, name='course_detail'),
    path('admissions/', views.admission, name='admission'),
    path('contact/', views.contact, name='contact'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('teacher-login/', views.teacher_login, name='teacher_login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('enroll/<int:course_id>/', views.enroll, name='enroll'),
    path('learn/<int:course_id>/', views.learn, name='learn'),
    path('lesson/<int:lesson_id>/complete/', views.complete_lesson, name='complete_lesson'),
    path('quiz/<int:quiz_id>/', views.take_quiz, name='take_quiz'),
    path('assignment/<int:assignment_id>/submit/', views.submit_assignment, name='submit_assignment'),
    path('fees/', views.fees, name='fees'),
    path('attendance/', views.attendance, name='attendance'),
    path('certificates/', views.certificates, name='certificates'),
    path('certificate/<int:cert_id>/', views.certificate_pdf, name='certificate_pdf'),
    path('portal/admissions/', views.manage_admissions, name='manage_admissions'),
    path('portal/admission/<int:app_id>/<str:decision>/', views.admission_decision, name='admission_decision'),
    path('portal/reports/', views.reports, name='reports'),
    path('portal/notice/', views.create_notice, name='create_notice'),
]
