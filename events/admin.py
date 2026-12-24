from django.contrib import admin
from .models import Event,Registration,StudentProfile,Announcement
@admin.register(Event)
class EventAdmin(admin.ModelAdmin):list_display=('title','date','venue','capacity','published');list_filter=('published','date');search_fields=('title','venue')
@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):list_display=('student','event','attended','certificate_issued');list_filter=('attended','certificate_issued');search_fields=('student__username','event__title')
admin.site.register(StudentProfile)
admin.site.register(Announcement)
