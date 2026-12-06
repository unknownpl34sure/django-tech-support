from django.contrib import admin
from .models import Category, Priority, Status, Ticket, Comment, TicketHistory


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name",)


@admin.register(Priority)
class PriorityAdmin(admin.ModelAdmin):
    list_display = ("name", "level")
    ordering = ("level",)


@admin.register(Status)
class StatusAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "author",
        "category",
        "priority",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "priority",
        "category",
        "created_at",
    )

    search_fields = (
        "title",
        "description",
        "author__username",
    )

    filter_horizontal = ("assignees",)

    readonly_fields = ("created_at", "updated_at")

    date_hierarchy = "created_at"


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("id", "ticket", "author", "created_at")
    search_fields = ("text", "author__username")
    list_filter = ("created_at",)


@admin.register(TicketHistory)
class TicketHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "ticket",
        "changed_by",
        "old_status",
        "new_status",
        "changed_at",
    )

    list_filter = ("old_status", "new_status", "changed_at")
    search_fields = ("ticket__title", "changed_by__username")
    readonly_fields = ("changed_at",)
