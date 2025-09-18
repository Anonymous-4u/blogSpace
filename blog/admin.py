from django.contrib import admin
from blog.models import Posts, Profile

# Register your models here.

# @admin.register(Posts) same register
class PostsAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "posted_at", "created_at", "updated_at")
    readonly_fields = ("posted_at", "created_at", "updated_at")
    
admin.site.register(Posts, PostsAdmin)
admin.site.register(Profile)
