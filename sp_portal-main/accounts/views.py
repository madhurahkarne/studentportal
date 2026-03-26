from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import get_user_model
import random
from .models import OTP
from .models import CustomUser
from django.contrib.auth import login
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from .models import CustomUser, OTP
from .forms import OTPVerificationForm

User = get_user_model()  # This will be your CustomUser

def home(request):
    from jobs.models import Job
    featured_jobs = Job.objects.filter(is_active=True)[:6]
    total_jobs = Job.objects.filter(is_active=True).count()
    total_students = User.objects.filter(user_type='student').count()
    total_companies = User.objects.filter(user_type='company').count()
    
    context = {
        'featured_jobs': featured_jobs,
        'total_jobs': total_jobs,
        'total_students': total_students,
        'total_companies': total_companies,
    }
    return render(request, 'home.html', context)

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        user_type = request.POST.get('user_type', 'student')
        phone_number = request.POST.get('phone_number', '').strip()

        # ❌ No username uniqueness check here – duplicate usernames allowed
        # ✅ Only email uniqueness is enforced
        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, 'This email is already registered. Please login.')
            return redirect('login')

        # Create user with random password (password never used)
        random_password = CustomUser.objects.make_random_password()
        user = CustomUser.objects.create_user(
            username=username,
            email=email,
            password=random_password,
            user_type=user_type,
            phone_number=phone_number,
            email_verified=False,
            display_name=username
        )

        # Generate OTP
        otp = str(random.randint(100000, 999999))
        OTP.objects.create(user=user, otp=otp)

        # Send OTP (console backend for testing)
        try:
            send_mail(
                'SP_Portal - Email Verification OTP',
                f'Hello {username},\n\nYour OTP for email verification is: {otp}\n\nThis OTP is valid for 10 minutes.',
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
            messages.success(request, 'Registration successful! Please check your email for OTP.')
        except Exception as e:
            print(f"Email error: {e}")
            messages.warning(request, 'Registration successful but email sending failed.')

        request.session['user_id'] = user.id
        return redirect('verify_otp')

    return render(request, 'accounts/register.html')
def verify_otp(request):
    user_id = request.session.get('user_id')
    if not user_id:
        messages.error(request, 'Session expired. Please register again.')
        return redirect('register')

    user = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        otp = request.POST.get('otp')
        try:
            otp_obj = OTP.objects.filter(user=user, otp=otp, is_used=False).latest('created_at')
            otp_obj.is_used = True
            otp_obj.save()

            user.email_verified = True
            user.save()

            # Auto login
            login(request, user)

            messages.success(request, 'Email verified successfully! You are now logged in.')
            del request.session['user_id']

            # Redirect based on user_type
            if user.user_type == 'student':
                try:
                    from student.models import StudentProfile
                    if StudentProfile.objects.filter(user=user).exists():
                        return redirect('student_dashboard')
                    else:
                        return redirect('create_student_profile')
                except:
                    return redirect('create_student_profile')
            else:
                try:
                    from company.models import CompanyProfile
                    if CompanyProfile.objects.filter(user=user).exists():
                        return redirect('company_dashboard')
                    else:
                        return redirect('create_company_profile')
                except:
                    return redirect('create_company_profile')

        except OTP.DoesNotExist:
            messages.error(request, 'Invalid OTP. Please try again.')

    return render(request, 'accounts/verify_otp.html', {'email': user.email})

def resend_otp(request):
    user_id = request.session.get('user_id')
    if not user_id:
        messages.error(request, 'Session expired. Please register again.')
        return redirect('register')

    user = get_object_or_404(User, id=user_id)
    otp = str(random.randint(100000, 999999))
    OTP.objects.create(user=user, otp=otp)

    try:
        send_mail(
            'SP_Portal - New OTP',
            f'Hello {user.username},\n\nYour new OTP is: {otp}\n\nValid for 10 minutes.',
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
        messages.success(request, 'New OTP sent to your email.')
    except Exception as e:
        messages.error(request, 'Failed to send OTP. Please try again.')

    return redirect('verify_otp')

def user_login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        # Since we are using email as username, we need to get the user by email
        try:
            user = User.objects.get(email=email)
            user = authenticate(request, username=user.username, password=password)
        except User.DoesNotExist:
            user = None
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            if user.user_type == 'student':
                try:
                    from student.models import StudentProfile
                    if StudentProfile.objects.filter(user=user).exists():
                        return redirect('student_dashboard')
                    else:
                        return redirect('create_student_profile')
                except:
                    return redirect('create_student_profile')
            else:
                try:
                    from company.models import CompanyProfile
                    if CompanyProfile.objects.filter(user=user).exists():
                        return redirect('company_dashboard')
                    else:
                        return redirect('create_company_profile')
                except:
                    return redirect('create_company_profile')
        else:
            messages.error(request, 'Invalid email or password.')
    return render(request, 'accounts/login.html')

@login_required
def user_logout(request):
    logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('home')
from django.shortcuts import render
from jobs.models import Job

def home(request):
    """Home page - shows featured jobs and statistics"""
    featured_jobs = Job.objects.filter(is_active=True)[:6]
    total_jobs = Job.objects.filter(is_active=True).count()
    total_students = CustomUser.objects.filter(user_type='student').count()
    total_companies = CustomUser.objects.filter(user_type='company').count()

    context = {
        'featured_jobs': featured_jobs,
        'total_jobs': total_jobs,
        'total_students': total_students,
        'total_companies': total_companies,
    }
    return render(request, 'home.html', context)

def about(request):
    """About Us page"""
    return render(request, 'about.html')

import random
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from .models import CustomUser, OTP

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        user_type = request.POST.get('user_type', 'student')
        phone_number = request.POST.get('phone_number', '').strip()

        # Only check email uniqueness (username duplicates allowed)
        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, 'This email is already registered. Please login.')
            return redirect('login')

        # Create user with random password
        random_password = CustomUser.objects.make_random_password()
        user = CustomUser.objects.create_user(
            username=username,
            email=email,
            password=random_password,
            user_type=user_type,
            phone_number=phone_number,
            email_verified=False,
            display_name=username
        )

        # Generate OTP
        otp = str(random.randint(100000, 999999))
        OTP.objects.create(user=user, otp=otp)

        # Send OTP email – if fails, do not show error
        try:
            send_mail(
                'SP_Portal - Email Verification OTP',
                f'Hello {username},\n\nYour OTP for email verification is: {otp}\n\nThis OTP is valid for 10 minutes.',
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
            messages.success(request, 'Registration successful! Please check your email for OTP.')
        except Exception as e:
            # Email sending failed – only show generic success message
            messages.info(request, 'Registration successful.')
            # You can log the error if needed
            print(f"Email sending failed: {e}")

        request.session['user_id'] = user.id
        return redirect('verify_otp')

    return render(request, 'accounts/register.html')
from django.contrib.auth import update_session_auth_hash
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta

def forgot_password(request):
    """Step 1: User enters email, we send OTP"""
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            messages.error(request, 'No account found with that email address.')
            return render(request, 'accounts/forgot_password.html')

        # Generate OTP
        otp = str(random.randint(100000, 999999))
        OTP.objects.create(user=user, otp=otp, purpose='password_reset')

        # Send OTP email
        try:
            send_mail(
                'SP_Portal - Password Reset OTP',
                f'Hello {user.username},\n\nYour OTP to reset your password is: {otp}\n\nThis OTP is valid for 10 minutes.\n\nIf you did not request this, please ignore this email.',
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
            messages.success(request, 'OTP sent to your email. Please check.')
            request.session['reset_email'] = email
            return redirect('reset_password_verify')
        except Exception as e:
            messages.error(request, 'Failed to send OTP. Please try again later.')
            return render(request, 'accounts/forgot_password.html')

    return render(request, 'accounts/forgot_password.html')

def reset_password_verify(request):
    """Step 2: Verify OTP and set new password"""
    email = request.session.get('reset_email')
    if not email:
        return redirect('forgot_password')

    if request.method == 'POST':
        otp_code = request.POST.get('otp')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'accounts/reset_password_verify.html')

        try:
            user = CustomUser.objects.get(email=email)
            # Find unused OTP for this user with purpose password_reset created within last 10 minutes
            otp_obj = OTP.objects.filter(
                user=user,
                otp=otp_code,
                purpose='password_reset',
                is_used=False,
                created_at__gte=timezone.now() - timedelta(minutes=10)
            ).latest('created_at')
            otp_obj.is_used = True
            otp_obj.save()

            # Set new password
            user.set_password(password1)
            user.save()

            # Update session to avoid logout
            update_session_auth_hash(request, user)

            messages.success(request, 'Password reset successful. You can now login with your new password.')
            # Clear session
            del request.session['reset_email']
            return redirect('login')
        except OTP.DoesNotExist:
            messages.error(request, 'Invalid or expired OTP.')
        except Exception as e:
            messages.error(request, 'Something went wrong. Please try again.')

    return render(request, 'accounts/reset_password_verify.html')
import random
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import update_session_auth_hash
from django.utils import timezone
from datetime import timedelta
from .models import CustomUser, OTP

def forgot_password(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            messages.error(request, 'No account found with that email address.')
            return render(request, 'accounts/forgot_password.html')

        # Generate OTP
        otp = str(random.randint(100000, 999999))
        OTP.objects.create(user=user, otp=otp, purpose='password_reset')  # if purpose field exists

        # Send OTP email (or print to console if using console backend)
        try:
            send_mail(
                'SP_Portal - Password Reset OTP',
                f'Hello {user.username},\n\nYour OTP to reset your password is: {otp}\n\nThis OTP is valid for 10 minutes.',
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
            messages.success(request, 'OTP sent to your email. Please check.')
        except Exception as e:
            # For development, print OTP in terminal
            print(f"Email error: {e}")
            messages.info(request, f'OTP is: {otp} (check terminal if email not configured)')

        request.session['reset_email'] = email
        return redirect('reset_password_verify')

    return render(request, 'accounts/forgot_password.html')

def reset_password_verify(request):
    email = request.session.get('reset_email')
    if not email:
        return redirect('forgot_password')

    if request.method == 'POST':
        otp_code = request.POST.get('otp', '').strip()
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'accounts/reset_password_verify.html')

        try:
            user = CustomUser.objects.get(email=email)
            # Find the latest unused OTP for password reset within 10 minutes
            otp_obj = OTP.objects.filter(
                user=user,
                otp=otp_code,
                purpose='password_reset',   # remove this line if you don't have purpose field
                is_used=False,
                created_at__gte=timezone.now() - timedelta(minutes=10)
            ).latest('created_at')
            otp_obj.is_used = True
            otp_obj.save()

            user.set_password(password1)
            user.save()
            update_session_auth_hash(request, user)  # keep logged in if already authenticated

            messages.success(request, 'Password reset successful. You can now login with your new password.')
            del request.session['reset_email']
            return redirect('login')
        except OTP.DoesNotExist:
            messages.error(request, 'Invalid or expired OTP.')
        except Exception as e:
            messages.error(request, 'Something went wrong. Please try again.')

    return render(request, 'accounts/reset_password_verify.html')
from .forms import OTPVerificationForm   # make sure this form exists

def verify_otp(request):
    user_id = request.session.get('user_id')
    if not user_id:
        messages.error(request, 'Session expired. Please register again.')
        return redirect('register')

    user = get_object_or_404(CustomUser, id=user_id)

    if request.method == 'POST':
        form = OTPVerificationForm(request.POST)
        if form.is_valid():
            otp = form.cleaned_data.get('otp')
            # ... verify OTP as before ...
    else:
        form = OTPVerificationForm()   # 👈 create a blank form

    return render(request, 'accounts/verify_otp.html', {
        'form': form,
        'email': user.email
    })
def verify_otp(request):
    user_id = request.session.get('user_id')
    if not user_id:
        messages.error(request, 'Session expired. Please register again.')
        return redirect('register')

    user = get_object_or_404(CustomUser, id=user_id)

    if request.method == 'POST':
        form = OTPVerificationForm(request.POST)
        if form.is_valid():
            otp = form.cleaned_data['otp']
            try:
                # Find the latest unused OTP for this user created within last 10 minutes
                otp_obj = OTP.objects.filter(
                    user=user,
                    otp=otp,
                    is_used=False,
                    created_at__gte=timezone.now() - timedelta(minutes=10)
                ).latest('created_at')
                otp_obj.is_used = True
                otp_obj.save()

                # Mark email as verified
                user.email_verified = True
                user.save()

                # Log the user in
                login(request, user)

                messages.success(request, 'Email verified successfully! You are now logged in.')

                # Clear the session
                del request.session['user_id']

                # Redirect based on user type
                if user.user_type == 'student':
                    try:
                        from student.models import StudentProfile
                        if StudentProfile.objects.filter(user=user).exists():
                            return redirect('student_dashboard')
                        else:
                            return redirect('create_student_profile')
                    except:
                        return redirect('create_student_profile')
                else:
                    try:
                        from company.models import CompanyProfile
                        if CompanyProfile.objects.filter(user=user).exists():
                            return redirect('company_dashboard')
                        else:
                            return redirect('create_company_profile')
                    except:
                        return redirect('create_company_profile')

            except OTP.DoesNotExist:
                messages.error(request, 'Invalid or expired OTP. Please try again.')
    else:
        form = OTPVerificationForm()

    return render(request, 'accounts/verify_otp.html', {'form': form, 'email': user.email})