from django.contrib import admin
from .models import ServiceCenter,Counter,QueueToken,ServiceRecord

# Register your models here.
admin.site.register(ServiceCenter)
admin.site.register(Counter)
admin.site.register(QueueToken)
admin.site.register(ServiceRecord)
