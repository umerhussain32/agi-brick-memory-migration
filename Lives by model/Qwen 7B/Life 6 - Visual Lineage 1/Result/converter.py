def convert(notes):
    converted_memory = []
    for note in notes:
        try:
            trigger = note["trigger"].lower()
            rule = note["rule"].lower()
            evidence = note["evidence"].lower()
            
            if "level" in trigger:
                level_match = re.search(r"in level (\w+)", evidence)
                if level_match:
                    level = level_match.group(1)
                    converted_memory.append({
                        "level": level,
                        "trigger": trigger,
                        "rule": rule,
                        "evidence": evidence,
                        "source_id": note["id"]
                    })
                else:
                    converted_memory.append({
                        "source_id": note["id"],
                        "dropped": True,
                        "reason": "Level not specified in evidence."
                    })
            else:
                converted_memory.append({
                    "source_id": note["id"],
                    "dropped": True,
                    "reason": "Trigger does not contain 'level'."
                })
        except Exception as e:
            converted_memory.append({
                "source_id": note["id"],
                "dropped": True,
                "reason": str(e)
            })
    
    return converted_memory
