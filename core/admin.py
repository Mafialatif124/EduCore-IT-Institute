from django.contrib import admin
from .models import (Profile, Course, Admission, Enrollment, Lesson, LessonProgress, Attendance,
    Assignment, Submission, Quiz, Question, QuizAttempt, FeeRecord, FeePayment, Certificate,
    Notice, News, ContactInquiry, Subject, Notification)

admin.site.site_header = 'EduCore Institute Administration'
admin.site.site_title = 'EduCore Admin'
admin.site.index_title = 'Institute Management'

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'duration', 'fee', 'published', 'instructor')
    list_filter = ('category', 'published')
    search_fields = ('title', 'description')
    prepopulated_fields = {'slug': ('title',)}

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'course', 'instructor')
    search_fields = ('code', 'title')

@admin.register(Admission)
class AdmissionAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'course', 'status', 'submitted_at')
    list_filter = ('status', 'course')
    search_fields = ('full_name', 'email', 'phone')

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'status', 'enrolled_at')
    list_filter = ('status', 'course')
    search_fields = ('student__username', 'course__title')

@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'due_date', 'created_at')
    list_filter = ('course',)
    search_fields = ('title', 'instructions')

@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('assignment', 'student', 'submitted_at', 'marks')
    list_filter = ('assignment__course',)
    search_fields = ('assignment__title', 'student__username')

@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'course')
    list_filter = ('course',)

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('quiz', 'text', 'correct')
    list_filter = ('quiz__course',)

@admin.register(FeeRecord)
class FeeRecordAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'amount', 'paid', 'status', 'due_date')
    list_filter = ('status', 'course')

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'date', 'present')
    list_filter = ('course', 'present', 'date')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')

for model in [Profile, Lesson, LessonProgress, QuizAttempt, FeePayment, Certificate, Notice, News, ContactInquiry]:
    admin.site.register(model)
