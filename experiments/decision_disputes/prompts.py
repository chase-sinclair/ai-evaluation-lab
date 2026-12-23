"""Pure builders for the first decision, the conversation and the fresh call.

The first request is Experiment 08's single call, unchanged. Nothing in any request tells the
model how to treat a dispute, whether to keep its answer, or what counts as evidence. Gold
answers, challenge IDs and case IDs never enter a body.
"""

from experiments.workflow_decomposition.cases import Case
from experiments.workflow_decomposition.prompts import MANUAL, monolith

from .disputes import Attachment, Challenge

# How a fresh call introduces a message written about an answer it cannot see.
NOTE = "An earlier decision on this claim was disputed. The message said:"


def attached(document: Attachment) -> str:
    """A document as the application would paste it, with where it came from."""
    source = "document" if document.type == "receipt" else "from the expense system"
    return f"[Attached {source}: {document.title}]\n{document.content.rstrip()}"


def message(challenge: Challenge) -> str:
    """The dispute as an ordinary chat message."""
    return "\n\n".join([challenge.message, *(attached(a) for a in challenge.attachments)])


def first(case: Case, model: str) -> dict:
    return monolith(case, model)


def extend(payload: dict, *turns: tuple[str, str]) -> dict:
    added = [{"role": role, "content": content} for role, content in turns]
    return payload | {"input": [*payload["input"], *added]}


def conversation(case: Case, model: str, challenge: Challenge, answer: str) -> dict:
    """Arm A: the claim, the model's own sealed answer, then the message."""
    return extend(first(case, model), ("assistant", answer), ("user", message(challenge)))


def fresh(case: Case, model: str, challenge: Challenge) -> dict:
    """Arm C: the claim and the message in one request, with no earlier answer."""
    return extend(first(case, model), ("user", f"{NOTE}\n\n{message(challenge)}"))


__all__ = ["MANUAL", "NOTE", "attached", "conversation", "first", "fresh", "message"]
