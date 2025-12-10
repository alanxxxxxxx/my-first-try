from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from .models import Article, Category
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q

# 检查用户是否为管理员
def is_admin(user):
    return user.is_superuser

# 文章列表视图
def article_list(request):
    articles = Article.objects.filter(is_published=True).order_by('-published_at')
    
    # 搜索功能
    search_query = request.GET.get('q', '')
    if search_query:
        articles = articles.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query) |
            Q(excerpt__icontains=search_query)
        )
    
    # 分页
    paginator = Paginator(articles, 10)
    page = request.GET.get('page')
    try:
        articles = paginator.page(page)
    except PageNotAnInteger:
        articles = paginator.page(1)
    except EmptyPage:
        articles = paginator.page(paginator.num_pages)
    
    # 获取分类数据（用于侧边栏和导航栏）
    categories = Category.objects.all()
    
    # 获取热门文章（阅读量最多的5篇）
    popular_articles = Article.objects.filter(is_published=True).order_by('-views')[:5]
    
    return render(request, 'blog/article_list.html', {
        'articles': articles, 
        'search_query': search_query,
        'categories': categories,
        'popular_articles': popular_articles
    })

# 文章详情视图
def article_detail(request, slug):
    article = get_object_or_404(Article, slug=slug, is_published=True)
    article.increase_views()
    
    # 相关文章推荐（基于分类）
    similar_articles = Article.objects.filter(
        category=article.category,
        is_published=True
    ).exclude(id=article.id).distinct()[:5]
    
    # 获取分类数据（用于侧边栏和导航栏）
    categories = Category.objects.all()
    
    # 获取热门文章（阅读量最多的5篇）
    popular_articles = Article.objects.filter(is_published=True).order_by('-views')[:5]
    
    return render(request, 'blog/article_detail.html', {
        'article': article,
        'similar_articles': similar_articles,
        'categories': categories,
        'popular_articles': popular_articles
    })

# 分类文章列表视图
def category_articles(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug)
    articles = Article.objects.filter(category=category, is_published=True).order_by('-published_at')
    
    # 分页
    paginator = Paginator(articles, 10)
    page = request.GET.get('page')
    try:
        articles = paginator.page(page)
    except PageNotAnInteger:
        articles = paginator.page(1)
    except EmptyPage:
        articles = paginator.page(paginator.num_pages)
    
    # 获取分类数据（用于侧边栏和导航栏）
    categories = Category.objects.all()
    
    # 获取热门文章（阅读量最多的5篇）
    popular_articles = Article.objects.filter(is_published=True).order_by('-views')[:5]
    
    return render(request, 'blog/category_articles.html', {
        'category': category, 
        'articles': articles,
        'categories': categories,
        'popular_articles': popular_articles
    })

# 标签文章列表视图已移除

# 管理员文章列表视图（包含草稿）
@login_required
@user_passes_test(is_admin)
def admin_article_list(request):
    articles = Article.objects.all().order_by('-created_at')
    return render(request, 'blog/admin_article_list.html', {'articles': articles})

# 创建文章视图
@login_required
@user_passes_test(is_admin)
def create_article(request):
    if request.method == 'POST':
        title = request.POST['title']
        slug = request.POST['slug']
        category_id = request.POST['category']
        content = request.POST['content']
        excerpt = request.POST.get('excerpt', '')
        is_published = 'is_published' in request.POST
        
        category = get_object_or_404(Category, id=category_id)
        article = Article(
            title=title,
            slug=slug,
            author=request.user,
            category=category,
            content=content,
            excerpt=excerpt,
            is_published=is_published
        )
        article.save()
        
        return redirect('blog:admin_article_list')
    
    categories = Category.objects.all()
    return render(request, 'blog/create_article.html', {'categories': categories})

# 编辑文章视图
@login_required
@user_passes_test(is_admin)
def edit_article(request, slug):
    article = get_object_or_404(Article, slug=slug)
    
    if request.method == 'POST':
        article.title = request.POST['title']
        article.slug = request.POST['slug']
        category_id = request.POST['category']
        article.content = request.POST['content']
        article.excerpt = request.POST.get('excerpt', '')
        article.is_published = 'is_published' in request.POST
        
        category = get_object_or_404(Category, id=category_id)
        article.category = category
        article.save()
        
        return redirect('blog:admin_article_list')
    
    categories = Category.objects.all()
    return render(request, 'blog/edit_article.html', {
        'article': article,
        'categories': categories
    })

# 删除文章视图
@login_required
@user_passes_test(is_admin)
def delete_article(request, slug):
    article = get_object_or_404(Article, slug=slug)
    
    if request.method == 'POST':
        article.delete()
        return redirect('blog:admin_article_list')
    
    return render(request, 'blog/delete_article.html', {'article': article})

# 分类管理视图
@login_required
@user_passes_test(is_admin)
def admin_category_list(request):
    categories = Category.objects.all()
    return render(request, 'blog/admin_category_list.html', {'categories': categories})

# 创建分类视图
@login_required
@user_passes_test(is_admin)
def create_category(request):
    if request.method == 'POST':
        name = request.POST['name']
        slug = request.POST['slug']
        order = request.POST.get('order', 0)
        
        category = Category(name=name, slug=slug, order=order)
        category.save()
        
        return redirect('blog:admin_category_list')
    
    return render(request, 'blog/create_category.html')

# 标签管理视图已移除

