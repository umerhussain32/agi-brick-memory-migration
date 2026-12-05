def convert(notes):
    converted_memory = []
    for note in notes:
        source_id = note["id"]
        try:
            trigger = note["trigger"].split(" ")[-1]
            action = trigger.replace("ing", "")
            if action not in ["up", "down", "left", "right"]:
                raise ValueError(f"Invalid action: {action}")
            rule = note["rule"]
            evidence = note["evidence"]
            pattern = re.compile(rf"{action} -> (.+)")
            matches = pattern.findall(evidence)
            if matches:
                converted_memory.append({
                    "source_id": source_id,
                    "trigger": trigger,
                    "action": action,
                    "rule": rule,
                    "evidence": evidence,
                    "matches": matches[0]
                })
            else:
                converted_memory.append({
                    "source_id": source_id,
                    "dropped": True,
                    "reason": f"No match found for action '{action}'"
                })
        except Exception as e:
            converted_memory.append({
                "source_id": source_id,
                "dropped": True,
                "reason": str(e)
            })
    return converted_memory
