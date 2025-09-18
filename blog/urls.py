from django.urls import path
from . import views

urlpatterns = [
    path("profile/", views.profile_view, name="profile"),
    path('signinorup/', views.signin_or_up, name='signinorup'),
    path('login/', views.login_view, name="login"),
    path("register/", views.register, name="register"),
    path("postlist/", views.postlist, name="postlist"),
    path('postdetail/<int:pk>/', views.postDetail, name='postdetail'),
    path('create-post/', views.create_post_view, name="create_post"),
    path("editpost/<int:pk>/",views.edit_post, name="edit_post"),
    path("delete-post/<int:pk>/",views.delete_post, name="delete_post"),
    path('password-reset/', views.password_reset_request, name='password_reset'),
    path('reset-password/<uidb64>/<token>/', views.password_reset_confirm, name='password_reset_confirm'),
    path('editprofile', views.edit_profile, name="edit_profile"),
    path('test/', views.test, name='test'),
    path('logout/', views.logout_view, name="logout"),
]