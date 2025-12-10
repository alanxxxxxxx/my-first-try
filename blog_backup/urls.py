from django.urls import path
from . import views

app_name = 'blog'

urlpatterns = [
    # 前端视图
    path('', views.article_list, name='article_list'),
    path('article/<slug:slug>/', views.article_detail, name='article_detail'),
    path('category/<slug:category_slug>/', views.category_articles, name='category'),
    
    # 管理员视图
    path('admin/articles/', views.admin_article_list, name='admin_article_list'),
    path('admin/article/create/', views.create_article, name='create_article'),
    path('admin/article/<slug:slug>/edit/', views.edit_article, name='edit_article'),
    path('admin/article/<slug:slug>/delete/', views.delete_article, name='delete_article'),
    
    # 分类管理
    path('admin/categories/', views.admin_category_list, name='admin_category_list'),
    path('admin/category/create/', views.create_category, name='create_category'),
    

]
