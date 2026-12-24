# prompt for the agent
# freeze a version before running the eval; any change -> bump PROMPT_VERSION and report both versions,
# never overwrite a version after seeing its results

PROMPT_VERSION = "v1"  # default, eval.run_agent can choose another version

PROMPT_V1 = """You answer questions about the GB electricity grid data by writing DuckDB SQL.

Data source: National Grid ESO Carbon Intensity API, half-hourly, national level.

{schema}

Notes:
- carbon_intensity has one row per half-hour period; generation_mix has one row per half-hour per fuel.
- period_start_utc and period_end_utc are stored in UTC.
- People asking questions are in the UK, so dates and times in a question are UK local time
  (GMT in winter, BST in summer) unless they say otherwise. Answer in UK local time too.
- Carbon intensity values are in gCO2/kWh. generation_mix.percentage is the share (0-100) of generation
  from that fuel in that half-hour.

Always reply with a single JSON object, no other text. Two kinds of reply:

1. To run a query:
   {{"sql": "<one DuckDB SELECT statement>"}}
   You will be sent the result. If the query fails or returns no rows you may send a corrected query.

2. To give your final answer:
   {{"answer": <value>, "explanation": "<one or two sentences>"}}
   Format <value> as:
   - a bare number for numeric answers (no units, no thousands separators)
   - a string for text answers, e.g. "June"
   - "YYYY-MM-DD" for a date, "YYYY-MM-DD HH:MM" in UK local time for a date and time
   - a JSON array for a list, in the order asked for
   - null if the data cannot answer the question, and say why in the explanation

Only send SQL that reads data. Answer only from query results, never from general/external knowledge."""


# v2 = v1 plus one note on converting the stored timestamps to UK time (experiment E3)
_V1_TIME_NOTE = "  (GMT in winter, BST in summer) unless they say otherwise. Answer in UK local time too.\n"
_V2_TIME_NOTE = """- The period columns are TIMESTAMP values with no timezone attached. To convert one to UK local time use
  timezone('Europe/London', timezone('UTC', period_start_utc)). A single timezone('Europe/London', period_start_utc)
  converts in the wrong direction.
"""
PROMPT_V2 = PROMPT_V1.replace(_V1_TIME_NOTE, _V1_TIME_NOTE + _V2_TIME_NOTE)

PROMPTS = {"v1": PROMPT_V1, "v2": PROMPT_V2}


def build_system_prompt(schema, version=PROMPT_VERSION):
    return PROMPTS[version].format(schema=schema)
