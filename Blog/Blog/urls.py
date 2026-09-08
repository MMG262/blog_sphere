"""
URL configuration for Blog project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.contrib.auth.views import LoginView,LogoutView
from gestion_blog.views import SignUpView, HomeUserView,CreateArticleView, \
PageUpdateOrDelete,UpdateArticleView,DeleteArticleView, CommentCreateView, UpdateUser, index
from gestion_blog.forms import LoginForm
from django.urls import path, reverse_lazy
from django.conf import settings
from django.conf.urls.static import static



urlpatterns = [
    path('',index),
    path('admin/', admin.site.urls),
    path('signup/', SignUpView.as_view(), name='signup'),
    path('login/', LoginView.as_view(template_name='gestion_blog/login.html', authentication_form=LoginForm), name='login'),
    path('homeUser/', HomeUserView.as_view(), name='homeUser'),
    path('deconnexion/', LogoutView.as_view(next_page=reverse_lazy('login')), name='deconnexion'),
    path('createarticle/', CreateArticleView.as_view(), name='createarticle'),
    path('pageUpdateOrDelete/', PageUpdateOrDelete.as_view(), name='pageUpdateOrDelete'),
    path('updateUser/<int:pk>/', UpdateUser.as_view(), name='updateUser'),
    path('update/<int:pk>/', UpdateArticleView.as_view(), name='update'),
    path('delete/<int:pk>/', DeleteArticleView.as_view(), name='delete'),
    path('comment/<int:article_id>/', CommentCreateView.as_view(), name='commentCreate'),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
