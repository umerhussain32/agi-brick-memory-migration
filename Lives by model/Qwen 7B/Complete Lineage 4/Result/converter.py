def convert(notes):
    converted_notes = []
    for note in notes:
        converted_note = {
            "source_id": note["id"],
            "rule": note["rule"],
            "evidence": note["evidence"],
            "evidence_quote": note["evidence_quote"]
        }
        converted_notes.append(converted_note)
    return converted_notes
