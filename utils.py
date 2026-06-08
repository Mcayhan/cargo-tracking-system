"""Utility helpers for the Cargo Tracking System."""

import random
import string


class IdGenerator:
    """Generates random alphanumeric unique Tracking IDs."""

    def __init__(self, length=8):
        self.length = length

    def generate_tracking_id(self):
        """Return a new tracking id."""
        alphabet = string.ascii_uppercase + string.digits
        result = ""
        index = 0
        while index < self.length:
            result = result + random.choice(alphabet)
            index = index + 1
        return result
