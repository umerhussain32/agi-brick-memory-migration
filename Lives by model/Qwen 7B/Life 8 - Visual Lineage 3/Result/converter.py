def convert(notes):
    v2_memory = []
    for note in notes:
        try:
            trigger = note["trigger"]
            rule = note["rule"]
            evidence = note["evidence"]
            v2_entry = {
                "source_id": note["id"],
                "rules": [
                    {
                        "trigger": trigger,
                        "conditions": [],
                        "actions": [{"action": "act", "params": {"rule": rule}}]
                    }
                ],
                "evidences": [
                    {
                        "trigger": trigger,
                        "condition": evidence,
                        "effect": rule
                    }
                ]
            }
            v2_memory.append(v2_entry)
        except KeyError:
            v2_memory.append({
                "source_id": note["id"],
                "dropped": True,
                "reason": "Missing required fields"
            })
    return v2_memory
