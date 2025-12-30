"""
Tracks the last time we replied to each user to prevent spam.
This file handles the cooldown/interval logic.
"""

import json
import os
from time import time
from typing import Dict

TRACKER_FILE = "last_reply_times.json"


class UserTracker:
    """Keeps track of when we last replied to each user."""
    
    def __init__(self, tracker_file: str = TRACKER_FILE):
        self.tracker_file = tracker_file
        self.last_reply_times: Dict[int, float] = {}
        self.load()
    
    def load(self):
        """Load the last reply times from file."""
        if os.path.exists(self.tracker_file):
            with open(self.tracker_file, "r") as f:
                data = json.load(f)
                # Convert string keys back to integers
                self.last_reply_times = {int(k): v for k, v in data.items()}
    
    def save(self):
        """Save the last reply times to file."""
        with open(self.tracker_file, "w") as f:
            json.dump(self.last_reply_times, f, indent=2)
    
    def should_reply(self, user_id: int, interval_seconds: int) -> bool:
        """
        Check if we should reply to this user based on the interval.
        
        Args:
            user_id: The Telegram user ID
            interval_seconds: Minimum seconds between replies
            
        Returns:
            True if enough time has passed, False otherwise
        """
        current_time = time()
        last_reply_time = self.last_reply_times.get(user_id, 0)
        
        # If last reply was more than interval_seconds ago, allow reply
        if current_time - last_reply_time >= interval_seconds:
            self.last_reply_times[user_id] = current_time
            self.save()
            return True
        
        return False
    
    def get_remaining_cooldown(self, user_id: int, interval_seconds: int) -> float:
        """
        Get how many seconds until the next reply is allowed.
        
        Returns:
            Remaining seconds, or 0 if ready to reply
        """
        current_time = time()
        last_reply_time = self.last_reply_times.get(user_id, 0)
        remaining = interval_seconds - (current_time - last_reply_time)
        return max(0, remaining)
