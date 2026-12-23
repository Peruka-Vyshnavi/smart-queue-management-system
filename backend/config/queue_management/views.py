from django.utils import timezone
import json
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Avg
from django.shortcuts import get_object_or_404
from math import ceil
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from .models import ServiceCenter, Counter, QueueToken, ServiceRecord

def queue_page(request):
    return render(request, "queue_management/queue_status.html")
    
def assign_next_token(service_center):

    counters = Counter.objects.filter(
        service_center=service_center,
        is_active=True
    )

    for counter in counters:

        is_busy = QueueToken.objects.filter(
            counter=counter,
            status="SERVING"
        ).exists()

        if not is_busy:

            next_token = QueueToken.objects.filter(
                service_center=service_center,
                status="WAITING"
            ).order_by("created_at").first()

            if next_token:
                next_token.status = "SERVING"
                next_token.counter = counter
                next_token.started_at = timezone.now()
                next_token.save()

                return next_token

    return None


def queue_status(request, token_number):

    token = get_object_or_404(
        QueueToken,
        token_number=token_number
    )

    people_ahead = 0
    if token.status == "WAITING":
        people_ahead = QueueToken.objects.filter(
        service_center=token.service_center,
        status="WAITING",
        created_at__lt=token.created_at
    ).count()

    queue_position = people_ahead + 1 if token.status == "WAITING" else 0

    active_counters = Counter.objects.filter(
        service_center=token.service_center,
        is_active=True
    ).count()

    serving_count = QueueToken.objects.filter(
        service_center=token.service_center,
        status="SERVING"
    ).count()

    average_time = ServiceRecord.objects.filter(
    token__service_center=token.service_center,
    token__status="COMPLETED").exclude(service_duration__gt=100).aggregate(
    Avg("service_duration"))["service_duration__avg"]

    if average_time is None:
        average_time = 5

    active_counters = max(active_counters, 1)

    if token.status != "WAITING":
        estimated_waiting_time = 0
    else:
        estimated_waiting_time = ceil(
        ((people_ahead + serving_count) / active_counters)
        * average_time
    )
    return JsonResponse({
        "token_number": token.token_number,
        "customer_name": token.customer_name,
        "people_ahead": people_ahead,
        "queue_position": queue_position,
        "active_counters": active_counters,
        "average_service_time": average_time,
        "estimated_waiting_time": estimated_waiting_time,
        "status": token.status
    })

@csrf_exempt
@require_POST
def create_token(request):

    data = json.loads(request.body)

    customer_name = data.get("customer_name")
    service_center_id = data.get("service_center")

    if not customer_name:
        return JsonResponse(
            {"error": "Customer name is required"},
            status=400
        )

    if not service_center_id:
        return JsonResponse(
            {"error": "Service center ID is required"},
            status=400
        )

    service_center = get_object_or_404(
        ServiceCenter,
        id=service_center_id
    )

    existing_tokens = QueueToken.objects.filter(
        service_center=service_center
    )

    last_token = existing_tokens.order_by("-created_at").first()

    if last_token:
        last_number = int(last_token.token_number[1:])
        next_number = last_number + 1
    else:
        next_number = 101

    token_number = f"A{next_number}"

    new_token = QueueToken.objects.create(
        service_center=service_center,
        token_number=token_number,
        customer_name=customer_name
    )
    assign_next_token(service_center)

    new_token.refresh_from_db()

    return JsonResponse({
        "message": "Token created successfully",
        "token_number": new_token.token_number,
        "customer_name": new_token.customer_name,
        "service_center": new_token.service_center.name,
        "status": new_token.status
    }, status=201)

@csrf_exempt
@require_POST
def update_token_status(request,token_number):
    data=json.loads(request.body)
    new_status=data.get("status")
    if not new_status:
        return JsonResponse({
            "error": "Status is required"
        }, status=400)
    valid_statuses=["WAITING","SERVING","COMPLETED","CANCELLED"]
    if new_status not in valid_statuses:
        return JsonResponse({
            "error": "Invalid status"
        }, status=400)
    token=get_object_or_404(QueueToken,token_number=token_number)
    if new_status == "CANCELLED" and token.status != "WAITING":
        return JsonResponse({
        "error": "Only waiting tokens can be cancelled"}, status=400)


    if new_status == "SERVING" and token.started_at is None:
        token.started_at = timezone.now()

    if new_status == "CANCELLED":
        token.counter = None

    token.status=new_status
    token.save()
    if new_status == "COMPLETED" and token.started_at:
        duration = timezone.now() - token.started_at

        service_duration = ceil(
            duration.total_seconds() / 60
        )

        ServiceRecord.objects.update_or_create(
            token=token,
            defaults={
                "waiting_time": 0,
                "service_duration": service_duration
            }
        )

        if new_status == "COMPLETED":assign_next_token(token.service_center)


    
    return JsonResponse({
        "message": "Token status updated successfully",
        "token_number": token.token_number,
        "customer_name": token.customer_name,
        "status": token.status
    })

@csrf_exempt
@require_POST
def assign_token_api(request, service_center_id):

    service_center = get_object_or_404(
        ServiceCenter,
        id=service_center_id
    )

    token = assign_next_token(service_center)

    if token is None:
        return JsonResponse({
            "message": "No waiting tokens or available counters"
        })

    return JsonResponse({
        "message": "Token assigned successfully",
        "token_number": token.token_number,
        "customer_name": token.customer_name,
        "counter_number": token.counter.counter_number,
        "status": token.status
    })



