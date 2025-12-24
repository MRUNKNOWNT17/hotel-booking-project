from django.urls import path
from . import views

urlpatterns = [

    # ======================
    # PUBLIC / GUEST PAGES
    # ======================
    path('', views.home, name='home'),
    path('rooms/', views.room_list, name='rooms'),
    path('contact/', views.contact, name='contact'),

    # ======================
    # USER AUTHENTICATION
    # ======================
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Password Recovery
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('reset-password/<str:email>/', views.reset_password, name='reset_password'),
    
    # Profile Management
    path('profile/', views.user_profile, name='user_profile'),
    path('update-profile/', views.update_profile, name='update_profile'),

    # ======================
    # USER BOOKINGS
    # ======================
    path('book-room/<int:room_id>/', views.book_room, name='book_room'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('cancel-booking/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),

    # ======================
    # FEEDBACK
    # ======================
    path('feedback/', views.feedback, name='feedback'),

    # ======================
    # CUSTOM ADMIN (SUPERUSER ONLY)
    # ======================
    path('admin-login/', views.admin_login, name='admin_login'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/add-room/', views.add_room, name='add_room'),
    path('admin/manage-rooms/', views.manage_rooms, name='manage_rooms'),
    path('admin/update-room/<int:room_id>/', views.update_room, name='update_room'),
    path('admin/delete-room/<int:room_id>/', views.delete_room, name='delete_room'),
    path('admin/manage-bookings/', views.manage_bookings, name='manage_bookings'),
    path('admin/approve-booking/<int:booking_id>/', views.approve_booking_admin, name='approve_booking_admin'),
    path('admin/cancel-booking/<int:booking_id>/', views.cancel_booking_admin, name='cancel_booking_admin'),
    path('admin/manage-customers/', views.manage_customers, name='manage_customers'),
    path('admin/manage-feedback/', views.manage_feedback, name='manage_feedback'),
    path('admin/delete-feedback/<int:feedback_id>/', views.delete_feedback, name='delete_feedback'),
    path('admin/manage-sliders/', views.manage_sliders, name='manage_sliders'),
    path('admin/add-slider/', views.add_slider, name='add_slider'),
    path('admin/update-slider/<int:slider_id>/', views.update_slider, name='update_slider'),
    path('admin/delete-slider/<int:slider_id>/', views.delete_slider, name='delete_slider'),
    path('admin/logout/', views.admin_logout, name='admin_logout'),
]