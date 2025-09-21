from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from django.utils.html import strip_tags
from ckeditor.fields import RichTextField
from django.dispatch import receiver
from django.db.models.signals import post_save, pre_save
import math
import os

# @receiver(pre_save, sender=User)
# def add_username_prefix(sender, instance, **kwargs):
#     """Add @ prefix to username before saving to database"""
#     if not instance.username.startswith("@"):
#         instance.username = "@" + instance.username

# generic path function
def user_profile_path(obj, filename):
    ext = filename.split('.')[-1]
    picname = f"{obj.user.username}_{obj.user.id}.{ext}"
    return os.path.join("user_pics", picname)

def post_image_path(obj, filename):
    ext = filename.split('.')[-1]
    picname = f"{obj.author.username}_{obj.category}_{obj.id or 'new'}.{ext}"
    return os.path.join("post_pics", picname)

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()
    else:
        Profile.objects.create(user=instance)

class Posts(models.Model):
    category = models.CharField(max_length=50, default="Django")
    title = models.CharField(max_length=250)
    image = models.ImageField(upload_to=post_image_path, blank=True, null=True)
    intro = models.TextField(blank=True, null=True)
    description = RichTextField()
    conclusion = models.TextField(blank=True, null=True)
    recommendation = models.TextField(blank=True, null=True)
    important = models.TextField(blank=True, null=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    posted_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def short_description(self):
        if self.intro:
            return self.intro[:200] + "..."
        elif self.description:
        # Use Django's strip_tags to remove HTML
            clean_content = strip_tags(self.description)
            return clean_content[:200] + "..."
        else:
            return "No content available"
    
    @property
    def reading_time(self):
        full_text = f"{self.intro or ''} {self.important or ''} {self.recommendation or ''} {self.conclusion or ''} {self.description}"
        text = strip_tags(full_text)
        words = text.split()
        count = len(words)
        
        minutes = math.ceil(count / 200)
        return minutes
        
    def __str__(self):
        return self.title


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile = models.ImageField(
        upload_to=user_profile_path,
        default="user_pics/default.jpg",
        blank=True,
        null=True)
    bio = models.CharField(max_length=250, blank=True, null=True)
    

    def __str__(self):
        return f"{self.user.username}'s Profile"
