# Register your models here.
from django.contrib import admin
from .models import Member, Loan, Deposit, Repayment, Guarantor

admin.site.register(Member)
admin.site.register(Loan)
admin.site.register(Deposit)
admin.site.register(Repayment)
admin.site.register(Guarantor)

