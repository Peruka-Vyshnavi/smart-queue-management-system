
from django.db import models

# Create your models here.

class ServiceCenter(models.Model):
    name = models.CharField(max_length=150)
    location = models.CharField(max_length=200)
    service_type = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Counter(models.Model):
    service_center = models.ForeignKey(
        ServiceCenter,
        on_delete=models.CASCADE,
        related_name="counters"
    )
    counter_number = models.IntegerField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Counter {self.counter_number}"


class QueueToken(models.Model):
    STATUS_CHOICES = [
        ("WAITING", "Waiting"),
        ("SERVING", "Serving"),
        ("COMPLETED", "Completed"),
        ("CANCELLED", "Cancelled"),
    ]

    service_center = models.ForeignKey(
        ServiceCenter,
        on_delete=models.CASCADE
    )

    counter = models.ForeignKey(
    Counter,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name="tokens"
    )





    token_number = models.CharField(max_length=20)
    customer_name = models.CharField(max_length=100)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="WAITING"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.token_number


class ServiceRecord(models.Model):
    token = models.OneToOneField(
        QueueToken,
        on_delete=models.CASCADE
    )

    waiting_time = models.PositiveIntegerField()
    service_duration = models.PositiveIntegerField()
    completed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Record for {self.token.token_number}"
