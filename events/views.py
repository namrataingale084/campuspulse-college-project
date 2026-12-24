from io import BytesIO
import qrcode
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required,user_passes_test
from django.core.mail import send_mail
from django.db import transaction
from django.db.models import Count
from django.http import HttpResponse,Http404
from django.shortcuts import render,redirect,get_object_or_404
from django.urls import reverse
from django.utils import timezone
from .forms import SignupForm,EventForm,AnnouncementForm
from .models import Event,Registration,Announcement

def home(request):return render(request,'home.html',{'events':Event.objects.filter(published=True,date__gte=timezone.now()).order_by('date')[:6]})
def about(request):return render(request,'about.html')
def events(request):return render(request,'events.html',{'events':Event.objects.filter(published=True).order_by('date')})
def event_detail(request,pk):return render(request,'event_detail.html',{'event':get_object_or_404(Event,pk=pk,published=True),'registered':request.user.is_authenticated and Registration.objects.filter(student=request.user,event_id=pk).exists(),'now':timezone.now()})
def signup(request):
 if request.user.is_authenticated:return redirect('dashboard')
 form=SignupForm(request.POST or None)
 if request.method=='POST' and form.is_valid():
  user=form.save();login(request,user);messages.success(request,'Account created successfully.');return redirect('dashboard')
 return render(request,'form.html',{'form':form,'heading':'Create student account'})
@login_required
def dashboard(request):
 if request.user.is_staff:return redirect('admin_dashboard')
 return render(request,'dashboard.html',{'registrations':Registration.objects.filter(student=request.user).select_related('event').order_by('-registered_at'),'announcements':Announcement.objects.filter(event__registrations__student=request.user).distinct().order_by('-created_at')[:10]})
@login_required
def register_event(request,pk):
 if request.method!='POST':return redirect('event_detail',pk=pk)
 if request.user.is_staff:messages.error(request,'Admin accounts cannot register as students.');return redirect('event_detail',pk=pk)
 with transaction.atomic():
  event=get_object_or_404(Event.objects.select_for_update(),pk=pk,published=True)
  if event.date<=timezone.now():messages.error(request,'Registration is closed.');return redirect('event_detail',pk=pk)
  if Registration.objects.filter(student=request.user,event=event).exists():messages.info(request,'You are already registered.');return redirect('dashboard')
  if event.registrations.count()>=event.capacity:messages.error(request,'This event is full.');return redirect('event_detail',pk=pk)
  reg=Registration.objects.create(student=request.user,event=event)
 try:send_mail(f'Registration confirmed: {event.title}',f'Hello {request.user.get_full_name() or request.user.username},\nYour registration for {event.title} on {event.date:%d %b %Y, %I:%M %p} at {event.venue} is confirmed.\nRegistration ID: {reg.pk}\nView your QR pass and certificate status in your dashboard.',None,[request.user.email],fail_silently=False)
 except Exception:messages.warning(request,'Registration saved, but email delivery failed. Check email configuration.')
 messages.success(request,'Registration confirmed! Your QR pass is available below.');return redirect('dashboard')
@login_required
def qr_pass(request,pk):
 reg=get_object_or_404(Registration,pk=pk)
 if reg.student_id!=request.user.id and not request.user.is_staff:raise Http404
 payload=request.build_absolute_uri(reverse('verify_pass',args=[reg.pk]))
 image=qrcode.make(payload);buffer=BytesIO();image.save(buffer,format='PNG')
 return HttpResponse(buffer.getvalue(),content_type='image/png')
@login_required
def verify_pass(request,pk):
 if not request.user.is_staff:raise Http404
 reg=get_object_or_404(Registration.objects.select_related('event','student'),pk=pk)
 return render(request,'verify.html',{'reg':reg})
@login_required
def certificate(request,pk):
 reg=get_object_or_404(Registration.objects.select_related('event','student'),pk=pk)
 if reg.student_id!=request.user.id and not request.user.is_staff:raise Http404
 if not reg.certificate_issued:raise Http404('Certificate not issued yet')
 return render(request,'certificate.html',{'reg':reg})
def staff(user):return user.is_authenticated and user.is_staff
@user_passes_test(staff)
def admin_dashboard(request):return render(request,'admin_dashboard.html',{'events':Event.objects.annotate(participant_count=Count('registrations')).order_by('-date'),'total_students':Registration.objects.values('student').distinct().count(),'total_registrations':Registration.objects.count(),'announcements':Announcement.objects.select_related('event').order_by('-created_at')})
@user_passes_test(staff)
def event_edit(request,pk=None):
 event=get_object_or_404(Event,pk=pk) if pk else None
 form=EventForm(request.POST or None,request.FILES or None,instance=event)
 if request.method=='POST' and form.is_valid():form.save();messages.success(request,'Event saved.');return redirect('admin_dashboard')
 return render(request,'form.html',{'form':form,'heading':'Edit event' if event else 'Add event'})
@user_passes_test(staff)
def event_delete(request,pk):
 event=get_object_or_404(Event,pk=pk)
 if request.method=='POST':event.delete();messages.success(request,'Event deleted.');return redirect('admin_dashboard')
 return render(request,'confirm.html',{'object':event,'kind':'event'})
@user_passes_test(staff)
def participants(request,pk):return render(request,'participants.html',{'event':get_object_or_404(Event,pk=pk),'registrations':Registration.objects.filter(event_id=pk).select_related('student','student__student_profile')})
@user_passes_test(staff)
def toggle_attendance(request,pk):
 reg=get_object_or_404(Registration,pk=pk)
 if request.method=='POST':
  reg.attended=not reg.attended
  if not reg.attended:reg.certificate_issued=False
  reg.save();messages.success(request,'Attendance updated.')
 return redirect('participants',pk=reg.event_id)
@user_passes_test(staff)
def issue_certificate(request,pk):
 reg=get_object_or_404(Registration,pk=pk)
 if request.method=='POST':
  if not reg.attended:messages.error(request,'Mark attendance before issuing a certificate.')
  else:
   reg.certificate_issued=not reg.certificate_issued;reg.save()
   if reg.certificate_issued:
    try:send_mail(f'Certificate available: {reg.event.title}',f'Your participation certificate for {reg.event.title} is ready. Sign in to your dashboard to view and print it.',None,[reg.student.email],fail_silently=False)
    except Exception:messages.warning(request,'Certificate issued, but notification email failed.')
   messages.success(request,'Certificate status updated.')
 return redirect('participants',pk=reg.event_id)
@user_passes_test(staff)
def announcement_edit(request,pk=None):
 obj=get_object_or_404(Announcement,pk=pk) if pk else None
 form=AnnouncementForm(request.POST or None,instance=obj)
 if request.method=='POST' and form.is_valid():form.save();messages.success(request,'Announcement saved.');return redirect('admin_dashboard')
 return render(request,'form.html',{'form':form,'heading':'Edit announcement' if obj else 'New announcement'})
@user_passes_test(staff)
def announcement_delete(request,pk):
 obj=get_object_or_404(Announcement,pk=pk)
 if request.method=='POST':obj.delete();messages.success(request,'Announcement deleted.');return redirect('admin_dashboard')
 return render(request,'confirm.html',{'object':obj,'kind':'announcement'})
