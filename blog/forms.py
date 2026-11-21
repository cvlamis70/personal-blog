from django import forms
from .models import CommentOnPost

# model form for creating a comment on a post
# gives you a required textarea for the comment content, enables the max character limit and adds whitespace stripping
class CommentForm(forms.ModelForm):
    class Meta:
        model = CommentOnPost
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'placeholder': 'Write a comment...'}),
        }