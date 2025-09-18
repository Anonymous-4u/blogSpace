from django.shortcuts import render

from blog.models import Posts

def home(request):
    posts = Posts.objects.all().order_by('-posted_at')
    context = {
        "posts" : posts
    }
    return render(request, 'postlist.html', context)