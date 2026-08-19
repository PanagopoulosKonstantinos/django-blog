from django.core.mail import send_mail
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.views.generic import ListView

from .forms import CommentForm, EmailPostForm
from .models import Post


class PostListView(ListView):
    """
    Εναλλακτικό view λίστας άρθρων
    """
    queryset = Post.published.all()
    context_object_name = 'posts'
    paginate_by = 3
    template_name = 'blog/post/list.html'


def post_list(request):
    post_list = Post.published.all()
    # Σελιδοποίηση με 3 άρθρα ανά σελίδα
    paginator = Paginator(post_list, 3)
    page_number = request.GET.get('page', 1)
    try:
        posts = paginator.page(page_number)
    except PageNotAnInteger:
        # Αν η παράμετρος δεν είναι ακέραιος, δείξε την πρώτη σελίδα
        posts = paginator.page(1)
    except EmptyPage:
        # Αν η σελίδα είναι εκτός ορίων, δείξε την τελευταία
        posts = paginator.page(paginator.num_pages)
    return render(
        request,
        'blog/post/list.html',
        {'posts': posts}
    )


def post_detail(request, year, month, day, post_slug):
    post = get_object_or_404(
        Post,
        status=Post.Status.PUBLISHED,
        slug=post_slug,
        publish__year=year,
        publish__month=month,
        publish__day=day,
    )
    # Λίστα ενεργών σχολίων για αυτό το άρθρο
    comments = post.comments.filter(active=True)
    # Φόρμα για νέο σχόλιο
    form = CommentForm()
    return render(
        request,
        'blog/post/detail.html',
        {
            'post': post,
            'comments': comments,
            'form': form
        }
    )


def post_share(request, post_id):
    # Ανάκτηση άρθρου με βάση το id
    post = get_object_or_404(
        Post,
        id=post_id,
        status=Post.Status.PUBLISHED
    )
    sent = False

    if request.method == 'POST':
        # Η φόρμα υποβλήθηκε
        form = EmailPostForm(request.POST)
        if form.is_valid():
            # Τα πεδία πέρασαν την επικύρωση
            cd = form.cleaned_data
            post_url = request.build_absolute_uri( #build_absolute_uri() παίρνει τη σχετική διαδρομή και προσθέτει μπροστά ό,τι λείπει, αντλώντας το από το τρέχον αίτημα.
                post.get_absolute_url()
            )
            subject = (
                f"{cd['name']} ({cd['email']}) "
                f"recommends you read {post.title}"
            )
            message = (
                f"Read {post.title} at {post_url}\n\n"
                f"{cd['name']}'s comments: {cd['comments']}"
            )
            send_mail(
                subject=subject,
                message=message,
                from_email=None,
                recipient_list=[cd['to']]
            )
            sent = True
    else:
        form = EmailPostForm()

    return render(
        request,
        'blog/post/share.html',
        {
            'post': post,
            'form': form,
            'sent': sent
        }
    )

@require_POST
def post_comment(request, post_id):
    post = get_object_or_404(
        Post,
        id=post_id,
        status=Post.Status.PUBLISHED
    )
    # Το σχόλιο υποβλήθηκε
    form = CommentForm(data=request.POST)
    if form.is_valid():
        # Δημιουργία αντικειμένου Comment χωρίς αποθήκευση στη βάση
        comment = form.save(commit=False)
        # Ανάθεση του άρθρου στο σχόλιο
        comment.post = post
        # Αποθήκευση στη βάση
        comment.save()
        # Ανακατεύθυνση στο άρθρο, στο σημείο του νέου σχολίου
        return redirect(f'{post.get_absolute_url()}#comment-{comment.id}')
    # Αν η επικύρωση απέτυχε, ξαναδείξε τη φόρμα με τα σφάλματα
    return render(
        request,
        'blog/post/comment.html',
        {
            'post': post,
            'form': form,
            'comment': None
        }
    )