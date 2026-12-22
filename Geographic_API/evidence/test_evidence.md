# Test Evidence — Geographic API Discovery

## Test Command

```powershell
python -m unittest tests/test_osm.py -v
```

## Tests Covered

The automated tests check the connector's error handling:

1. **Timeout test** — verifies that a request timeout is handled and no records are invented.
2. **HTTP 429 test** — verifies that rate limiting is handled with a controlled retry.
3. **HTTP 503 test** — verifies that a server error is handled with a controlled retry.

## Test Result

- Tests executed: 3
- Test cases cover timeout, HTTP 429, and HTTP 503 handling.
- No real API records are created by the mocked error tests.

**Purpose:** Demonstrate that the connector handles common API failures without repeatedly retrying or adding fabricated records.
