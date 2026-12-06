from django.urls import path
from . import views

urlpatterns = [
    path("create/", views.ticket_create_view, name="ticket_create"),
    path("list/", views.ticket_list_view, name="ticket_list"),
    path("<int:pk>/comment/", views.comment_create_view, name="comment_create"),
    path("<int:pk>/", views.ticket_detail_view, name="ticket_detail"),
]
