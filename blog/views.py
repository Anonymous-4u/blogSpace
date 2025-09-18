from django.shortcuts import render, redirect
from . models import Posts
from .forms import CustomUserCreationForm
from django.shortcuts import get_object_or_404
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.core.mail import send_mail
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
# from django.template.loader import render_to_string
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.conf import settings
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_protect
from django.contrib.auth.decorators import login_required
import os

# Create your views here.
def signin_or_up(request):
    return render(request, 'base.html')

def postDetail(request, pk):
    posts = get_object_or_404(Posts.objects.select_related('author__profile'), pk=pk)
    previous_post = Posts.objects.filter(id__lt=posts.pk).order_by('-id').first()
    next_post = Posts.objects.filter(id__gt=posts.pk).order_by('id').first()
    
    context = {
        "posts": posts,
        "previous": previous_post,
        "next": next_post,
    }
    return render(request, 'postdetail.html', context)

def postlist(request):
    query = request.GET.get('q', '')
    posts = Posts.objects.select_related('author').all().order_by('-posted_at')
    
    if query:
        # Search across title, author username, and category
        posts = posts.filter(
            Q(title__icontains=query) |
            Q(author__username__icontains=query) |  # Access username from User model
            Q(category__icontains=query)  # if category is CharField
        )
    
    context = {
        'posts': posts,
        'query': query,
    }
    return render(request, 'postlist.html', context)

def register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST, request.FILES)
        
        if form.is_valid():
            user = form.save()
            
            # For AJAX requests, return JSON response
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.content_type == 'application/json':
                return JsonResponse({
                    'success': True,
                    'message': 'Account created successfully!',
                    'redirect': reverse("signinorup")
                })
            
            # For regular form submission
            messages.success(request, 'Account created successfully! Please sign in.')
            return redirect("signinorup")
        else:
            # Prepare error messages for JSON response
            error_dict = {}
            error_messages = []
            
            for field, errors in form.errors.items():
                error_dict[field] = errors
                for error in errors:
                    error_messages.append(f"{field.title()}: {error}")
            
            # For AJAX requests, return JSON response
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.content_type == 'application/json':
                return JsonResponse({
                    'success': False,
                    'errors': error_dict,
                    'message': '; '.join(error_messages)
                })
            
            # For regular form submission
            for message in error_messages:
                messages.error(request, message)
    else:
        form = CustomUserCreationForm()
    
    return render(request, "base.html", {"form": form})

def login_view(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")
        
        try:
            user_obj = User.objects.get(email=email)
            user = authenticate(request, username=user_obj.username, password=password)
        except User.DoesNotExist:
            user = None
        
        if user is not None:
            login(request, user)
            
            # For AJAX requests, return JSON response
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.content_type == 'application/json':
                return JsonResponse({
                    'success': True,
                    'message': 'Login successful!',
                    'redirect': reverse("home")  # Change this to your actual home URL
                })
            
            # For regular form submission
            return redirect("home")
        else:
            error_message = "Invalid email or password"
            
            # For AJAX requests, return JSON response
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.content_type == 'application/json':
                return JsonResponse({
                    'success': False,
                    'message': error_message
                })
            
            # For regular form submission
            messages.error(request, error_message)
    
    return render(request, "base.html")

def password_reset_request(request):
    """
    Handle password reset requests
    """
    if request.method == "POST":
        email = request.POST.get("email")
        
        try:
            user = User.objects.get(email=email)
            
            # Generate password reset token
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            
            # Create reset link
            reset_link = request.build_absolute_uri(
                reverse("password_reset_confirm", kwargs={"uidb64": uid, "token": token})
            )
            
            # Prepare email content
            subject = 'BlogSpace - Password Reset Request'
            message = f"""
            Hi {user.first_name or user.username},
            
            You requested a password reset for your BlogSpace account.
            
            Click the link below to reset your password:
            {reset_link}
            
            If you didn't request this, please ignore this email.
            
            This link will expire in 24 hours.
            
            Best regards,
            BlogSpace Team
            """
            
            # Send email
            try:
                send_mail(
                    subject,
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                    [email],
                    fail_silently=False,
                )
                
                # For AJAX requests, return JSON response
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.content_type == 'application/json':
                    return JsonResponse({
                        'success': True,
                        'message': 'Password reset link has been sent to your email',
                        "redirect": reverse("signinorup")
                    })
                
                # For regular form submission
                messages.success(request, 'Password reset link has been sent to your email')
                return redirect("signinorup")
                
            except Exception as e:
                error_message = "Failed to send email. Please try again later."
                
                # For AJAX requests, return JSON response
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.content_type == 'application/json':
                    return JsonResponse({
                        'success': False,
                        'message': error_message
                    })
                
                # For regular form submission
                messages.error(request, error_message)
                
        except User.DoesNotExist:
            error_message = "No account found with this email address"
            
            # For AJAX requests, return JSON response
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.content_type == 'application/json':
                return JsonResponse({
                    'success': False,
                    'message': error_message
                })
            
            # For regular form submission
            messages.error(request, error_message)
    
    return render(request, "base.html")

def password_reset_confirm(request, uidb64, token):
    try:
        from django.utils.http import urlsafe_base64_decode
        from django.contrib.auth.tokens import default_token_generator
        from django.contrib.auth.models import User
        from django.contrib import messages
        from django.shortcuts import render, redirect
        from django.http import JsonResponse
        
        # Clear any existing messages first
        storage = messages.get_messages(request)
        for _ in storage:
            pass  # This consumes/clears all existing messages
        
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
        
        # Check if token is valid
        token_valid = default_token_generator.check_token(user, token)
        
        if not token_valid:
            messages.error(request, "Invalid or expired password reset link. Please request a new password reset.")
            return render(request, "password_reset_form.html", {
                "uidb64": uidb64,
                "token": token,
                "valid_link": False
            })
        
        # Handle POST request (password reset submission)
        if request.method == "POST":
            new_password = request.POST.get("new_password")
            confirm_password = request.POST.get("confirm_password")

            # AJAX request - return JSON for JS to handle
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                # Validate token again for POST request
                if not default_token_generator.check_token(user, token):
                    return JsonResponse({
                        'success': False,
                        'message': 'Invalid or expired password reset link. Please request a new password reset.'
                    })
                
                if not new_password or not confirm_password:
                    return JsonResponse({
                        'success': False,
                        'message': 'Please fill in all fields'
                    })
                    
                if new_password != confirm_password:
                    return JsonResponse({
                        'success': False,
                        'message': 'Passwords do not match'
                    })
                    
                # if len(new_password) < 8:
                #     return JsonResponse({
                #         'success': False,
                #         'message': 'Password must be at least 8 characters long'
                #     })

                # Reset password successfully
                user.set_password(new_password)
                user.save()
                
                return JsonResponse({
                    'success': True,
                    'redirect_url': '/blog/signinorup/',
                    'message': 'Password reset successful!'
                })

        # GET request - render the form
        return render(request, "password_reset_form.html", {
            "uidb64": uidb64,
            "token": token,
            "valid_link": True
        })

    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        # Clear messages before adding error
        storage = messages.get_messages(request)
        for _ in storage:
            pass
            
        messages.error(request, "Invalid password reset link. Please request a new password reset.")
        return render(request, "password_reset_form.html", {
            "uidb64": uidb64,
            "token": token,
            "valid_link": False
        })
# Optional: View to handle the main auth page
def test(request):
    raise Exception("Error 505")

def profile_view(request):
    posts = Posts.objects.filter(author=request.user).order_by('-posted_at')
    total_reading_time = sum(post.reading_time for post in posts)
    
    context = {
        'posts': posts,
        'total_reading_time': total_reading_time,
    }
    return render(request, 'profile.html', context)

def edit_profile(request):
    if request.method == 'POST':
        # Handle form submission
        user = request.user
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        user.username = request.POST.get('username')
        user.email = request.POST.get('email')
        user.save()
        
        profile = user.profile
        profile.bio = request.POST.get('bio')
        if 'profile' in request.FILES:
            profile.profile = request.FILES['profile']
        profile.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('edit_profile')
    
    return render(request, 'edit_profile.html')

@login_required
@csrf_protect
@require_http_methods(["GET", "POST"])
def create_post_view(request):
    if request.method == 'GET':
        # Handle GET requests to render the form
        return render(request, 'create_post.html')
    
    elif request.method == 'POST':
        # Check if it's an AJAX request
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        
        try:
            # Check if user is authenticated
            if not request.user.is_authenticated:
                if is_ajax:
                    return JsonResponse({
                        'success': False,
                        'message': 'You must be logged in to create a post.'
                    }, status=401)
                else:
                    # Redirect to login page or show error
                    from django.contrib.auth.decorators import login_required
                    return redirect('signinorup')  # Adjust to your login URL name
            
            # Extract form data
            title = request.POST.get('title', '').strip()
            description = request.POST.get('description', '').strip()
            category = request.POST.get('category', 'Django')
            intro = request.POST.get('intro', '').strip()
            conclusion = request.POST.get('conclusion', '').strip()
            recommendation = request.POST.get('recommendation', '').strip()
            important = request.POST.get('important', '').strip()
            image = request.FILES.get('image')
            
            # Validation
            errors = {}
            if not title:
                errors['title'] = ['Title is required.']
            elif len(title) > 250:
                errors['title'] = ['Title must be less than 250 characters.']
            
            if not description:
                errors['description'] = ['Main content is required.']
            
            # Return validation errors if any
            if errors:
                if is_ajax:
                    return JsonResponse({
                        'success': False, 
                        'errors': errors,
                        'message': 'Please fix the errors and try again.'
                    }, status=400)
                else:
                    return render(request, 'create_post.html', {
                        'errors': errors,
                        'title': title,
                        'description': description,
                        'category': category,
                        'intro': intro,
                        'conclusion': conclusion,
                        'recommendation': recommendation,
                        'important': important,
                    })
            
            # Debug: Print form data
            print("DEBUG - Form data:")
            print(f"  title: {title}")
            print(f"  description: {description[:50]}...")
            print(f"  category: {category}")
            print(f"  intro: {intro[:30] if intro else 'None'}...")
            print(f"  image: {image}")
            print(f"  author: {request.user}")
            
            # Create post with authenticated user
            post = Posts.objects.create(
                title=title,
                description=description,
                category=category,
                intro=intro,
                conclusion=conclusion,
                recommendation=recommendation,
                important=important,
                image=image,
                author=request.user,  # Set the authenticated user as author
            )
            
            # Return success response
            if is_ajax:
                return JsonResponse({
                    'success': True,
                    'message': 'Yay! Post done, back we go!',
                    'post_id': post.id
                })
            else:
                # For non-AJAX requests, redirect or render success page
                from django.shortcuts import redirect
                return redirect('create_post')  # or wherever you want to redirect
        
        except Exception as e:
            # Log error for debugging
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f'Error creating post: {str(e)}', exc_info=True)
            
            if is_ajax:
                return JsonResponse({
                    'success': False,
                    'message': 'An error occurred while creating the post.'
                }, status=500)
            else:
                return render(request, 'create_post.html', {
                    'error': 'An error occurred while creating the post.',
                    'title': request.POST.get('title', ''),
                    'description': request.POST.get('description', ''),
                    'category': request.POST.get('category', 'Django'),
                    'intro': request.POST.get('intro', ''),
                    'conclusion': request.POST.get('conclusion', ''),
                    'recommendation': request.POST.get('recommendation', ''),
                    'important': request.POST.get('important', ''),
                })
                
@login_required
def delete_post(request, pk):
    post = get_object_or_404(Posts, pk=pk, author=request.user)

    try:
        post.delete()
        messages.success(request, "✅ Post deleted successfully!")
    except Exception as e:
        messages.error(request, "❌ Something went wrong while deleting!")

    return redirect("profile") 

@login_required
@require_http_methods(["GET", "POST"])
def edit_post(request, pk):
    post = get_object_or_404(Posts, id=pk)
    
    # Check if user is the author of the post
    if post.author != request.user:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'message': 'You are not authorized to edit this post.'
            })
        else:
            messages.error(request, 'You are not authorized to edit this post.')
            return redirect('profile')
    
    if request.method == 'POST':
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            # AJAX request handling
            try:
                # Get and validate form data
                title = request.POST.get('title', '').strip()
                description = request.POST.get('description', '').strip()
                intro = request.POST.get('intro', '').strip()
                conclusion = request.POST.get('conclusion', '').strip()
                recommendation = request.POST.get('recommendation', '').strip()
                important = request.POST.get('important', '').strip()
                category = request.POST.get('category', 'Other')
                
                # Basic validation
                if not title:
                    return JsonResponse({
                        'success': False,
                        'message': 'Title is required.'
                    })
                
                if not description:
                    return JsonResponse({
                        'success': False,
                        'message': 'Main content is required.'
                    })
                
                if len(title) > 250:
                    return JsonResponse({
                        'success': False,
                        'message': 'Title must be less than 250 characters.'
                    })
                
                # Update post fields
                post.title = title
                post.description = description
                post.intro = intro if intro else None
                post.conclusion = conclusion if conclusion else None
                post.recommendation = recommendation if recommendation else None
                post.important = important if important else None
                post.category = category
                post.updated_at = timezone.now()
                
                # Handle image upload
                if 'image' in request.FILES:
                    # Delete old image if exists
                    if post.image:
                        old_image_path = post.image.path
                        if os.path.exists(old_image_path):
                            os.remove(old_image_path)
                    
                    # Validate image
                    image = request.FILES['image']
                    if image.size > 10 * 1024 * 1024:  # 10MB limit
                        return JsonResponse({
                            'success': False,
                            'message': 'Image size must be less than 10MB.'
                        })
                    
                    # Check file extension
                    allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
                    file_extension = os.path.splitext(image.name)[1].lower()
                    if file_extension not in allowed_extensions:
                        return JsonResponse({
                            'success': False,
                            'message': 'Only JPG, PNG, GIF, and WebP images are allowed.'
                        })
                    
                    post.image = image
                
                # Handle image removal
                elif request.POST.get('remove_image') == 'true':
                    if post.image:
                        # Delete physical file
                        old_image_path = post.image.path
                        if os.path.exists(old_image_path):
                            os.remove(old_image_path)
                        post.image = None
                
                # Save the post
                post.save()
                
                return JsonResponse({
                    'success': True,
                    'message': 'Post updated successfully!'
                })
                
            except ValidationError as e:
                return JsonResponse({
                    'success': False,
                    'message': str(e)
                })
            except Exception as e:
                return JsonResponse({
                    'success': False,
                    'message': f'An error occurred: {str(e)}'
                })
        
        else:
            # Regular form submission (fallback)
            try:
                title = request.POST.get('title', '').strip()
                description = request.POST.get('description', '').strip()
                intro = request.POST.get('intro', '').strip()
                conclusion = request.POST.get('conclusion', '').strip()
                recommendation = request.POST.get('recommendation', '').strip()
                important = request.POST.get('important', '').strip()
                category = request.POST.get('category', 'Other')
                
                # Basic validation
                if not title or not description:
                    messages.error(request, 'Title and main content are required.')
                    return render(request, 'edit_post.html', {'post': post})
                
                # Update post
                post.title = title
                post.description = description
                post.intro = intro if intro else None
                post.conclusion = conclusion if conclusion else None
                post.recommendation = recommendation if recommendation else None
                post.important = important if important else None
                post.category = category
                post.updated_at = timezone.now()
                
                # Handle image
                if 'image' in request.FILES:
                    if post.image:
                        old_image_path = post.image.path
                        if os.path.exists(old_image_path):
                            os.remove(old_image_path)
                    post.image = request.FILES['image']
                elif request.POST.get('remove_image'):
                    if post.image:
                        old_image_path = post.image.path
                        if os.path.exists(old_image_path):
                            os.remove(old_image_path)
                        post.image = None
                
                post.save()
                messages.success(request, 'Post updated successfully!')
                return redirect('profile')
                
            except Exception as e:
                messages.error(request, f'Error updating post: {str(e)}')
                return render(request, 'edit_post.html', {'post': post})
    
    # GET request - render the form
    return render(request, 'edit_post.html', {'post': post})

@login_required
def logout_view(request):
    """
    Enhanced logout view with AJAX support
    """
    # Check if it's AJAX request
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        logout(request)
        request.session.flush()
        return JsonResponse({
            'success': True,
            'message': 'Logged out successfully!',
            'redirect': reverse('home')
        })
    
    # Regular logout
    logout(request)
    request.session.flush()
    return redirect('postlist')