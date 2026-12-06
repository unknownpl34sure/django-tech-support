from django import forms
from .models import Ticket, Comment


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
