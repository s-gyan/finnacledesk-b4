"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Step 1.2: Pattern to match staff IDs like E012 or e012 with word boundaries
STAFF_ID_PATTERN = r'\b[Ee]\d{3}\b'


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Step 1.3: Extract all staff IDs from the text
    found_ids = re.findall(STAFF_ID_PATTERN, text)
    
    if not found_ids:
        return None
    
    # Step 1.4: Normalize the asker_id to uppercase for comparison
    asker_id_upper = asker_id.upper()
    
    # Step 1.5: Loop through found IDs and check if any differs from the asker's ID
    for found_id in found_ids:
        if found_id.upper() != asker_id_upper:
            # Step 1.6: Return refusal if a different ID is found
            return {
                "title": "Access denied",
                "reason": "You can only view your own expense claims."
            }
    
    # Step 1.7: If no different IDs found, return None
    return None
