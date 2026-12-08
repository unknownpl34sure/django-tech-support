from django.urls import path
from . import views

urlpatterns = [
    path("create/", views.ticket_create_view, name="ticket_create"),
    path("list/", views.ticket_list_view, name="ticket_list"),
    path("<int:pk>/comment/", views.comment_create_view, name="comment_create"),
    path("<int:pk>/assign/", views.ticket_assign_view, name="ticket_assign"),
    path(
        "<int:pk>/status/", views.ticket_status_update_view, name="ticket_status_update"
    ),
    path("<int:pk>/", views.ticket_detail_view, name="ticket_detail"),
    path("categories/", views.category_list_view, name="category_list"),
    path("categories/create/", views.category_create_view, name="category_create"),
    path(
        "categories/<int:pk>/edit/", views.category_update_view, name="category_update"
    ),
    path(
        "categories/<int:pk>/delete/",
        views.category_delete_view,
        name="category_delete",
    ),
    path("priorities/", views.priority_list_view, name="priority_list"),
    path("priorities/create/", views.priority_create_view, name="priority_create"),
    path(
        "priorities/<int:pk>/edit/", views.priority_update_view, name="priority_update"
    ),
    path(
        "priorities/<int:pk>/delete/",
        views.priority_delete_view,
        name="priority_delete",
    ),
    path("statuses/", views.status_list_view, name="status_list"),
    path("statuses/create/", views.status_create_view, name="status_create"),
    path("statuses/<int:pk>/edit/", views.status_update_view, name="status_update"),
    path("statuses/<int:pk>/delete/", views.status_delete_view, name="status_delete"),
    path(
        "<int:pk>/self-assign/",
        views.ticket_self_assign_view,
        name="ticket_self_assign",
    ),
]
