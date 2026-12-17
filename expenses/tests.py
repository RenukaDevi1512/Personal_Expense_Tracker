from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from .models import Category, Expense


class ExpenseViewsTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            username="sam",
            password="test-password-123",
        )
        self.other_user = user_model.objects.create_user(
            username="alex",
            password="test-password-123",
        )
        self.category = Category.objects.create(name="Food")
        self.expense = Expense.objects.create(
            user=self.other_user,
            category=self.category,
            amount="12.50",
            date="2026-12-17",
        )

    def test_expense_list_requires_login(self):
        response = self.client.get(reverse("expenses:list"))

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_user_cannot_edit_another_users_expense(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse("expenses:update", args=[self.expense.pk])
        )

        self.assertEqual(response.status_code, 404)

    def test_new_expense_is_assigned_to_logged_in_user(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("expenses:create"),
            {
                "category": self.category.pk,
                "amount": "8.75",
                "date": "2026-12-17",
                "description": "Lunch",
            },
        )

        self.assertRedirects(response, reverse("expenses:list"))
        expense = Expense.objects.get(description="Lunch")
        self.assertEqual(expense.user, self.user)
