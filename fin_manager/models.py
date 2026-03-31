from django.db import models
from dateutil.relativedelta import relativedelta
from django.utils import timezone


class Account(models.Model):
    name = models.CharField(max_length=100)
    balance = models.FloatField(default=0)
    income = models.FloatField(default=0)
    expense = models.FloatField(default=0)
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    saving_goal = models.FloatField(default=0)
    liability_list = models.ManyToManyField('Liability', blank=True)
    salary = models.FloatField(default=0)


class Liability(models.Model):
    name = models.CharField(max_length=100)
    amount = models.FloatField(default=0)
    date = models.DateField(null=False, default=timezone.localdate)
    long_term = models.BooleanField(default=False)
    interest_rate = models.FloatField(default=0, blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    monthly_expense = models.FloatField(default=0, blank=True, null=True)
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)

    def save(self, *args, **kwargs):
        if self.long_term:
            self.monthly_expense = self.calculate_monthly_expense()
        super().save(*args, **kwargs)

    def calculate_monthly_expense(self):
        if not self.long_term:
            return self.monthly_expense

        if not self.end_date or self.end_date <= self.date:
            return round(self.amount, 2)

        duration = relativedelta(self.end_date, self.date)
        months = duration.years * 12 + duration.months
        if duration.days > 0:
            months += 1
        months = max(months, 1)

        interest_rate = self.interest_rate or 0
        if interest_rate == 0:
            return round(self.amount / months, 2)

        monthly_rate = interest_rate / 12 / 100
        monthly_expense = (self.amount * monthly_rate) / (1 - (1 + monthly_rate) ** -months)
        return round(monthly_expense, 2)