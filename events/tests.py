from datetime import timedelta
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Event,Registration,StudentProfile,Announcement

class CampusFlowTests(TestCase):
 def setUp(self):
  self.student=User.objects.create_user('student','student@example.com','Pass1234!')
  StudentProfile.objects.create(user=self.student,college='Demo College',department='CS',roll_number='S01',phone='9999999999')
  self.admin=User.objects.create_superuser('admin','admin@example.com','Pass1234!')
  self.event=Event.objects.create(title='Demo Event',description='Test description',date=timezone.now()+timedelta(days=10),venue='Campus Hall',capacity=1)
 def test_public_pages(self):
  for url in ['home','about','events','signup','login']:
   self.assertEqual(self.client.get(reverse(url)).status_code,200)
  self.assertEqual(self.client.get(reverse('event_detail',args=[self.event.pk])).status_code,200)
 def test_student_registration_qr_and_certificate(self):
  self.client.force_login(self.student)
  url=reverse('register_event',args=[self.event.pk])
  self.assertEqual(self.client.post(url).status_code,302)
  self.assertEqual(self.client.post(url).status_code,302)
  self.assertEqual(Registration.objects.count(),1)
  reg=Registration.objects.get()
  self.assertEqual(self.client.get(reverse('dashboard')).status_code,200)
  self.assertEqual(self.client.get(reverse('qr_pass',args=[reg.pk])).status_code,200)
  self.assertEqual(self.client.get(reverse('certificate',args=[reg.pk])).status_code,404)
  self.assertEqual(self.client.get(reverse('verify_pass',args=[reg.pk])).status_code,404)
  self.client.force_login(self.admin)
  self.assertEqual(self.client.get(reverse('admin_dashboard')).status_code,200)
  self.assertEqual(self.client.get(reverse('participants',args=[self.event.pk])).status_code,200)
  self.assertEqual(self.client.get(reverse('verify_pass',args=[reg.pk])).status_code,200)
  self.client.post(reverse('toggle_attendance',args=[reg.pk]))
  self.client.post(reverse('issue_certificate',args=[reg.pk]))
  self.client.force_login(self.student)
  self.assertEqual(self.client.get(reverse('certificate',args=[reg.pk])).status_code,200)
 def test_admin_access_and_crud(self):
  self.client.force_login(self.student)
  self.assertNotEqual(self.client.get(reverse('event_add')).status_code,200)
  self.client.force_login(self.admin)
  self.assertEqual(self.client.get(reverse('event_add')).status_code,200)
  self.assertEqual(self.client.post(reverse('announcement_add'),{'event':self.event.pk,'title':'Reminder','message':'Bring ID'}).status_code,302)
  item=Announcement.objects.get()
  self.assertEqual(self.client.post(reverse('announcement_delete',args=[item.pk])).status_code,302)
  self.assertFalse(Announcement.objects.exists())
 def test_capacity(self):
  second=User.objects.create_user('student2','student2@example.com','Pass1234!')
  self.client.force_login(self.student)
  self.client.post(reverse('register_event',args=[self.event.pk]))
  self.client.force_login(second)
  self.client.post(reverse('register_event',args=[self.event.pk]))
  self.assertEqual(Registration.objects.count(),1)
