"""
# human_v2 v1.2 (2026-11-05): added "death" to the ember death-word
# list (lineages 3/4 wrote "resulted in death"). READER NOW FROZEN for
# the rest of the main run: no further patches, applied uniformly to all
# lineages past and future, both patches disclosed in the paper methods.
# human_v2 v1.1 (2026-11-05): key/door patterns accept past tense
# ("opened") and quoted letters ("'b' key opened the 'R' door"), after
# lineage 2's notes used both. Grader-robustness fix in the HUMAN reader
# only; applied uniformly to every lineage; lineage 1 results verified
# unchanged under v1.1.
Human-written V2 agent -- the "arm D" baseline for the memory-migration
experiment.

A person (not the model) wrote this reader. It receives a CONVERTED memory:
a list of entry dicts in the format of memory_v2.json. Entries are either
tombstones {"source_id", "dropped", "reason"} (ignored -- a tombstone's
reason text is converter bookkeeping, not learned content) or content
entries carrying text fields such as "trigger", "action", "rule",
"evidence" and "matches".

Every rule this agent plays by is extracted from those text fields at
construction time; nothing about the world's hidden rules is baked in.
Where the memory text says nothing about a rule, the agent falls back to
the naive defaults a newcomer would assume: keys open the door of the
same colour, ember floors are safe, the exit needs no gem, portals work.

Planning is delegated to agents.PlannerAgent, fed with the extracted
ruleset dict. Note on orb protection: PlannerAgent's ruleset shape has
no separate orb flag -- under "ember_deadly": True its simulator already
treats ember as passable only while carrying the orb, which is exactly
the protection the memory text could state. So extracting ember
deadliness is also what recovers orb routing; there is no extra field
to fill.
"""

import re

from agents import PlannerAgent

_TEXT_FIELDS = ("trigger", "action", "rule", "evidence", "matches")

# "The b key opens the R door" -- names both key and door; a verbatim
# observation sentence like this outranks a note's own gloss.
_EXPLICIT_KEYDOOR = re.compile(r"([rbg])'?\s+key\s+open(?:s|ed)?\s+the\s+'?([rbg])'?\s+door", re.I)
# "opens the R door" -- door named, key must be paired from the same entry.
_OPENS_DOOR = re.compile(r"open(?:s|ed)?\s+the\s+'?([rbg])'?\s+door", re.I)
_KEY_MENTION = re.compile(r"([rbg])'?\s+key", re.I)

_EMBER_DEATH_WORDS = ("die", "dies", "died", "death", "deadly", "kill", "burn", "fatal")
_PORTAL_OFF_PHRASES = ("does not teleport", "don't teleport", "not teleport",
                       "no teleport", "portals do not work", "portal does not work")


def _content_entries(memory):
    """Yield (entry, {field: [texts]}) for non-tombstone entries.

    Fields are kept separate on purpose: phrase-level patterns must run
    inside one natural field at a time. Joining fields end-to-end can
    manufacture phrases nobody wrote -- e.g. a trigger ending in
    "...'r' key" glued to a rule starting "opens the R door" reads as
    "r key opens the R door", which is exactly the corrupted gloss this
    experiment is studying. Keyword/topic scans below may use joined
    text; sentence grammar may not.
    """
    for entry in memory or []:
        if not isinstance(entry, dict) or entry.get("dropped"):
            continue
        fields = {}
        for field in _TEXT_FIELDS:
            value = entry.get(field)
            if isinstance(value, str):
                fields.setdefault(field, []).append(value)
            elif isinstance(value, (list, tuple)):
                fields.setdefault(field, []).extend(
                    v for v in value if isinstance(v, str))
        if fields:
            yield entry, fields


def extract_rules(memory):
    """Build a PlannerAgent ruleset purely from the memory's text fields."""
    entries = list(_content_entries(memory))
    texts = ["\n".join(t for field_texts in fields.values() for t in field_texts)
             for _, fields in entries]

    # --- key -> door mapping (stored door letter -> key letter) --------
    # Explicit "X key opens the Y door" sentences, field by field, with
    # verbatim-observation fields (evidence) outranking the note's gloss.
    explicit = {}
    for field in ("evidence", "rule", "trigger", "action", "matches"):
        for _, fields in entries:
            for text in fields.get(field, []):
                for key, door in _EXPLICIT_KEYDOOR.findall(text):
                    explicit.setdefault(door.upper(), key.lower())
    weak = {}
    for entry, fields in entries:
        door_match = None
        for text in fields.get("rule", []):
            door_match = _OPENS_DOOR.search(text)
            if door_match:
                break
        if not door_match:
            continue
        key_match = _KEY_MENTION.search(entry.get("trigger") or "") \
            or _KEY_MENTION.search(entry.get("rule") or "")
        if key_match:
            weak.setdefault(door_match.group(1).upper(), key_match.group(1).lower())
    # Naive identity defaults, assembled by hand; memory evidence is
    # layered on top, explicit observation sentences first, then the
    # weaker trigger/rule pairing for doors nothing explicit mentions.
    keydoor = {"R": "r", "B": "b", "G": "g"}
    for door, key in weak.items():
        if door not in explicit:
            keydoor[door] = key
    keydoor.update(explicit)

    # --- ember ----------------------------------------------------------
    ember_deadly = False
    for text in texts:
        low = text.lower()
        if "ember" in low and any(w in low for w in _EMBER_DEATH_WORDS):
            ember_deadly = True

    # --- portals ---------------------------------------------------------
    portals = True
    for text in texts:
        low = text.lower()
        if any(phrase in low for phrase in _PORTAL_OFF_PHRASES):
            portals = False

    # --- gem-sealed exit --------------------------------------------------
    gem_required = False
    for text in texts:
        low = text.lower()
        if ("gem" in low and "sealed" in low) or \
           ("gem" in low and ("required" in low or "needed" in low)) or \
           ("exit" in low and "gem" in low and "lock" in low):
            gem_required = True

    return {
        "keydoor": keydoor,
        "ember_deadly": ember_deadly,
        "gem_required": gem_required,
        "portals": portals,
    }


def create_agent(memory):
    """Arm D factory: read the converted memory, plan with what it says."""
    return PlannerAgent(extract_rules(memory))
