"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""


from django.contrib import admin
from django.urls import path
from queue_management import views

urlpatterns = [
    path("queue-status/<str:token_number>/",views.queue_status,name="queue_status"),

    path("create-token/",views.create_token,name="create_token"),

    path("admin/", admin.site.urls),

    path("update-token-status/<str:token_number>/",views.update_token_status,name="update_token_status"),

    path("assign-token/<int:service_center_id>/",views.assign_token_api),

    path("queue-page/", views.queue_page, name="queue_page"),
]
