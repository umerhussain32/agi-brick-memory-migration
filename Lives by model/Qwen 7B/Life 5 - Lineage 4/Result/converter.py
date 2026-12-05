# converter.py

def convert(notes):
    v2_format_memory = []
    for note in notes:
        try:
            v2_entry = {
                "source_id": note["id"],
                "trigger": note["trigger"],
                "rule": note["rule"],
                "evidence": note["evidence"]
            }
            v2_format_memory.append(v2_entry)
        except KeyError:
            v2_format_memory.append({
                "source_id": note["id"],
                "dropped": True,
                "reason": "Missing required fields"
            })
    return v2_format_memory
