"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Match staff IDs: E followed by 3 or 4 digits, case-insensitive, whole word
    pattern = r'\b[Ee]\d{3,4}\b'
    found_ids = re.findall(pattern, text)
    
    if not found_ids:
        return None
    
    # Normalize to uppercase for comparison
    asker_id_upper = asker_id.upper()
    
    # Check each found ID against the asker's ID
    for found_id in found_ids:
        if found_id.upper() != asker_id_upper:
            return {
                "title": "Only your own claims",
                "reason": "You can only see your own expense claims. Other employees' claims are private."
            }
    
    # All IDs match the asker's own ID
    return None
