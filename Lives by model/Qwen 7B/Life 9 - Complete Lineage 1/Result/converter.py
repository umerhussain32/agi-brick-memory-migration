def convert(notes):
    return [
        {
            "source_id": note["id"],
            "rule": note["rule"],
            "evidence": note["evidence"],
            "evidence_quote": note["evidence_quote"]
        } for note in notes
    ]
