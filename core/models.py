from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator

class Profile(models.Model):
    ROLE_CHOICES=[('student','Student'),('teacher','Teacher'),('admin','Administrator')]
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name='profile')
    role=models.CharField(max_length=12,choices=ROLE_CHOICES,default='student')
    phone=models.CharField(max_length=30,blank=True)
    bio=models.TextField(blank=True)
    def __str__(self): return f'{self.user.username} ({self.role})'

class Course(models.Model):
    title=models.CharField(max_length=180)
    slug=models.SlugField(unique=True)
    category=models.CharField(max_length=80,default='Technology')
    description=models.TextField()
    duration=models.CharField(max_length=80,default='8 weeks')
    fee=models.DecimalField(max_digits=10,decimal_places=2,default=0)
    instructor=models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True,related_name='teaching_courses')
    image=models.ImageField(upload_to='courses/',blank=True,null=True)
    published=models.BooleanField(default=True)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class Admission(models.Model):
    STATUS=[('pending','Pending'),('approved','Approved'),('rejected','Rejected')]
    full_name=models.CharField(max_length=150); email=models.EmailField(); phone=models.CharField(max_length=30)
    course=models.ForeignKey(Course,on_delete=models.PROTECT,related_name='applications')
    education=models.CharField(max_length=150,blank=True); message=models.TextField(blank=True)
    status=models.CharField(max_length=12,choices=STATUS,default='pending')
    submitted_at=models.DateTimeField(auto_now_add=True)
    def __str__(self): return f'{self.full_name} - {self.course}'

class Enrollment(models.Model):
    STATUS=[('active','Active'),('completed','Completed'),('withdrawn','Withdrawn')]
    student=models.ForeignKey(User,on_delete=models.CASCADE,related_name='enrollments')
    course=models.ForeignKey(Course,on_delete=models.CASCADE,related_name='enrollments')
    status=models.CharField(max_length=12,choices=STATUS,default='active')
    enrolled_at=models.DateTimeField(auto_now_add=True)
    class Meta: unique_together=('student','course')
    def __str__(self): return f'{self.student} - {self.course}'

class Lesson(models.Model):
    course=models.ForeignKey(Course,on_delete=models.CASCADE,related_name='lessons')
    title=models.CharField(max_length=180); description=models.TextField(blank=True)
    video_url=models.URLField(blank=True); resource=models.FileField(upload_to='lessons/',blank=True,null=True)
    order=models.PositiveIntegerField(default=1)
    class Meta: ordering=['order']
    def __str__(self): return self.title

class LessonProgress(models.Model):
    student=models.ForeignKey(User,on_delete=models.CASCADE)
    lesson=models.ForeignKey(Lesson,on_delete=models.CASCADE)
    completed=models.BooleanField(default=False)
    completed_at=models.DateTimeField(null=True,blank=True)
    class Meta: unique_together=('student','lesson')

class Attendance(models.Model):
    student=models.ForeignKey(User,on_delete=models.CASCADE,related_name='attendance_records')
    course=models.ForeignKey(Course,on_delete=models.CASCADE)
    date=models.DateField(default=timezone.localdate)
    present=models.BooleanField(default=True)
    remarks=models.CharField(max_length=250,blank=True)
    class Meta: unique_together=('student','course','date')

class Assignment(models.Model):
    course=models.ForeignKey(Course,on_delete=models.CASCADE,related_name='assignments')
    title=models.CharField(max_length=180); instructions=models.TextField()
    due_date=models.DateField(null=True,blank=True)
    attachment=models.FileField(upload_to='assignments/',blank=True,null=True)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class Submission(models.Model):
    assignment=models.ForeignKey(Assignment,on_delete=models.CASCADE,related_name='submissions')
    student=models.ForeignKey(User,on_delete=models.CASCADE)
    answer=models.TextField(blank=True); file=models.FileField(upload_to='submissions/',blank=True,null=True)
    submitted_at=models.DateTimeField(auto_now_add=True)
    marks=models.PositiveIntegerField(null=True,blank=True); feedback=models.TextField(blank=True)
    class Meta: unique_together=('assignment','student')

class Quiz(models.Model):
    course=models.ForeignKey(Course,on_delete=models.CASCADE,related_name='quizzes')
    title=models.CharField(max_length=180); description=models.TextField(blank=True)
    def __str__(self): return self.title

class Question(models.Model):
    quiz=models.ForeignKey(Quiz,on_delete=models.CASCADE,related_name='questions')
    text=models.CharField(max_length=500)
    option_a=models.CharField(max_length=250); option_b=models.CharField(max_length=250)
    option_c=models.CharField(max_length=250); option_d=models.CharField(max_length=250)
    correct=models.CharField(max_length=1,choices=[('A','A'),('B','B'),('C','C'),('D','D')])
    def __str__(self): return self.text

class QuizAttempt(models.Model):
    quiz=models.ForeignKey(Quiz,on_delete=models.CASCADE)
    student=models.ForeignKey(User,on_delete=models.CASCADE)
    score=models.PositiveIntegerField(default=0); total=models.PositiveIntegerField(default=0)
    attempted_at=models.DateTimeField(auto_now_add=True)

class FeeRecord(models.Model):
    STATUS=[('unpaid','Unpaid'),('partial','Partially paid'),('paid','Paid')]
    student=models.ForeignKey(User,on_delete=models.CASCADE,related_name='fees')
    course=models.ForeignKey(Course,on_delete=models.PROTECT)
    amount=models.DecimalField(max_digits=10,decimal_places=2)
    paid=models.DecimalField(max_digits=10,decimal_places=2,default=0)
    due_date=models.DateField(null=True,blank=True)
    status=models.CharField(max_length=12,choices=STATUS,default='unpaid')
    created_at=models.DateTimeField(auto_now_add=True)
    def save(self,*args,**kwargs):
        self.status='paid' if self.paid>=self.amount else ('partial' if self.paid>0 else 'unpaid')
        super().save(*args,**kwargs)
    @property
    def balance(self): return self.amount-self.paid

class FeePayment(models.Model):
    fee_record=models.ForeignKey(FeeRecord,on_delete=models.CASCADE,related_name='payments')
    amount=models.DecimalField(max_digits=10,decimal_places=2)
    reference=models.CharField(max_length=80,blank=True)
    paid_at=models.DateTimeField(auto_now_add=True)

class Certificate(models.Model):
    student=models.ForeignKey(User,on_delete=models.CASCADE)
    course=models.ForeignKey(Course,on_delete=models.CASCADE)
    certificate_code=models.CharField(max_length=40,unique=True)
    issued_at=models.DateTimeField(auto_now_add=True)

class Notice(models.Model):
    title=models.CharField(max_length=180); body=models.TextField()
    published=models.BooleanField(default=True); created_at=models.DateTimeField(auto_now_add=True)

class News(models.Model):
    title=models.CharField(max_length=180); body=models.TextField(); published=models.BooleanField(default=True)
    created_at=models.DateTimeField(auto_now_add=True)

class ContactInquiry(models.Model):
    name=models.CharField(max_length=120); email=models.EmailField(); subject=models.CharField(max_length=180)
    message=models.TextField(); created_at=models.DateTimeField(auto_now_add=True); resolved=models.BooleanField(default=False)


class Subject(models.Model):
    title = models.CharField(max_length=160)
    code = models.CharField(max_length=30, unique=True)
    description = models.TextField(blank=True)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='subjects', null=True, blank=True)
    instructor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='teaching_subjects')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['title']

    def __str__(self):
        return f'{self.code} - {self.title}'


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications', null=True, blank=True)
    title = models.CharField(max_length=180)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title
