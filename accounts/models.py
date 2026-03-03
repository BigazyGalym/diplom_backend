# accounts/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.conf import settings
from django.utils import timezone
from datetime import date
import datetime

# ---------------- USER ----------------
class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(email, password, **extra_fields)

class User(AbstractUser):
    username = None
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, null=True, blank=True)
    profile_photo = models.ImageField(upload_to="profiles/", null=True, blank=True)
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    objects = UserManager()

    def __str__(self):
        return self.email

# ---------------- CATEGORY ----------------
class Category(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True)
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name

# ---------------- WALLET ----------------
class Wallet(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.name} — {self.balance}"

# ---------------- TRANSACTION ----------------
class Transaction(models.Model):
    TYPE_CHOICES = (
        ("income", "Income"),
        ("expense", "Expense"),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    category = models.ForeignKey(Category, null=True, blank=True, on_delete=models.SET_NULL)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField(auto_now_add=True)
    time = models.TimeField(default=datetime.time(0, 0))
    comment = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.type} | {self.category} | {self.amount}"

# ---------------- BUDGET ----------------
class Budget(models.Model):
    PERIOD_CHOICES = (
        ("month", "Month"),
        ("week", "Week"),
        ("custom", "Custom"),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, null=True, blank=True, on_delete=models.SET_NULL)
    limit = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    period_type = models.CharField(max_length=10, choices=PERIOD_CHOICES, default="month")
    start_date = models.DateField(default=date.today)
    end_date = models.DateField(default=date.today)

    def __str__(self):
        return f"{self.category.name if self.category else 'TOTAL'} — {self.limit}"

# ---------------- DEBT ----------------
class Debt(models.Model):
    TYPE_CHOICES = (
        ("lent", "Lent"),
        ("borrowed", "Borrowed"),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    counterparty = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    issued_date = models.DateField(default=date.today)
    issued_time = models.TimeField(default=datetime.time(9, 0))
    due_date = models.DateField()
    due_time = models.TimeField(default=datetime.time(18, 0))
    returned = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.type} — {self.counterparty} — {self.amount} ({self.issued_date} {self.issued_time})"


class EmailOTP(models.Model):
    PURPOSE_CHOICES = (
        ("verify", "Verify Email"),
        ("reset", "Reset Password"),
    )
    email = models.EmailField(db_index=True)
    code = models.CharField(max_length=6)
    purpose = models.CharField(max_length=16, choices=PURPOSE_CHOICES)
    expires_at = models.DateTimeField()
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.email} ({self.purpose})"


class SupportTicket(models.Model):
    STATUS_CHOICES = (
        ("open", "Open"),
        ("in_progress", "In progress"),
        ("answered", "Answered"),
        ("closed", "Closed"),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="support_tickets")
    subject = models.CharField(max_length=120, blank=True)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="open")
    admin_reply = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    answered_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Ticket #{self.pk} - {self.user.email} - {self.status}"


class SupportChatMessage(models.Model):
    SENDER_CHOICES = (
        ("user", "User"),
        ("admin", "Admin"),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="support_messages")
    sender = models.CharField(max_length=10, choices=SENDER_CHOICES)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.sender} -> {self.user.email}: {self.message[:40]}"


class UserLoginActivity(models.Model):
    SOURCE_CHOICES = (
        ("api", "API"),
        ("web_user", "Web User"),
        ("web_admin", "Web Admin"),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="login_activities")
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="api")
    login_at = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(default=timezone.now)
    logout_at = models.DateTimeField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-login_at"]
        indexes = [
            models.Index(fields=["user", "logout_at"]),
            models.Index(fields=["last_seen"]),
            models.Index(fields=["login_at"]),
        ]

    def __str__(self):
        return f"{self.user.email} ({self.source}) {self.login_at}"
