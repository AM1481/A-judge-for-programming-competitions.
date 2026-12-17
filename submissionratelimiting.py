
import time
from collections import defaultdict, deque
from threading import Lock


class SubmissionRateLimiter:
    def __init__(self, max_submissions=5, time_window=60):
        self.max_submissions = max_submissions
        self.time_window = time_window
        self.submissions = defaultdict(deque)
        self.lock = Lock()

    def allow_submission(self, user_id):
        current_time = time.monotonic()

        with self.lock:
            user_submissions = self.submissions[user_id]

            while (user_submissions and
                   current_time - user_submissions[0] >= self.time_window):
                user_submissions.popleft()

            if len(user_submissions) >= self.max_submissions:
                return False

            user_submissions.append(current_time)
            return True


if __name__ == "__main__":
    limiter = SubmissionRateLimiter(5, 60)
    user_id = "user123"

    for i in range(7):
        if limiter.allow_submission(user_id):
            print(f"Submission {i + 1}: Accepted")
        else:
            print(f"Submission {i + 1}: Rejected - Rate limit exceeded")
