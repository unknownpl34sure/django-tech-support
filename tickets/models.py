from django.contrib.auth.models import User
from django.db import models


class Category(models.Model):
    name = models.CharField(
        max_length=100, unique=True, verbose_name="Название категории"
    )

    description = models.TextField(blank=True, verbose_name="Описание")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"


class Priority(models.Model):
    name = models.CharField(
        max_length=50, unique=True, verbose_name="Название приоритета"
    )

    level = models.PositiveIntegerField(unique=True, verbose_name="Уровень приоритета")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Приоритет"
        verbose_name_plural = "Приоритеты"
        ordering = ["level"]


class Status(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Название статуса")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Статус"
        verbose_name_plural = "Статусы"


class Ticket(models.Model):
    title = models.CharField(max_length=200, verbose_name="Заголовок")

    description = models.TextField(verbose_name="Описание проблемы")

    author = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="created_tickets",
        verbose_name="Автор",
    )

    assignees = models.ManyToManyField(
        User, blank=True, related_name="assigned_tickets", verbose_name="Исполнители"
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="tickets",
        verbose_name="Категория",
    )

    priority = models.ForeignKey(
        Priority,
        on_delete=models.PROTECT,
        related_name="tickets",
        verbose_name="Приоритет",
    )

    status = models.ForeignKey(
        Status, on_delete=models.PROTECT, related_name="tickets", verbose_name="Статус"
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    def __str__(self):
        return f"Заявка #{self.pk}: {self.title}"

    class Meta:
        verbose_name = "Заявка"
        verbose_name_plural = "Заявки"
        ordering = ["-created_at"]


class Comment(models.Model):
    ticket = models.ForeignKey(
        Ticket, on_delete=models.CASCADE, related_name="comments", verbose_name="Заявка"
    )

    author = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="ticket_comments",
        verbose_name="Автор комментария",
    )

    text = models.TextField(verbose_name="Текст комментария")

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    def __str__(self):
        return f"Комментарий к заявке #{self.ticket_id}"

    class Meta:
        verbose_name = "Комментарий"
        verbose_name_plural = "Комментарии"
        ordering = ["created_at"]


class TicketHistory(models.Model):
    ticket = models.ForeignKey(
        Ticket, on_delete=models.CASCADE, related_name="history", verbose_name="Заявка"
    )

    changed_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="ticket_changes",
        verbose_name="Кто изменил",
    )

    old_status = models.ForeignKey(
        Status,
        on_delete=models.PROTECT,
        related_name="old_status_changes",
        verbose_name="Предыдущий статус",
    )

    new_status = models.ForeignKey(
        Status,
        on_delete=models.PROTECT,
        related_name="new_status_changes",
        verbose_name="Новый статус",
    )

    changed_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата изменения")

    comment = models.TextField(blank=True, verbose_name="Примечание")

    def __str__(self):
        return f"История заявки #{self.ticket_id}"

    class Meta:
        verbose_name = "История заявки"
        verbose_name_plural = "История заявок"
        ordering = ["-changed_at"]
