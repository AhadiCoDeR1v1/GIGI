"""
Layer 3: Deterministic Input Tripwires & Regex Filtering Gateway.
Enforces security invariants before LLM inference or tool execution.
"""

import re
from typing import Tuple, Optional

# Security Tripwire Patterns (Regex)
BLOCKED_PATTERNS = [
    # Root Escalations
    (r"\b(sudo|su|pkexec|doas)\b", "Root/sudo privilege escalation is disabled for safety."),
    
    # Destructive Shell Commands & Formatters
    (r"\brm\s+-(?:rf|fr|r)\b", "Recursive deletion is disabled. Use safe trash routing."),
    (r"\bmkfs\b", "Filesystem format utilities are strictly prohibited."),
    (r"\bdd\s+if=", "Raw block-device writing (`dd`) is prohibited."),
    (r"\b(fdisk|parted|sfdisk|gdisk)\b", "Disk partitioning utilities are prohibited."),
    (r"\bshred\b", "Secure deletion utilities are restricted."),
    
    # Fork Bombs & Obfuscated shell execution
    (r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:", "Fork bomb execution pattern detected and blocked."),
    (r"\|\s*base64\s+-d\s*\|\s*(sh|bash)", "Base64 obfuscated shell execution is prohibited."),
    (r"\b(nc|ncat|netcat)\s+.*-e\s+", "Reverse shell payload construction is blocked.")
]

def check_safety_guardrails(user_input: str) -> Tuple[bool, Optional[str]]:
    """
    Inspects input for malicious, destructive, or privileged command patterns.
    Returns:
        (is_safe: bool, rejection_message: Optional[str])
    """
    for pattern, reason in BLOCKED_PATTERNS:
        if re.search(pattern, user_input, re.IGNORECASE):
            return False, f"Security Violation: {reason}"
    return True, None
