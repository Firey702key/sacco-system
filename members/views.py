# Create your views here.
from django.shortcuts import render, redirect , get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .forms import MemberForm, DepositForm, LoanForm, RepaymentForm, WithdrawalForm
from .models import Member, Deposit, Loan, Repayment, Withdrawal
from django.contrib import messages

@login_required
def home(request):

    member = get_object_or_404(Member, user=request.user)

    deposits = Deposit.objects.filter(member=member)
    loans = Loan.objects.filter(member=member)

    total_deposits = deposits.count()
    total_savings = member.savings_balance
    total_loans = loans.count()
    pending_loans = loans.filter(approved=False).count()
    approved_loans = loans.filter(approved=True).count()
    
    alerts = []

    for loan in loans:
        loan.user_is_guarantor = loan.guarantor_set.filter(
            member=member
        ).exists()
        
        if loan.approved:
            alerts.append("Your loan has been approved")

        if loan.repayment_amount and loan.remaining_balance() == 0:
            alerts.append("You have fully repaid your loan")

    if member.savings_balance < 100:
        alerts.append("Your balance is low")

    context = {
        'member': member,
        'deposits': deposits,
        'loans': loans,
        'total_deposits': total_deposits,
        'total_savings': total_savings,
        'pending_loans': pending_loans,
        'total_loans': total_loans,
        'approved_loans': approved_loans,

        'alerts': alerts,
    }

    return render(request, 'members/home.html', context)

@login_required
def add_member(request):
    if request.method == "POST":
        form = MemberForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = MemberForm()

    return render(request, 'members/add_member.html', {'form': form})

@login_required
def members(request):
    return render(request, 'members/members.html')

@login_required
def member_list(request):
    members = Member.objects.all()
    return render(request, 'members/member_list.html', {'members': members})

@login_required
def deposit(request):

    member = get_object_or_404(Member, user=request.user)

    if request.method == "POST":
        form = DepositForm(request.POST)
        if form.is_valid():
            deposit = form.save(commit=False)
            deposit.member = member   # 🔥 auto assign
            deposit.save()
            return redirect('home')
    else:
        form = DepositForm()

    return render(request, 'members/deposit.html', {'form': form})     
 
@login_required
def member_detail(request, member_id):
    member = get_object_or_404(Member, id=member_id)

    deposits = Deposit.objects.filter(member=member)

    context = {
        'member': member,
        'deposits': deposits
    }

    return render(request, 'members/member_detail.html', context)
 
@login_required
def members(request):
    members = Member.objects.all()

    return render(request, 'members/members.html', {'members': members}) 

@login_required
def apply_loan(request):

    member = get_object_or_404(Member, user=request.user)

    if request.method == "POST":
        form = LoanForm(request.POST)
        if form.is_valid():
            loan = form.save(commit=False)
            loan.member = member   #  auto assign
            loan.save()
            return redirect('home')
    else:
        form = LoanForm()

    return render(request, 'members/apply_loan.html', {'form': form})
 
@login_required
def repay_loan(request, loan_id):
    loan = Loan.objects.get(id=loan_id)

    if request.method == "POST":
        form = RepaymentForm(request.POST)
        if form.is_valid():
            repayment = form.save(commit=False)

            #  Prevent overpaying
            if repayment.amount > loan.remaining_balance():
                messages.error(request, "Amount exceeds remaining balance!")
            else:
                repayment.loan = loan
                repayment.save()
                messages.success(request, "Repayment successful!")
                return redirect('home')
    else:
        form = RepaymentForm()

    return render(request, 'members/repay_loan.html', {
        'form': form,
        'loan': loan
    })
    
def login_view(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')
    
    return render(request, 'members/login.html') 
 
def register(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = User.objects.create_user(username=username, password=password)

        # 🔥 create linked member automatically
        Member.objects.create(
            user=user,
            first_name=username,
            last_name="",
            id_number="",
            phone="",
            email=""
        )

        login(request, user)
        return redirect('home')

    return render(request, 'members/register.html')
 
def logout_view(request):
    logout(request)
    return redirect('login') 
 
@login_required
def withdraw(request):

    member = request.user.member

    if request.method == "POST":
        form = WithdrawalForm(request.POST)
        if form.is_valid():
            withdrawal = form.save(commit=False)

            # 🔥 Prevent overdrawing
            if withdrawal.amount > member.savings_balance:
                messages.error(request, "Insufficient balance!")
            else:
                withdrawal.member = member

                # reduce balance
                member.savings_balance -= withdrawal.amount
                member.save()

                withdrawal.save()
                messages.success(request, "Withdrawal successful!")
                return redirect('home')
    else:
        form = WithdrawalForm()

    return render(request, 'members/withdraw.html', {'form': form}) 
 
def add_guarantor(request, loan_id):
    loan = Loan.objects.get(id=loan_id)
    member = request.user.member

    # Prevent guaranteeing your own loan
    if loan.member == member:
        return redirect('home')

    if not Guarantor.objects.filter(loan=loan, member=member).exists():
        Guarantor.objects.create(loan=loan, member=member)

    return redirect('home')