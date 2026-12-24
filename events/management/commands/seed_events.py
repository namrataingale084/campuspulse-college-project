from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from events.models import Event

class Command(BaseCommand):
 help='Create three illustrative upcoming college events'
 def handle(self,*args,**kwargs):
  examples=[('Annual TechFest 2027','Technology','A campus-wide technology festival featuring coding challenges, robotics showcases, startup pitches, and expert talks. Open to students from all departments.','Main Auditorium',120,20),('Cultural Carnival','Cultural','Celebrate campus creativity through music, dance, theatre, art exhibitions, and student performances.','Open Air Theatre',250,35),('Career & Innovation Workshop','Workshop','Hands-on sessions covering resumes, interview preparation, entrepreneurship, and collaborative problem-solving.','Seminar Hall B',80,12)]
  for title,category,description,venue,capacity,days in examples:
   obj,created=Event.objects.get_or_create(title=title,defaults={'category':category,'description':description,'venue':venue,'capacity':capacity,'date':timezone.now()+timedelta(days=days),'published':True})
   if created:self.stdout.write(self.style.SUCCESS(f'Created: {title}'))
  self.stdout.write('Sample data ready. Dates are illustrative; edit them in the admin dashboard.')
