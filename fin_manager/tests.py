from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Liability


class LiabilityTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='tester', password='SecurePass123!')

    def test_expenses_page_loads_for_logged_in_user(self):
        self.client.login(username='tester', password='SecurePass123!')

        response = self.client.get(reverse('expenses'))

        self.assertEqual(response.status_code, 200)

    def test_zero_interest_long_term_liability_calculates_monthly_payment(self):
        liability = Liability(
            name='Laptop EMI',
            amount=1200,
            date=date(2026, 1, 1),
            end_date=date(2026, 7, 1),
            long_term=True,
            interest_rate=0,
            user=self.user,
        )

        self.assertEqual(liability.calculate_monthly_expense(), 200.0)

    def test_posting_expense_redirects_back_to_expenses(self):
        self.client.login(username='tester', password='SecurePass123!')

        response = self.client.post(
            reverse('expenses'),
            {
                'name': 'Laptop EMI',
                'amount': '1200',
                'interest_rate': '0',
                'date': '2026-01-01',
                'end_date': '2026-07-01',
                'long_term': 'on',
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers['Location'], reverse('expenses'))
        self.assertEqual(Liability.objects.filter(user=self.user).count(), 1)
        self.assertEqual(Liability.objects.get(user=self.user).monthly_expense, 200.0)
