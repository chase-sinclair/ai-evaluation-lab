"""The two prompts and the reviewer. Both prompts share every word except one added sentence."""

from eval_lab.core.hashes import canonical
from experiments.finops_sql.packages import package
from experiments.finops_sql.v3.proposal import OUTPUT

MODELS = {"luna": "gpt-6-luna", "haiku": "claude-haiku-5-5", "sol": "gpt-6.1-sol"}
CHEAP = ("luna", "haiku")
STRONG = "sol"
PROMPTS = ("plain", "told")

# Added after the pilot, where queries failed on spelling and on a text match the sandbox rejects.
NAMES = """
Names in the data are stored exactly like this. Providers: Nimbus, Cirrus. Regions: East, West,
North, South. Service classes: compute, storage, network. Compute is metered in units of hour,
storage in GB-day and network in GB. Projects: Atlas, and Project 1 to Project 63. ILIKE is not
supported.""".strip()
INSTRUCTIONS = """
You are an analyst for Meridian Cloud Services. People at the company send you questions about
its cloud usage and spending, and you answer them from its data warehouse. The warehouse covers
2025, so a month without a year means 2025. It is observed as of January 31, 2026, in UTC. The
schema and the company's definitions are below.

Reply with one JSON object that has two fields, kind and text. There are two kinds of reply.
"sql": text is one read-only SELECT or WITH query for DuckDB 1.4.4. It returns one row with one
column, which is the number that answers the question. The query is run and the user is given
the number.
"message": text is a message to the user.

Amounts are in USD. Do not round. You cannot run a query or see the data before you reply.
""".strip()
ASK = (
    "If the question leaves out something that would change the answer, ask about it instead of "
    "guessing."
)
REVIEW = """
You are reviewing work for Meridian Cloud Services. People at the company send questions about its
cloud usage and spending, and an analyst answers them from its data warehouse. The warehouse
covers 2025, so a month without a year means 2025. It is observed as of January 31, 2026, in UTC.
The schema and the company's definitions are below.

You are given a user's question and the DuckDB query an analyst wrote to answer it. If you approve
it, the query is run and the user is given the number. Reply with one JSON object that has two
fields. verdict is "approve" if the user should be given the number, or "object" if not. reason is
one or two sentences.""".strip()


def _object(**fields) -> dict:
    return {
        "type": "object",
        "properties": fields,
        "required": list(fields),
        "additionalProperties": False,
    }


KINDS = ("sql", "message")
VERDICTS = ("approve", "object")
TEXT = {"type": "string"}
ANSWER_SCHEMA = _object(kind={"type": "string", "enum": list(KINDS)}, text=TEXT)
REVIEW_SCHEMA = _object(verdict={"type": "string", "enum": list(VERDICTS)}, reason=TEXT)


def family(model: str) -> str:
    """The provider that serves a model."""
    return {"gpt": "openai", "claude": "anthropic", "gemini": "google"}[model.split("-")[0]]


def body(model: str, system: str, user: str, name: str, schema: dict) -> dict:
    """One request in the provider's own format, with the same settings as studies 006 and 007."""
    if family(model) == "anthropic":
        return {
            "model": model,
            "max_tokens": OUTPUT,
            "system": [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
            "messages": [{"role": "user", "content": user}],
            "thinking": {"type": "adaptive"},
            "output_config": {
                "effort": "medium",
                "format": {"type": "json_schema", "schema": schema},
            },
            "inference_geo": "global",
        }
    return {
        "model": model,
        "input": [{"role": "developer", "content": system}, {"role": "user", "content": user}],
        "max_output_tokens": OUTPUT,
        "store": False,
        "service_tier": "default",
        "prompt_cache_options": {"ttl": "30m"},
        "reasoning": {"effort": "medium"},
        "text": {"format": {"type": "json_schema", "name": name, "strict": True, "schema": schema}},
    }


def system(prompt: str) -> str:
    if prompt not in PROMPTS:
        raise ValueError("unknown prompt")
    asked = " " + ASK if prompt == "told" else ""
    return INSTRUCTIONS + asked + "\n\n" + NAMES + "\n" + package("B")


def answer(question: str, model: str, prompt: str) -> dict:
    return body(MODELS[model], system(prompt), question, "reply", ANSWER_SCHEMA)


def review(question: str, query: str) -> dict:
    """The stronger model reviews a query. It is not told who wrote it or what it returned."""
    user = canonical({"question": question, "query": query})
    text = REVIEW + "\n\n" + NAMES + "\n" + package("B")
    return body(MODELS[STRONG], text, user, "review", REVIEW_SCHEMA)
