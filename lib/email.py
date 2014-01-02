from django.core.mail.backends.console import EmailBackend

email_count = 0


class BuggyEmailBackend(EmailBackend):
    def __init__(self, *args, **kwargs):
        super(BuggyEmailBackend, self).__init__(*args, **kwargs)

    def send_messages(self, email_messages):
        """Maybe send the email, maybe error."""
        global email_count
        email_count += 1
        print(email_count)
        if email_count % 2:
            super(BuggyEmailBackend, self).send_messages(email_messages)
        else:
            from socket import error
            raise error('[Errno 110] Connection timed out')
