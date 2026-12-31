# Lab 12: parse hostile logs into one schema. The rules are in lab.md.
# See "Your data" in lab.md for sample inputs and the result of each function.
import base64
import binascii
import re


def parse_sshd(line):
    """Return {"time", "host", "user", "src_ip", "port" (int), "method", "outcome"} or None.
    time is the text "Jan  5 10:00:01". method is "password" or "publickey"."""
    return None


def normalise(source, record):
    """Map a record from "okta", "aws" or "sshd" to the common schema."""
    return None


def decode_powershell(command):
    """Return the decoded text after -e / -enc / -EncodedCommand (or any shortening, or -ec).
    Return None when there is none, or when it is not valid Base64 of UTF-16LE text."""
    return None


def suspicious_command(command):
    """Return a sorted list of reasons."""
    return None
