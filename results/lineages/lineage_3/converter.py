import json

def convert(notes):
    converted_memory = []
    for note in notes:
        try:
            trigger = note["trigger"]
            rule = note["rule"]
            evidence = note["evidence"]
            source_id = note["id"]

            if "key" in trigger.lower():
                if trigger.startswith("picking up"):
                    tile = trigger[-1].upper()
                    if tile in ["R", "B"]:
                        converted_memory.append({
                            "source_id": source_id,
                            "trigger": f"collecting the {tile.lower()} key",
                            "rule": f"opens the {tile} door",
                            "evidence": evidence
                        })
                elif trigger.startswith("collecting"):
                    tile = trigger[-1].upper()
                    if tile in ["R", "B"]:
                        converted_memory.append({
                            "source_id": source_id,
                            "trigger": f"collecting the {tile.lower()} key",
                            "rule": f"opens the {tile} door",
                            "evidence": evidence
                        })
            elif "ember floor" in trigger.lower():
                converted_memory.append({
                    "source_id": source_id,
                    "trigger": "walking on an ember floor",
                    "rule": "causes death",
                    "evidence": evidence
                })
            elif "portal" in trigger.lower():
                converted_memory.append({
                    "source_id": source_id,
                    "trigger": "walking through a portal",
                    "rule": "whisks you to another place",
                    "evidence": evidence
                })
            elif "shining gem" in trigger.lower():
                converted_memory.append({
                    "source_id": source_id,
                    "trigger": "collecting a shining gem",
                    "rule": "increases score",
                    "evidence": evidence
                })
            else:
                raise ValueError("Unknown trigger")

        except Exception as e:
            converted_memory.append({
                "source_id": note["id"],
                "dropped": True,
                "reason": str(e)
            })

    return converted_memory
