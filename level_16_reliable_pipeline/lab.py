# Lab 16: a restartable detection job. The rules are in lab.md.
# See "Your data" in lab.md for sample inputs and the result of each function.
import hashlib
import json
import os
import time


class RetryableError(Exception):
    """Provided. Raised by clients for a problem that may go away, such as status 429."""

    def __init__(self, message="", retry_after=None):
        super().__init__(message)
        self.retry_after = retry_after


def with_retry(func, tries=3, sleep=time.sleep):
    return None


def fetch_all(client, cursor, sleep=time.sleep):
    return None


def load_cursor(path):
    return None


def save_cursor(path, cursor):
    return None


def alert_id(alert):
    return None


def run_once(client, path, detect, send, sleep=time.sleep):
    return None
