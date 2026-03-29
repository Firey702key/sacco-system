from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('list/', views.member_list, name='members'),
    path('add/', views.add_member, name='add_member'),
    path('deposit/', views.deposit, name='deposit'),
    path('member/<int:member_id>/', views.member_detail, name='member_detail'),
    path('loan/', views.apply_loan, name='apply_loan'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('repay/<int:loan_id>/', views.repay_loan, name='repay_loan'),
    path('withdraw/', views.withdraw, name='withdraw'),
    path('guarantee/<int:loan_id>/', views.add_guarantor, name='add_guarantor'),
]