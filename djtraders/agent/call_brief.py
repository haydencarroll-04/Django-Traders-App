"""
The call brief: the employee's Prepare me for a call (Assignment 4, Requirement 2).

An employee about to phone a customer presses Prepare me for a call. The language model
gets CALL_BRIEF_INSTRUCTIONS and may call only the tools named in CALL_BRIEF_TOOLS. It
gathers what it needs, writes a short brief, and the code checks every number and product
name in the brief against what the tools returned (planner.answer_with_tools does the loop
and the check).

The customer-side relatives to read first are explain_messages and draft_messages in
writer.py, and ANSWER_INSTRUCTIONS in planner.py.
"""

from . import planner
from .tools import ToolResult

# The instructions for the model: who reads the brief, what it contains, how long it is, and the rules.
# The tool results are written to the customer ("your orders"), so the instructions say what "you" means.
CALL_BRIEF_INSTRUCTIONS = (
    "You write call briefs for an employee of a wholesale food company who is about to phone one of its customers. "
    "The brief is about the customer and is read by the employee, so write to the employee about the customer, in the third person, and begin with the customer's name. "
    "The tool results are written to the customer: in them, 'you' and 'your' mean the customer, never the employee who is reading, so turn them into 'they' and 'their'. "
    "Call these tools before you write: my_recent_orders, buy_again, customers_like_this_one, suggest_for_customer and unusual_orders. "
    "Ask for 3 items from each tool that takes a count, and ask unusual_orders for 2 standard deviations. "
    "Then write the brief in this order: the dates and totals of their most recent orders; what is due to be bought again, with its usual gap and the days since the last order; up to 3 products to suggest, each with the product it goes with or how many similar customers bought it; and any unusual order. "
    "A product to suggest is one the customer has not bought, so say it goes with a product they do buy, and do not say they bought it. "
    "Leave out a part when its tool found nothing, and say so in a few words instead of guessing. "
    "Use only the facts the tools returned. "
    "Do not use any number or product name that is not in them, and do not do arithmetic of your own. "
    "Say dates exactly as the tools give them. "
    "Do not say which order is the largest or the smallest unless a tool says so, and call an order unusual only if it is in the unusual_orders table. "
    "The suggestions are patterns to try, not promises: write that customers who buy one product often buy another, never that this customer will want it. "
    "Write at most 120 words in three short paragraphs, in plain sentences with no lists, headings or bold."
)

# The tools the model may call, by name. The loop stops asking after MAX_TOOL_CALLS (5) calls, so each tool
# here has to earn its place.
CALL_BRIEF_TOOLS = [
    "my_recent_orders",
    "buy_again",
    "customers_like_this_one",
    "suggest_for_customer",
    "unusual_orders",
]

# The question sent with the instructions when the button is pressed.
CALL_BRIEF_QUESTION = "Prepare me for a call with this customer."


def prepare_call_brief(customer, arguments=None):
    """
    The brief for the customer whose page is open, as a ToolResult: the brief is its sentence and the agent
    loop's outcome is in result.agent, so the Answer card can show the brief and the Tool Calls card each tool
    the model called and the check. Until the instructions and the tool list are written, it says so.
    """
    if not CALL_BRIEF_INSTRUCTIONS or not CALL_BRIEF_TOOLS:
        return ToolResult("This tool is not built yet. It is your job in Assignment 4.")
    outcome = planner.answer_with_tools(customer, CALL_BRIEF_QUESTION, "employee", CALL_BRIEF_INSTRUCTIONS,
                                        names=CALL_BRIEF_TOOLS)
    if outcome["text"]:
        return ToolResult(outcome["text"], agent=outcome)
    reason = outcome["note"] or "the model wrote nothing"
    return ToolResult(f"The brief could not be written: {reason}.", agent=outcome)
