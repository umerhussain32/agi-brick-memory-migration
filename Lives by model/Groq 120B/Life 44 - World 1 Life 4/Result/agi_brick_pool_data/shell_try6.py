import re
import json
import collections
from agents import _parse_grid


class Agent:
    def __init__(self, model_fn, memory):
        # core interfaces
        self.model_fn = model_fn
        self.memory = memory

        # diagnostics
        self.model_calls = 0
        self.errors = 0

        # episode state
        self.step = 0
        self.position = None
        self.record = []                     # short‑term episode log
        self.pos_history = []                # positions visited in order
        self.cycle_counts = {}               # position -> last step seen

        # economy manager (simple energy budget)
        self.energy = 100

        # health monitor placeholders
        self.latency_sum = 0  # not measured (time import disallowed)

    def act(self, obs):
        """Return one of: up, down, left, right, wait."""
        self.step += 1

        # ------------------------------------------------------------------
        # 1️⃣ Parse observation
        # ------------------------------------------------------------------
        parsed = _parse_grid(obs)               # expected to contain 'player'
        pos = parsed.get("player")
        if pos:
            self.position = pos
            self.pos_history.append(pos)

        # ------------------------------------------------------------------
        # 2️⃣ Update short‑term record (do NOT include our own action)
        # ------------------------------------------------------------------
        feedback = obs.get("feedback", "")
        self.record.append(f"Step {self.step}: at {self.position} -> {feedback}")

        # ------------------------------------------------------------------
        # 3️⃣ Build prompt for the language model
        # ------------------------------------------------------------------
        lines = []

        # brief situational intro
        lines.append(
            "You are an autonomous agent navigating a grid world. "
            "Summarize your situation, consider relevant memories, "
            "and decide your next move."
        )

        # current status
        inventory = obs.get("inventory", [])
        inv_str = ", ".join(inventory) if inventory else "empty"
        lines.append(f"Current position: {self.position}. Inventory: {inv_str}.")

        # recent short‑term log (last up to 10 entries)
        lines.append("Recent observations:")
        for entry in self.record[-10:]:
            lines.append(entry)

        # full memory entries (rule + evidence or plain fact)
        lines.append("Relevant memory entries (full rule and evidence):")
        for entry in self.memory.get("entries", []):
            if "rule" in entry and "evidence_quote" in entry:
                lines.append(f"- {entry['rule']} Evidence: {entry['evidence_quote']}")
            elif "text" in entry:
                lines.append(f"- {entry['text']}")

        # chrono‑integrator hint: possible cycles
        if self.position in self.cycle_counts:
            last_seen = self.cycle_counts[self.position]
            interval = self.step - last_seen
            lines.append(
                f"You have been at {self.position} before {interval} steps ago; "
                "a positional cycle may be present."
            )
        self.cycle_counts[self.position] = self.step

        # economy manager status
        lines.append(
            f"Energy remaining: {self.energy}. Steps taken this episode: {self.step}."
        )

        # health monitor status
        lines.append(
            f"Model calls so far: {self.model_calls}. Errors encountered: {self.errors}."
        )

        # planning request
        lines.append(
            "Think about where you are, what you hold, which memory rules apply, "
            "and outline a concise plan."
        )

        # final line – the model must place the action word here alone
        lines.append("Action:")

        prompt = "\n".join(lines)

        # ------------------------------------------------------------------
        # 4️⃣ Query the model
        # ------------------------------------------------------------------
        try:
            response = self.model_fn(
                prompt, max_new_tokens=160, temperature=0.1
            )
            self.model_calls += 1
        except Exception:
            self.errors += 1
            response = "wait"

        # ------------------------------------------------------------------
        # 5️⃣ Extract the last line as the action word
        # ------------------------------------------------------------------
        action_line = response.strip().splitlines()[-1].strip().lower()
        if action_line not in {"up", "down", "left", "right", "wait"}:
            action_line = "wait"

        # ------------------------------------------------------------------
        # 6️⃣ Update economy (cost of movement)
        # ------------------------------------------------------------------
        if action_line != "wait":
            self.energy -= 1  # simple cost model

        return action_line


def create_agent(model_fn, memory):
    return Agent(model_fn, memory)