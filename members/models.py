from django.db import models
from decimal import Decimal
from django.contrib.auth.models import User


class Member(models.Model):
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    id_number = models.CharField(max_length=20, unique=True)
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    join_date = models.DateField(auto_now_add=True)
    savings_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Savings(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField(auto_now_add=True)
    description = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.member.first_name} {self.member.last_name} - {self.amount}"


class Loan(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    principal = models.DecimalField(max_digits=10, decimal_places=2)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2, default=10)
    approved = models.BooleanField(default=False)
    date_applied = models.DateField(auto_now_add=True)
    repayment_amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    from decimal import Decimal

    def save(self, *args, **kwargs):
        if self.approved and not self.is_fully_guaranteed():
            self.approved = False

        if self.approved and not self.repayment_amount:
            interest = self.principal * (self.interest_rate / Decimal("100"))
            self.repayment_amount = self.principal + interest
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.member.first_name} {self.member.last_name} - {self.principal}"
        
    def total_paid(self):
        return sum(r.amount for r in self.repayment_set.all())

    def remaining_balance(self):
        if self.repayment_amount:
            return self.repayment_amount - self.total_paid()
        return self.principal
    
    def progress_percentage(self):
        if self.repayment_amount:
            return (self.total_paid() / self.repayment_amount) * 100
        return 0    
    
    def guarantors_approved(self):
        return self.guarantor_set.filter(approved=True).count()

    def is_fully_guaranteed(self):
        return self.guarantors_approved() >= 2   # require 2 guarantors
    
    def ready_for_approval(self):
        return self.guarantors_approved() >= 2 and not self.approved
        
class Deposit(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField(auto_now_add=True)
    
    def clean(self):
        if self.amount <= 0:
            raise ValidationError("Deposit must be greater than zero")


    def save(self, *args, **kwargs):
        # update member savings balance
        self.clean
        self.member.savings_balance += self.amount
        self.member.save()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.member.first_name} deposit {self.amount}"
 
class Repayment(models.Model):
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date_paid = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.loan.member} - {self.amount}" 

class Withdrawal(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.member} - {self.amount}"        

class Guarantor(models.Model):
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE)
    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    approved = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.member} guaranteeing {self.loan}"        