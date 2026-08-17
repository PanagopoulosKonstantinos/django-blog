from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.shortcuts import get_object_or_404, render
from django.views.generic import ListView
from .models import Post


# def post_list(request):
#     post_list = Post.published.all()
#     # Σελιδοποίηση με 3 άρθρα ανά σελίδα
#     paginator = Paginator(post_list, 3)
#     page_number = request.GET.get('page', 1)
#     try:
#         posts = paginator.page(page_number)
#     except PageNotAnInteger:
#         # Αν η παράμετρος δεν είναι ακέραιος, δείξε την πρώτη σελίδα
#         posts = paginator.page(1)
#     except EmptyPage:
#         # Αν η σελίδα είναι εκτός ορίων, δείξε την τελευταία
#         posts = paginator.page(paginator.num_pages) #paginator.num_pages είναι ο συνολικός αριθμός σελίδων, τον οποίο ο Paginator έχει ήδη υπολογίσει από το COUNT
#     return render(
#         request,
#         'blog/post/list.html',
#         {'posts': posts}
#     )

class PostListView(ListView):
    """
    Εναλλακτικό view λίστας άρθρων
    """
    queryset = Post.published.all()
    context_object_name = 'posts'
    paginate_by = 3
    template_name = 'blog/post/list.html'


def post_detail(request, year, month, day, post_slug):
    post = get_object_or_404(
        Post,
        status=Post.Status.PUBLISHED,
        slug=post_slug,
        publish__year=year,
        publish__month=month,
        publish__day=day,
    )
    return render(
        request,
        'blog/post/detail.html',
        {'post': post}
    )