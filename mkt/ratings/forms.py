from django import forms

from constants.base import URL_PATTERNS
from reviews.forms import (ReviewForm as OldReviewForm,
                           ReviewReplyForm as OldReviewReplyForm)
from urllib2 import unquote
import re


class ReviewReplyForm(OldReviewReplyForm):
    body = forms.CharField(max_length=150,
                           widget=forms.Textarea(attrs={'rows': 2}))


class ReviewForm(OldReviewForm, ReviewReplyForm):
    def _post_clean(self):
        try:
            # unquote the body in case someone tries 'example%2ecom'
            data = unquote(self.cleaned_data['body'])
            if '<br>' in data:
                self.cleaned_data['body'] = re.sub('<br>', "\n", data)
            if URL_PATTERNS.search(data) is not None:
                self.cleaned_data['flag'] = True
                self.cleaned_data['editorreview'] = True
        except (KeyError, TypeError):
            pass
