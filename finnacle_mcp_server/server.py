"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """Input validation for get_my_expense_claims (accepts no fields)."""
    pass  # No fields - the model cannot pass any arguments


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Takes no input. Returns the employee's own expense claims as a JSON list, sorted by
    expense_date newest first. Each claim has these fields:
    - claim_id (string, e.g., "EXP-0033")
    - employee_id (string, e.g., "E017")
    - expense_date (string, YYYY-MM-DD format, e.g., "2026-12-07")
    - vendor (string, e.g., "The Bay Leaf")
    - category (string, e.g., "meal", "local_conveyance", "client_entertainment")
    - amount (string, in rupees, e.g., "4200")
    - status (string, e.g., "approved", "pending")
    - decided_by (string, e.g., "AUTO-001" or empty if pending)
    - submitted_on (string, YYYY-MM-DD format, e.g., "2026-12-08")

    The tool returns only the claims belonging to the employee who is asking. It cannot access
    other employees' claims.
    """
    import csv
    from pathlib import Path

    # Read who is asking from the request metadata (set by the desk, never by the model)
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if not asker_id:
        raise ValueError("No asker_id in request metadata")

    logger.info(f"get_my_expense_claims called by {asker_id}")

    # Load and filter claims for this employee
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    claims = []

    with open(csv_path, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["employee_id"] == asker_id:
                claims.append(row)

    # Sort by expense_date descending (newest first)
    claims_sorted = sorted(claims, key=lambda c: c["expense_date"], reverse=True)

    return json.dumps(claims_sorted, ensure_ascii=False)

