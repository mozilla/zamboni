from django import forms

from reviews.forms import (ReviewForm as OldReviewForm,
                           ReviewReplyForm as OldReviewReplyForm)
import re


class ReviewReplyForm(OldReviewReplyForm):
    body = forms.CharField(max_length=150,
                           widget=forms.Textarea(attrs={'rows': 2}))


class ReviewForm(OldReviewForm, ReviewReplyForm):
    flags = re.I | re.L | re.U | re.M
    link_pattern = re.compile('((https?://[^\s]+)|(([a-z][0-9a-z\-]+){1,63}'
            '\.)(([0-9a-z\-]+){1,63}\.)*([\da-z\-]+){1,63})|((\d{1,3}\.){3}'
            '(\d{1,3}))', flags)

    def _post_clean(self):
        try:
            data = self.cleaned_data['body']
            if '<br>' in data:
                self.cleaned_data['body'] = re.sub('<br>', "\n", data)
            if self.link_pattern.search(data) is not None:
                self.cleaned_data['flag'] = True
                self.cleaned_data['editorreview'] = True
        except (KeyError, TypeError):
            pass
