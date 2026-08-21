from django import forms
from .models import Comment


class EmailPostForm(forms.Form):
    name = forms.CharField(max_length=25)
    email = forms.EmailField(required=False)
    to = forms.EmailField(required=True)
    comments = forms.CharField(
        required=False, #το κάνει προαιρετικό
        widget=forms.Textarea #αλλάζει το πώς εμφανίζεται.
    )

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['name', 'email', 'body']