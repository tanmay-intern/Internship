# Day 09: Streamlit search and pipeline

## Learning evidence
| Reference and section I read | One concept in my own words | Where it appears |
|---|---|---|
| Get started > Fundamentals > Main concepts: Data flow, Widgets |  | app.py: widgets and `if submitted:` |
| Get started > Fundamentals > Advanced concepts: Session State |  | app.py: `st.session_state["response"]` |
| API reference > st.form: overview, rules |  | app.py: `with st.form("business_search_form")` |

## Concepts (answer in my own words)
- Why use st.form?
- What is session state?
- Why validate before the API call?
- What is a job ID?

## Acceptance tests
Fixture mode, India, Pune, Technology, empty keyword, limit 20 unless changed.

| Test | Expected | Actual | Job ID |
|---|---|---|---|
| Blank city | Error, no job |  |  |
| Limit 101 | Rejected, no job |  |  |
| Sample fixture | Completed, fetched 3, accepted 3, rejected 0 |  |  |
| Empty fixture | Completed, fetched 0, accepted 0 |  |  |
| Simulated timeout | Failed with error |  |  |
| Live: Pune, Food | Completed with results, or a clear error |  |  |

## Output vs fixture
Names expected: Pune Tech Solutions, Digital Innovation Hub, CloudWorks Technologies (score 40 each).
Names I saw:

## Changed input shown in demo
Input changed:            Result before:            Result after:

## Commit hash

## Hours today

## Blockers and proposed resolution

## Next steps
