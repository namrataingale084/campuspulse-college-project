from django.db import models
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator
class StudentProfile(models.Model):
 user=models.OneToOneField(User,on_delete=models.CASCADE,related_name='student_profile')
 college=models.CharField(max_length=150)
 department=models.CharField(max_length=120)
 roll_number=models.CharField(max_length=50)
 phone=models.CharField(max_length=20)
 def __str__(self):return self.user.get_full_name() or self.user.username
class Event(models.Model):
 title=models.CharField(max_length=180)
 description=models.TextField()
 category=models.CharField(max_length=80,default='Campus')
 date=models.DateTimeField()
 venue=models.CharField(max_length=200)
 capacity=models.PositiveIntegerField(default=100)
 image=models.ImageField(upload_to='events/',blank=True,null=True,validators=[FileExtensionValidator(['jpg','jpeg','png','webp'])])
 published=models.BooleanField(default=True)
 created_at=models.DateTimeField(auto_now_add=True)
 def __str__(self):return self.title
 @property
 def seats_left(self):return max(0,self.capacity-self.registrations.count())
class Registration(models.Model):
 student=models.ForeignKey(User,on_delete=models.CASCADE,related_name='event_registrations')
 event=models.ForeignKey(Event,on_delete=models.CASCADE,related_name='registrations')
 registered_at=models.DateTimeField(auto_now_add=True)
 attended=models.BooleanField(default=False)
 certificate_issued=models.BooleanField(default=False)
 class Meta:constraints=[models.UniqueConstraint(fields=['student','event'],name='unique_student_event')]
 def __str__(self):return f'{self.student.username}: {self.event.title}'
class Announcement(models.Model):
 event=models.ForeignKey(Event,on_delete=models.CASCADE,related_name='announcements')
 title=models.CharField(max_length=180)
 message=models.TextField()
 created_at=models.DateTimeField(auto_now_add=True)
 def __str__(self):return self.title
