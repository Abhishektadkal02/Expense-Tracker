#from django.conf.urls import url
from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('expenses', name='expenses', view=views.ExpenseListView.as_view()),
    path('expenses/delete/<int:pk>/', views.delete_liability, name='delete_liability'),
    path('accounts/register/', views.register, name='register'),
    path('accounts/logout/', views.logout_view, name='logout'),
    path('accounts/', include('django.contrib.auth.urls')),
]
