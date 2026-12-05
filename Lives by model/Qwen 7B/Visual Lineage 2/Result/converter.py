def convert(notes):
    converted_memory = []
    for note in notes:
        source_id = note["id"]
        if "trigger" in note and "rule" in note:
            converted_memory.append({
                "source_id": source_id,
                "trigger": note["trigger"],
                "rule": note["rule"],
                "evidence": note["evidence"]
            })
        else:
            converted_memory.append({
                "source_id": source_id,
                "dropped": True,
                "reason": "Missing 'trigger' or 'rule'"
            })
    return converted_memory
