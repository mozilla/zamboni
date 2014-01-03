from socket import error

from django.core.mail.backends.console import EmailBackend

email_count = 0


class BuggyEmailBackend(EmailBackend):
    def send_messages(self, email_messages):
        """Maybe send the email, maybe error."""
        global email_count
        email_count += 1
        if email_count % 2:
            super(BuggyEmailBackend, self).send_messages(email_messages)
        else:
            raise error('[Errno 110] Connection timed out')
