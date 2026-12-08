from django import forms
from .models import Ticket, Comment, Status, Category, Priority
from django.contrib.auth.models import User


class TicketCreateForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = (
            "title",
            "description",
            "category",
            "priority",
        )

        labels = {
            "title": "Тема заявки",
            "description": "Описание проблемы",
            "category": "Категория проблемы",
            "priority": "Приоритет",
        }

        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Кратко опишите проблему"}),
            "description": forms.Textarea(
                attrs={"rows": 5, "placeholder": "Подробно опишите проблему"}
            ),
        }

    def clean_title(self):
        title = self.cleaned_data["title"]

        if len(title.strip()) < 5:
            raise forms.ValidationError(
                "Тема заявки должна содержать минимум 5 символов."
            )

        return title.strip()


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("text",)

        labels = {
            "text": "Текст комментария",
        }

        widgets = {
            "text": forms.Textarea(
                attrs={"rows": 4, "placeholder": "Введите ваш комментарий..."}
            ),
        }

    def clean_text(self):
        text = self.cleaned_data["text"].strip()

        if len(text) < 2:
            raise forms.ValidationError(
                "Комментарий должен содержать минимум 2 символа."
            )

        return text


class TicketAssignForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ("assignees",)

        labels = {
            "assignees": "Исполнители",
        }

        widgets = {
            "assignees": forms.CheckboxSelectMultiple(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["assignees"].queryset = User.objects.filter(profile__role="support")
        self.fields["assignees"].required = False


class TicketStatusForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ("status",)
        labels = {
            "status": "Новый статус",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["status"].queryset = Status.objects.all()


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ("name", "description")
        labels = {
            "name": "Название категории",
            "description": "Описание",
        }
        widgets = {
            "name": forms.TextInput(
                attrs={"placeholder": "Например, Проблемы с программой"}
            ),
            "description": forms.Textarea(
                attrs={"rows": 4, "placeholder": "Опишите категорию проблемы"}
            ),
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if not name:
            raise forms.ValidationError("Название категории не может быть пустым.")

        return name


class PriorityForm(forms.ModelForm):
    class Meta:
        model = Priority
        fields = ("name", "level")
        labels = {
            "name": "Название приоритета",
            "level": "Уровень приоритета",
        }
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Например, Высокий"}),
            "level": forms.NumberInput(attrs={"min": 1, "placeholder": "Например, 3"}),
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if not name:
            raise forms.ValidationError("Название приоритета не может быть пустым.")

        return name

    def clean_level(self):
        level = self.cleaned_data["level"]

        if level < 1:
            raise forms.ValidationError(
                "Уровень приоритета должен быть положительным числом."
            )

        return level


class StatusForm(forms.ModelForm):
    class Meta:
        model = Status
        fields = ("name",)
        labels = {
            "name": "Название статуса",
        }
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Например, На проверке"}),
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if not name:
            raise forms.ValidationError("Название статуса не может быть пустым.")

        return name
