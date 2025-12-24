from datetime import datetime

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q

from .models import User, Room, Booking, Inquiry, Feedback, Slider


# ================================
# HELPERS
# ================================
def superuser_required(user):
    return user.is_authenticated and user.is_superuser


# ================================
# HOME
# ================================
def home(request):
    rooms = Room.objects.all()[:6]  # Show only 6 rooms on homepage
    sliders = Slider.objects.filter(is_active=True).order_by('order')
    feedbacks = Feedback.objects.all().order_by('-created_at')[:6]  # Latest 6 feedbacks
    
    return render(request, 'home.html', {
        'rooms': rooms,
        'sliders': sliders,
        'feedbacks': feedbacks
    })


# ================================
# CONTACT
# ================================
def contact(request):
    if request.method == 'POST':
        Inquiry.objects.create(
            name=request.POST.get('name'),
            email=request.POST.get('email'),
            message=request.POST.get('message')
        )
        messages.success(request, "Your inquiry has been submitted successfully!")
        return redirect('contact')

    return render(request, 'contact.html')


# ================================
# AUTH
# ================================
def signup_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        username = request.POST.get('username')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        # Validation
        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return redirect('signup')
        
        if len(password1) < 6:
            messages.error(request, "Password must be at least 6 characters.")
            return redirect('signup')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect('signup')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return redirect('signup')
        
        User.objects.create_user(
            email=email,
            username=username,
            password=password1
        )
        messages.success(request, "Account created successfully! Please login.")
        return redirect('login')

    return render(request, 'signup.html')


def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(request, username=email, password=password)
        
        if user:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('home')
        else:
            messages.error(request, "Invalid email or password.")

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect('home')


# ================================
# PROFILE MANAGEMENT
# ================================
@login_required
def user_profile(request):
    return render(request, 'profile.html')


@login_required
def update_profile(request):
    if request.method == 'POST':
        user = request.user
        
        # Update basic info
        user.username = request.POST.get('username', user.username)
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.phone = request.POST.get('phone', '')
        user.address = request.POST.get('address', '')
        
        # Update password if provided
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        if new_password:
            if new_password == confirm_password:
                if len(new_password) >= 6:
                    user.set_password(new_password)
                    messages.success(request, "Password updated! Please login again.")
                    user.save()
                    logout(request)
                    return redirect('login')
                else:
                    messages.error(request, "Password must be at least 6 characters.")
                    return redirect('user_profile')
            else:
                messages.error(request, "Passwords do not match.")
                return redirect('user_profile')
        
        user.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('user_profile')
    
    return redirect('user_profile')


# ================================
# PASSWORD RECOVERY
# ================================
def forgot_password(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        username = request.POST.get('username')
        
        try:
            user = User.objects.get(email=email, username=username)
            # In production, you'd send an email here
            # For now, we'll redirect to reset page
            messages.success(request, "User verified! Please set your new password.")
            return redirect('reset_password', email=email)
        except User.DoesNotExist:
            messages.error(request, "No account found with this email and username combination.")
    
    return render(request, 'forgot_password.html')


def reset_password(request, email):
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        messages.error(request, "Invalid reset link.")
        return redirect('login')
    
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        if new_password == confirm_password:
            if len(new_password) >= 6:
                user.set_password(new_password)
                user.save()
                messages.success(request, "Password reset successful! Please login with your new password.")
                return redirect('login')
            else:
                messages.error(request, "Password must be at least 6 characters.")
        else:
            messages.error(request, "Passwords do not match.")
    
    return render(request, 'reset_password.html', {'email': email})


# ================================
# ROOMS
# ================================
def room_list(request):
    rooms = Room.objects.filter(is_available=True)
    room_type = request.GET.get('room_type')

    if room_type:
        rooms = rooms.filter(room_type=room_type)

    return render(request, 'rooms.html', {'rooms': rooms})


# ================================
# BOOKING
# ================================
@login_required
def book_room(request, room_id):
    room = get_object_or_404(Room, id=room_id)

    if request.method == 'POST':
        check_in_str = request.POST.get('check_in')
        check_out_str = request.POST.get('check_out')
        
        if not check_in_str or not check_out_str:
            messages.error(request, "Please select both check-in and check-out dates.")
            return redirect('book_room', room_id=room.id)
        
        check_in = datetime.strptime(check_in_str, '%Y-%m-%d').date()
        check_out = datetime.strptime(check_out_str, '%Y-%m-%d').date()
        
        # Validate dates
        today = datetime.now().date()
        if check_in < today:
            messages.error(request, "Check-in date cannot be in the past.")
            return redirect('book_room', room_id=room.id)
        
        if check_out <= check_in:
            messages.error(request, "Check-out date must be after check-in date.")
            return redirect('book_room', room_id=room.id)

        # Check for overlapping bookings
        overlap = Booking.objects.filter(
            room=room,
            status__in=['Pending', 'Approved']
        ).filter(
            Q(check_in__lt=check_out) &
            Q(check_out__gt=check_in)
        )

        if overlap.exists():
            messages.error(request, "Room is not available for selected dates.")
            return redirect('book_room', room_id=room.id)

        Booking.objects.create(
            user=request.user,
            room=room,
            check_in=check_in,
            check_out=check_out
        )

        messages.success(request, "Booking request submitted! Waiting for admin approval.")
        return redirect('my_bookings')

    return render(request, 'book_room.html', {'room': room})


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-booked_at')
    
    # Calculate stats
    total_bookings = bookings.count()
    pending_bookings = bookings.filter(status='Pending').count()
    approved_bookings = bookings.filter(status='Approved').count()
    
    # Add nights calculation to each booking
    bookings_with_nights = []
    for booking in bookings:
        nights = (booking.check_out - booking.check_in).days
        bookings_with_nights.append({
            'booking': booking,
            'nights': nights
        })
    
    context = {
        'bookings_data': bookings_with_nights,
        'total_bookings': total_bookings,
        'pending_bookings': pending_bookings,
        'approved_bookings': approved_bookings,
    }
    
    return render(request, 'my_bookings.html', context)


@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    
    if booking.status == 'Cancelled':
        messages.warning(request, "Booking is already cancelled.")
    else:
        booking.status = 'Cancelled'
        booking.save()
        messages.success(request, "Booking cancelled successfully.")
    
    return redirect('my_bookings')


# ================================
# FEEDBACK
# ================================
@login_required
def feedback(request):
    if request.method == 'POST':
        message = request.POST.get('message')
        if message and message.strip():
            Feedback.objects.create(
                user=request.user,
                message=message
            )
            messages.success(request, "Thank you for your feedback!")
            return redirect('home')
        else:
            messages.error(request, "Please enter your feedback.")

    return render(request, 'feedback.html')


# ================================
# CUSTOM ADMIN (SUPERUSER)
# ================================
def admin_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(request, username=email, password=password)
        
        if user and user.is_superuser:
            login(request, user)
            return redirect('admin_dashboard')
        else:
            messages.error(request, "Invalid credentials or not an admin.")

    return render(request, 'admin/admin_login.html')


@login_required
@user_passes_test(superuser_required)
def admin_dashboard(request):
    context = {
        'total_rooms': Room.objects.count(),
        'total_bookings': Booking.objects.count(),
        'pending_bookings': Booking.objects.filter(status='Pending').count(),
        'total_users': User.objects.filter(is_superuser=False).count(),
        'total_feedback': Feedback.objects.count(),
        'active_sliders': Slider.objects.filter(is_active=True).count(),
    }
    return render(request, 'admin/admin_dashboard.html', context)


@login_required
@user_passes_test(superuser_required)
def add_room(request):
    if request.method == 'POST':
        room_number = request.POST.get('room_number')
        
        if Room.objects.filter(room_number=room_number).exists():
            messages.error(request, "Room number already exists.")
            return redirect('add_room')
        
        Room.objects.create(
            room_number=room_number,
            room_type=request.POST.get('room_type'),
            price=request.POST.get('price'),
            capacity=request.POST.get('capacity'),
            description=request.POST.get('description'),
            image=request.FILES.get('image')
        )
        messages.success(request, "Room added successfully!")
        return redirect('manage_rooms')

    return render(request, 'admin/add_room.html')


@login_required
@user_passes_test(superuser_required)
def manage_rooms(request):
    rooms = Room.objects.all().order_by('room_number')
    return render(request, 'admin/manage_rooms.html', {'rooms': rooms})


@login_required
@user_passes_test(superuser_required)
def update_room(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    
    if request.method == 'POST':
        room.room_number = request.POST.get('room_number')
        room.room_type = request.POST.get('room_type')
        room.price = request.POST.get('price')
        room.capacity = request.POST.get('capacity')
        room.description = request.POST.get('description')
        
        if request.FILES.get('image'):
            room.image = request.FILES.get('image')
        
        room.is_available = request.POST.get('is_available') == 'on'
        room.save()
        
        messages.success(request, "Room updated successfully!")
        return redirect('manage_rooms')
    
    return render(request, 'admin/update_room.html', {'room': room})


@login_required
@user_passes_test(superuser_required)
def delete_room(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    room.delete()
    messages.success(request, "Room deleted successfully!")
    return redirect('manage_rooms')


@login_required
@user_passes_test(superuser_required)
def manage_bookings(request):
    bookings = Booking.objects.all().order_by('-booked_at')
    return render(request, 'admin/manage_bookings.html', {'bookings': bookings})


@login_required
@user_passes_test(superuser_required)
def approve_booking_admin(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    booking.status = 'Approved'
    booking.save()
    messages.success(request, f"Booking for {booking.user.email} approved!")
    return redirect('manage_bookings')


@login_required
@user_passes_test(superuser_required)
def cancel_booking_admin(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    booking.status = 'Cancelled'
    booking.save()
    messages.success(request, f"Booking for {booking.user.email} cancelled!")
    return redirect('manage_bookings')


@login_required
@user_passes_test(superuser_required)
def manage_customers(request):
    customers = User.objects.filter(is_superuser=False).order_by('-date_joined')
    return render(request, 'admin/manage_customers.html', {'customers': customers})


@login_required
@user_passes_test(superuser_required)
def manage_feedback(request):
    feedbacks = Feedback.objects.all().order_by('-created_at')
    return render(request, 'admin/manage_feedback.html', {'feedbacks': feedbacks})


@login_required
@user_passes_test(superuser_required)
def delete_feedback(request, feedback_id):
    feedback = get_object_or_404(Feedback, id=feedback_id)
    feedback.delete()
    messages.success(request, "Feedback deleted successfully!")
    return redirect('manage_feedback')


@login_required
@user_passes_test(superuser_required)
def manage_sliders(request):
    sliders = Slider.objects.all().order_by('order')
    return render(request, 'admin/manage_sliders.html', {'sliders': sliders})


@login_required
@user_passes_test(superuser_required)
def add_slider(request):
    if request.method == 'POST':
        Slider.objects.create(
            title=request.POST.get('title'),
            description=request.POST.get('description'),
            image=request.FILES.get('image'),
            button_text=request.POST.get('button_text', 'Learn More'),
            button_link=request.POST.get('button_link', '#'),
            is_active=request.POST.get('is_active') == 'on',
            order=request.POST.get('order', 0)
        )
        messages.success(request, "Slider added successfully!")
        return redirect('manage_sliders')
    
    return render(request, 'admin/add_slider.html')


@login_required
@user_passes_test(superuser_required)
def update_slider(request, slider_id):
    slider = get_object_or_404(Slider, id=slider_id)
    
    if request.method == 'POST':
        slider.title = request.POST.get('title')
        slider.description = request.POST.get('description')
        slider.button_text = request.POST.get('button_text')
        slider.button_link = request.POST.get('button_link')
        slider.is_active = request.POST.get('is_active') == 'on'
        slider.order = request.POST.get('order')
        
        if request.FILES.get('image'):
            slider.image = request.FILES.get('image')
        
        slider.save()
        messages.success(request, "Slider updated successfully!")
        return redirect('manage_sliders')
    
    return render(request, 'admin/update_slider.html', {'slider': slider})


@login_required
@user_passes_test(superuser_required)
def delete_slider(request, slider_id):
    slider = get_object_or_404(Slider, id=slider_id)
    slider.delete()
    messages.success(request, "Slider deleted successfully!")
    return redirect('manage_sliders')


@login_required
@user_passes_test(superuser_required)
def admin_logout(request):
    logout(request)
    return redirect('admin_login')