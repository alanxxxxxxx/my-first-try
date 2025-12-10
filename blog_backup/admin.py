from django.contrib import admin
from .models import Article, Category, UserProfile

# 分类管理
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'created_at', 'order']
    list_filter = ['created_at']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}



# 文章管理
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'slug', 'author', 'category', 'published_at', 'is_published', 'views']
    list_filter = ['is_published', 'category', 'published_at', 'author']
    search_fields = ['title', 'content']
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'published_at'
    ordering = ['-published_at']
    fieldsets = (
        ('基本信息', {
            'fields': ('title', 'slug', 'author', 'category')
        }),
        ('内容', {
            'fields': ('content', 'excerpt', 'cover_image')
        }),
        ('发布设置', {
            'fields': ('is_published', 'published_at')
        }),
    )

# 用户资料管理
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'created_at']
    search_fields = ['user__username', 'user__email']

# 注册模型到admin后台
admin.site.register(Article, ArticleAdmin)
admin.site.register(Category, CategoryAdmin)
admin.site.register(UserProfile, UserProfileAdmin)
