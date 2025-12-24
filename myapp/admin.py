from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Room, Booking, Feedback, Inquiry, Slider


# ================================
# CUSTOM USER ADMIN
# ================================
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ['email']
    list_display = ['email', 'username', 'is_staff', 'is_active']
    search_fields = ['email', 'username']
    list_filter = ['is_staff', 'is_superuser', 'is_active']

    fieldsets = (
        ('Login Info', {
            'fields': ('email', 'password')
        }),
        ('Personal Info', {
            'fields': (
                'username',
                'first_name',
                'last_name',
                'phone',
                'address'
            )
        }),
        ('Permissions', {
            'fields': (
                'is_active',
                'is_staff',
                'is_superuser',
                'groups',
                'user_permissions'
            )
        }),
        ('Important Dates', {
            'fields': ('last_login', 'date_joined')
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email',
                'username',
                'password1',
                'password2',
                'is_staff',
                'is_superuser'
            ),
        }),
    )

    filter_horizontal = ('groups', 'user_permissions')


# ================================
# ROOM ADMIN
# ================================
@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['room_number', 'room_type', 'price', 'capacity', 'is_available']
    list_filter = ['room_type', 'is_available']
    search_fields = ['room_number', 'room_type']
    list_editable = ['is_available']


# ================================
# BOOKING ADMIN
# ================================
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = [
        'user',
        'room',
        'check_in',
        'check_out',
        'status',
        'booked_at'
    ]
    list_filter = ['status', 'check_in']
    search_fields = ['user__email', 'room__room_number']
    actions = ['approve_booking', 'cancel_booking']

    def approve_booking(self, request, queryset):
        queryset.update(status='Approved')
    approve_booking.short_description = "Approve selected bookings"

    def cancel_booking(self, request, queryset):
        queryset.update(status='Cancelled')
    cancel_booking.short_description = "Cancel selected bookings"


# ================================
# FEEDBACK ADMIN
# ================================
@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ['user', 'message_preview', 'created_at']
    search_fields = ['user__email', 'message']
    list_filter = ['created_at']
    
    def message_preview(self, obj):
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message
    message_preview.short_description = 'Feedback'


# ================================
# INQUIRY (GUEST USER)
# ================================
@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'created_at']
    search_fields = ['name', 'email']
    list_filter = ['created_at']


# ================================
# SLIDER ADMIN
# ================================
@admin.register(Slider)
class SliderAdmin(admin.ModelAdmin):
    list_display = ['title', 'is_active', 'order', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title', 'description']
    list_editable = ['is_active', 'order']
    ordering = ['order']