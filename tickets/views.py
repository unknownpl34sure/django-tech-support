from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .forms import TicketCreateForm, CommentForm
from .models import Status, Ticket, Comment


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
        tickets = Ticket.objects.filter(assignees=user)

    else:
        tickets = Ticket.objects.filter(author=user)

    tickets = tickets.select_related(
        "author", "category", "priority", "status"
    ).order_by("-created_at")

    return render(request, "tickets/ticket_list.html", {"tickets": tickets})


@login_required
def ticket_detail_view(request, pk):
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

    return render(request, "tickets/ticket_detail.html", {"ticket": ticket})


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
