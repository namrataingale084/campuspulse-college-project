from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import StudentProfile,Event,Announcement
class SignupForm(UserCreationForm):
 first_name=forms.CharField(max_length=150,required=True)
 last_name=forms.CharField(max_length=150,required=True)
 email=forms.EmailField(required=True)
 college=forms.CharField(max_length=150)
 department=forms.CharField(max_length=120)
 roll_number=forms.CharField(max_length=50)
 phone=forms.CharField(max_length=20)
 class Meta:
  model=User;fields=['username','first_name','last_name','email','college','department','roll_number','phone','password1','password2']
 def clean_email(self):
  email=self.cleaned_data['email']
  if User.objects.filter(email__iexact=email).exists():raise forms.ValidationError('Email already registered.')
  return email
 def save(self,commit=True):
  user=super().save(commit=False)
  user.first_name=self.cleaned_data['first_name'];user.last_name=self.cleaned_data['last_name'];user.email=self.cleaned_data['email']
  if commit:
   user.save();StudentProfile.objects.create(user=user,**{k:self.cleaned_data[k] for k in ['college','department','roll_number','phone']})
  return user
class EventForm(forms.ModelForm):
 date=forms.SplitDateTimeField(widget=forms.SplitDateTimeWidget(date_attrs={'type':'date'},time_attrs={'type':'time'}))
 def clean_date(self):
  from django.utils import timezone
  date=self.cleaned_data['date']
  if date<=timezone.now():raise forms.ValidationError('Choose a future event date.')
  return date
 def clean_capacity(self):
  capacity=self.cleaned_data['capacity']
  if capacity<1:raise forms.ValidationError('Capacity must be at least 1.')
  if self.instance.pk and capacity<self.instance.registrations.count():raise forms.ValidationError('Capacity cannot be below existing registrations.')
  return capacity
 class Meta:model=Event;fields=['title','description','category','date','venue','capacity','image','published']
class AnnouncementForm(forms.ModelForm):
 class Meta:model=Announcement;fields=['event','title','message']
