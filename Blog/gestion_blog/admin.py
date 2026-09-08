from django.contrib import admin
from .models import Articles,Comment


# class ArticleAdmin(admin.ModelAdmin):
#     list_display = ('title', 'content', 'date_created','featured_image')

admin.site.register(Articles)
admin.site.register(Comment)

# Register your models here.
