from django.contrib import admin
from .models import SupportTicket, SupportChatMessage, UserLoginActivity


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "subject", "status", "created_at", "updated_at", "answered_at")
    list_filter = ("status", "created_at", "answered_at")
    search_fields = ("user__email", "subject", "message", "admin_reply")
    ordering = ("-updated_at", "-created_at")


@admin.register(SupportChatMessage)
class SupportChatMessageAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "sender", "created_at")
    list_filter = ("sender", "created_at")
    search_fields = ("user__email", "message")
    ordering = ("-created_at",)


@admin.register(UserLoginActivity)
class UserLoginActivityAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "source", "login_at", "last_seen", "logout_at", "ip_address")
    list_filter = ("source", "login_at", "logout_at")
    search_fields = ("user__email", "ip_address", "user_agent")
    ordering = ("-login_at",)
