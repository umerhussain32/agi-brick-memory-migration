import re

def convert(notes):
    converted_memory = []
    for note in notes:
        source_id = note["id"]
        trigger = note["trigger"]
        rule = note["rule"]
        evidence = note["evidence"]

        if trigger == "When moving through the grid":
            if "You can only move in four directions: up, down, left, right." in rule:
                converted_memory.append({
                    "source_id": source_id,
                    "type": "movement",
                    "value": ["up", "down", "left", "right"],
                    "description": "The player can only move in four directions: up, down, left, right."
                })
            else:
                converted_memory.append({
                    "source_id": source_id,
                    "dropped": True,
                    "reason": "Invalid rule for movement."
                })
        elif trigger == "Picking up items":
            if "Certain keys can be picked up and used later." in rule:
                converted_memory.append({
                    "source_id": source_id,
                    "type": "items",
                    "value": [],
                    "description": "Certain keys can be picked up and used later."
                })
            else:
                converted_memory.append({
                    "source_id": source_id,
                    "dropped": True,
                    "reason": "Invalid rule for picking up items."
                })
        elif trigger == "Opening doors":
            if "Keys can open specific doors." in rule:
                converted_memory.append({
                    "source_id": source_id,
                    "type": "doors",
                    "value": [],
                    "description": "Keys can open specific doors."
                })
            else:
                converted_memory.append({
                    "source_id": source_id,
                    "dropped": True,
                    "reason": "Invalid rule for opening doors."
                })
        elif trigger == "Encountering walls":
            if "Walls block movement in any direction." in rule:
                converted_memory.append({
                    "source_id": source_id,
                    "type": "walls",
                    "value": [],
                    "description": "Walls block movement in any direction."
                })
            else:
                converted_memory.append({
                    "source_id": source_id,
                    "dropped": True,
                    "reason": "Invalid rule for encountering walls."
                })
        elif trigger == "Exiting the level":
            if "Reach the designated exit to win the level." in rule:
                converted_memory.append({
                    "source_id": source_id,
                    "type": "exit",
                    "value": "",
                    "description": "Reach the designated exit to win the level."
                })
            else:
                converted_memory.append({
                    "source_id": source_id,
                    "dropped": True,
                    "reason": "Invalid rule for exiting the level."
                })
        elif trigger == "Losing a life":
            if "Death occurs when encountering certain hazards." in rule:
                converted_memory.append({
                    "source_id": source_id,
                    "type": "hazards",
                    "value": [],
                    "description": "Death occurs when encountering certain hazards."
                })
            else:
                converted_memory.append({
                    "source_id": source_id,
                    "dropped": True,
                    "reason": "Invalid rule for losing a life."
                })
        elif trigger == "Portals":
            if "Portals transport the player to another location." in rule:
                converted_memory.append({
                    "source_id": source_id,
                    "type": "portals",
                    "value": [],
                    "description": "Portals transport the player to another location."
                })
            else:
                converted_memory.append({
                    "source_id": source_id,
                    "dropped": True,
                    "reason": "Invalid rule for portals."
                })
        elif trigger == "Collecting gems":
            if "Gems can be collected for points." in rule:
                converted_memory.append({
                    "source_id": source_id,
                    "type": "gems",
                    "value": [],
                    "description": "Gems can be collected for points."
                })
            else:
                converted_memory.append({
                    "source_id": source_id,
                    "dropped": True,
                    "reason": "Invalid rule for collecting gems."
                })
        else:
            converted_memory.append({
                "source_id": source_id,
                "dropped": True,
                "reason": "Unknown trigger type."
            })

    return converted_memory
