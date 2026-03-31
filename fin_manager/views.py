from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm
from fin_manager import models
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.db.models import Sum, Count, F
from django.views.generic import TemplateView
from .models import Account, Liability
from .forms import LiabilityForm
from django.views.generic.edit import FormView
from django.views.generic import ListView
from django.utils.safestring import mark_safe
from django.urls import reverse_lazy
from datetime import datetime
from dateutil.relativedelta import relativedelta
from plotly.graph_objs import Bar, Figure

def home(request):
    # Always show home page, even if logged in.
    # If you want to redirect after login, keep a button on home to go to expenses.
    return render(request, 'fin_manager/index.html')


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')  # Change 'home' to your desired URL
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('home')


def generate_graph(data):
    months = data.get('months', [])
    expenses = data.get('expenses', [])

    fig = Figure(
        data=[
            Bar(
                x=months,
                y=expenses,
                marker_color='#008c41',
                name='Monthly Expenses',
            )
        ]
    )
    fig.update_layout(
        title='Monthly Expenses',
        xaxis=dict(rangeslider=dict(visible=True)),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='rgba(0,0,0,1)',
    )

    return fig.to_json()



class ExpenseListView(FormView):
    template_name = 'expenses/expense_list.html'
    form_class = LiabilityForm
    success_url = reverse_lazy('expenses')

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        account, _ = Account.objects.get_or_create(
            user=self.request.user,
            defaults={'name': f"{self.request.user.username}'s Account"}
        )

        liability = Liability(
            name=form.cleaned_data['name'],
            amount=form.cleaned_data['amount'],
            interest_rate=form.cleaned_data['interest_rate'],
            date=form.cleaned_data['date'],
            end_date=form.cleaned_data['end_date'],
            long_term=form.cleaned_data['long_term'],
            user=self.request.user
        )
        liability.save()
        account.liability_list.add(liability)
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        accounts = Account.objects.filter(user=user)
        expense_data_graph = {}
        expense_data = {}

        for account in accounts:
            liabilities = account.liability_list.all()
            for liability in liabilities:
                if liability.long_term and liability.monthly_expense:
                    current_date = liability.date
                    while current_date <= liability.end_date:
                        year_month = current_date.strftime('%Y-%m')
                        if year_month not in expense_data_graph:
                            expense_data_graph[year_month] = []

                        expense_data_graph[year_month].append({
                            'id': liability.id,
                            'name': liability.name,
                            'amount': liability.monthly_expense,
                            'date': current_date,
                            'end_date': liability.end_date,
                        })

                        # Move to the next month
                        current_date = current_date + relativedelta(months=1)
                else:
                    year_month = liability.date.strftime('%Y-%m')
                    if year_month not in expense_data_graph:
                        expense_data_graph[year_month] = []

                    expense_data_graph[year_month].append({
                        'id': liability.id,
                        'name': liability.name,
                        'amount': liability.amount,
                        'date': liability.date,
                    })               

        for account in accounts:
            liabilities = account.liability_list.all()
            for liability in liabilities:
                if liability.long_term and liability.monthly_expense:
                    current_date = liability.date
                    year_month = current_date.strftime('%Y-%m')
                    if year_month not in expense_data:
                        expense_data[year_month] = []

                    expense_data[year_month].append({
                        'id': liability.id,
                        'name': liability.name,
                        'amount': liability.monthly_expense,
                        'date': current_date,
                        'end_date': liability.end_date,
                        'long_term': liability.long_term,
                    })

                        # Move to the next month
                    current_date = current_date + relativedelta(months=1)
                else:
                    year_month = liability.date.strftime('%Y-%m')
                    if year_month not in expense_data:
                        expense_data[year_month] = []

                    expense_data[year_month].append({
                        'id': liability.id,
                        'name': liability.name,
                        'amount': liability.amount,
                        'date': liability.date,
                    })              
        # Convert the expense_data_graph into aggregated_data
        aggregated_data = [{'year_month': key, 'expenses': sum(item['amount'] for item in value)} for key, value in expense_data_graph.items()]

        context['expense_data'] = expense_data
        context['aggregated_data'] = aggregated_data

        # Prepare graph_data for generating the Plotly graph
        graph_data = {
            'months': [item['year_month'] for item in aggregated_data],
            'expenses': [item['expenses'] for item in aggregated_data]
        }
        graph_data['chart'] = generate_graph(graph_data)
        context['graph_data'] = mark_safe(graph_data['chart'])  # Use mark_safe to render the JSON as HTML

        return context


@login_required
def delete_liability(request, pk):
    try:
        liability = Liability.objects.get(pk=pk, user=request.user)
        # remove from account and delete
        account = Account.objects.filter(user=request.user).first()
        if account and liability in account.liability_list.all():
            account.liability_list.remove(liability)
        liability.delete()
    except Liability.DoesNotExist:
        pass
    return redirect('expenses')