from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponseForbidden

from .forms import (
    TicketCreateForm,
    CommentForm,
    TicketAssignForm,
    TicketStatusForm,
    CategoryForm,
    PriorityForm,
    StatusForm,
)
from .models import Status, Ticket, Comment, TicketHistory, Category, Priority


@login_required
def ticket_create_view(request):
    if request.method == "POST":
        form = TicketCreateForm(request.POST)

        if form.is_valid():
            ticket = form.save(commit=False)

            ticket.author = request.user

            initial_status = Status.objects.get(name="Новая")
            ticket.status = initial_status

            ticket.save()

            messages.success(request, "Заявка успешно создана!")

            return redirect("home")
    else:
        form = TicketCreateForm()

    return render(request, "tickets/ticket_create.html", {"form": form})


@login_required
def ticket_list_view(request):
    user = request.user

    if user.is_superuser or user.profile.role == "admin":
        tickets = Ticket.objects.all()
    elif user.profile.role == "support":
        tickets = Ticket.objects.all()
    else:
        tickets = Ticket.objects.all()
    # Поиск по названию и описанию
    search_query = request.GET.get("search", "")

    if search_query:
        tickets = tickets.filter(
            Q(title__icontains=search_query) | Q(description__icontains=search_query)
        )

    # Фильтрация по статусу
    status_id = request.GET.get("status")
    if status_id:
        tickets = tickets.filter(status_id=status_id)
        status_id = int(status_id)

    # Фильтрация по категории
    category_id = request.GET.get("category")
    if category_id:
        tickets = tickets.filter(category_id=category_id)
        category_id = int(category_id)

    # Фильтрация по приоритету
    priority_id = request.GET.get("priority")
    if priority_id:
        tickets = tickets.filter(priority_id=priority_id)
        priority_id = int(priority_id)

    tickets = tickets.select_related(
        "author", "category", "priority", "status"
    ).order_by("-created_at")

    # Подготовка вариантов фильтров
    statuses = Status.objects.all()
    categories = Category.objects.all()
    priorities = Priority.objects.all()

    status_options = [(item.id, item.name, item.id == status_id) for item in statuses]

    category_options = [
        (item.id, item.name, item.id == category_id) for item in categories
    ]

    priority_options = [
        (item.id, item.name, item.id == priority_id) for item in priorities
    ]

    context = {
        "tickets": tickets,
        "search_query": search_query,
        "status_options": status_options,
        "category_options": category_options,
        "priority_options": priority_options,
    }

    return render(request, "tickets/ticket_list.html", context)


@login_required
def ticket_detail_view(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    user = request.user

    is_admin = user.is_superuser or user.profile.role == "admin"
    is_support = user.profile.role == "support"
    is_assignee = ticket.assignees.filter(pk=user.pk).exists()
    is_author = ticket.author == user

    can_view_history = is_admin or (is_support and is_assignee)
    can_comment = is_admin or is_author or (is_support and is_assignee)
    can_change_status = is_admin or (is_support and is_assignee)
    can_assign = is_admin
    can_self_assign = is_support and not is_assignee

    return render(
        request,
        "tickets/ticket_detail.html",
        {
            "ticket": ticket,
            "can_view_history": can_view_history,
            "can_comment": can_comment,
            "can_change_status": can_change_status,
            "can_assign": can_assign,
            "can_self_assign": can_self_assign,
        },
    )


@login_required
def comment_create_view(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)

    user = request.user

    if user.is_superuser or user.profile.role == "admin":
        pass
    elif user.profile.role == "support":
        if not ticket.assignees.filter(pk=user.pk).exists():
            from django.core.exceptions import PermissionDenied

            raise PermissionDenied
    elif ticket.author != user:
        from django.core.exceptions import PermissionDenied

        raise PermissionDenied

    if request.method == "POST":
        form = CommentForm(request.POST)

        if form.is_valid():
            comment = form.save(commit=False)
            comment.ticket = ticket
            comment.author = user
            comment.save()

            messages.success(request, "Комментарий успешно добавлен!")
            return redirect("ticket_detail", pk=ticket.pk)
    else:
        form = CommentForm()

    return render(
        request, "tickets/comment_create.html", {"form": form, "ticket": ticket}
    )


@login_required
def ticket_assign_view(request, pk):
    if not request.user.is_superuser:
        from django.core.exceptions import PermissionDenied

        raise PermissionDenied

    ticket = get_object_or_404(Ticket, pk=pk)

    if request.method == "POST":
        form = TicketAssignForm(request.POST, instance=ticket)

        if form.is_valid():
            form.save()

            messages.success(request, "Исполнители успешно назначены!")

            return redirect("ticket_detail", pk=ticket.pk)
    else:
        form = TicketAssignForm(instance=ticket)

    return render(
        request, "tickets/ticket_assign.html", {"form": form, "ticket": ticket}
    )


@login_required
def ticket_status_update_view(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)

    user = request.user

    if user.is_superuser or user.profile.role == "admin":
        pass
    elif (
        user.profile.role == "support" and ticket.assignees.filter(pk=user.pk).exists()
    ):
        pass
    else:
        from django.core.exceptions import PermissionDenied

        raise PermissionDenied

    old_status = ticket.status

    if request.method == "POST":
        form = TicketStatusForm(request.POST, instance=ticket)

        if form.is_valid():
            updated_ticket = form.save()
            new_status = updated_ticket.status

            if old_status != new_status:
                TicketHistory.objects.create(
                    ticket=ticket,
                    changed_by=request.user,
                    old_status=old_status,
                    new_status=new_status,
                    comment="Статус заявки изменён.",
                )

            messages.success(request, "Статус заявки успешно обновлён!")
            return redirect("ticket_detail", pk=ticket.pk)

    else:
        form = TicketStatusForm(instance=ticket)

    return render(
        request, "tickets/ticket_status_update.html", {"form": form, "ticket": ticket}
    )


@login_required
def category_list_view(request):
    if not request.user.is_superuser and request.user.profile.role != "admin":
        return HttpResponseForbidden("У вас нет доступа к этой странице.")

    categories = Category.objects.all().order_by("name")

    return render(request, "tickets/category_list.html", {"categories": categories})


@login_required
def category_create_view(request):
    if not request.user.is_superuser and request.user.profile.role != "admin":
        return HttpResponseForbidden("У вас нет доступа к этой странице.")

    if request.method == "POST":
        form = CategoryForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("category_list")
    else:
        form = CategoryForm()

    return render(
        request,
        "tickets/category_form.html",
        {"form": form, "title": "Создание категории"},
    )


@login_required
def category_update_view(request, pk):
    if not request.user.is_superuser and request.user.profile.role != "admin":
        return HttpResponseForbidden("У вас нет доступа к этой странице.")

    category = get_object_or_404(Category, pk=pk)

    if request.method == "POST":
        form = CategoryForm(request.POST, instance=category)

        if form.is_valid():
            form.save()
            return redirect("category_list")
    else:
        form = CategoryForm(instance=category)

    return render(
        request,
        "tickets/category_form.html",
        {"form": form, "title": "Редактирование категории"},
    )


@login_required
def category_delete_view(request, pk):
    if not request.user.is_superuser and request.user.profile.role != "admin":
        return HttpResponseForbidden("У вас нет доступа к этой странице.")

    category = get_object_or_404(Category, pk=pk)

    if request.method == "POST":
        category.delete()
        return redirect("category_list")

    return render(
        request, "tickets/category_confirm_delete.html", {"category": category}
    )


@login_required
def priority_list_view(request):
    if not request.user.is_superuser and request.user.profile.role != "admin":
        return HttpResponseForbidden("У вас нет доступа к этой странице.")

    priorities = Priority.objects.all().order_by("level")

    return render(request, "tickets/priority_list.html", {"priorities": priorities})


@login_required
def priority_create_view(request):
    if not request.user.is_superuser and request.user.profile.role != "admin":
        return HttpResponseForbidden("У вас нет доступа к этой странице.")

    if request.method == "POST":
        form = PriorityForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("priority_list")
    else:
        form = PriorityForm()

    return render(
        request,
        "tickets/priority_form.html",
        {"form": form, "title": "Создание приоритета"},
    )


@login_required
def priority_update_view(request, pk):
    if not request.user.is_superuser and request.user.profile.role != "admin":
        return HttpResponseForbidden("У вас нет доступа к этой странице.")

    priority = get_object_or_404(Priority, pk=pk)

    if request.method == "POST":
        form = PriorityForm(request.POST, instance=priority)

        if form.is_valid():
            form.save()
            return redirect("priority_list")
    else:
        form = PriorityForm(instance=priority)

    return render(
        request,
        "tickets/priority_form.html",
        {"form": form, "title": "Редактирование приоритета"},
    )


@login_required
def priority_delete_view(request, pk):
    if not request.user.is_superuser and request.user.profile.role != "admin":
        return HttpResponseForbidden("У вас нет доступа к этой странице.")

    priority = get_object_or_404(Priority, pk=pk)

    if request.method == "POST":
        priority.delete()
        return redirect("priority_list")

    return render(
        request, "tickets/priority_confirm_delete.html", {"priority": priority}
    )


@login_required
def status_list_view(request):
    if not request.user.is_superuser and request.user.profile.role != "admin":
        return HttpResponseForbidden("У вас нет доступа к этой странице.")

    statuses = Status.objects.all().order_by("name")

    return render(request, "tickets/status_list.html", {"statuses": statuses})


@login_required
def status_create_view(request):
    if not request.user.is_superuser and request.user.profile.role != "admin":
        return HttpResponseForbidden("У вас нет доступа к этой странице.")

    if request.method == "POST":
        form = StatusForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("status_list")
    else:
        form = StatusForm()

    return render(
        request, "tickets/status_form.html", {"form": form, "title": "Создание статуса"}
    )


@login_required
def status_update_view(request, pk):
    if not request.user.is_superuser and request.user.profile.role != "admin":
        return HttpResponseForbidden("У вас нет доступа к этой странице.")

    status = get_object_or_404(Status, pk=pk)

    if request.method == "POST":
        form = StatusForm(request.POST, instance=status)

        if form.is_valid():
            form.save()
            return redirect("status_list")
    else:
        form = StatusForm(instance=status)

    return render(
        request,
        "tickets/status_form.html",
        {"form": form, "title": "Редактирование статуса"},
    )


@login_required
def status_delete_view(request, pk):
    if not request.user.is_superuser and request.user.profile.role != "admin":
        return HttpResponseForbidden("У вас нет доступа к этой странице.")

    status = get_object_or_404(Status, pk=pk)

    if request.method == "POST":
        status.delete()
        return redirect("status_list")

    return render(request, "tickets/status_confirm_delete.html", {"status": status})


@login_required
def ticket_self_assign_view(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    user = request.user

    if request.method != "POST":
        return HttpResponseForbidden()

    if user.is_superuser or user.profile.role == "admin":
        messages.error(
            request, "Администраторы назначают исполнителей через отдельную форму."
        )
        return redirect("ticket_detail", pk=ticket.pk)

    if user.profile.role != "support":
        return HttpResponseForbidden()

    ticket.assignees.add(user)

    messages.success(request, "Вы назначены исполнителем этой заявки.")
    return redirect("ticket_detail", pk=ticket.pk)
