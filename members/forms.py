from django import forms
from .models import Member, Deposit, Loan, Repayment, Withdrawal

class MemberForm(forms.ModelForm):
    class Meta:
        model = Member
        fields = '__all__'


class DepositForm(forms.ModelForm):
    class Meta:
        model = Deposit
        fields = ['amount']

class LoanForm(forms.ModelForm):
    class Meta:
        model = Loan
        fields = ['principal']

class RepaymentForm(forms.ModelForm):
    class Meta:
        model = Repayment
        fields = ['amount']       

class WithdrawalForm(forms.ModelForm):
    class Meta:
        model = Withdrawal
        fields = ['amount']        