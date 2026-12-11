# Which titles `f1.json` leaves out

The API removes every title the member has played before it picks the 10 results.

- A title counts as played if the member has any viewing event for it, however short or unfinished.
- The play history is the viewing events export covering 17 August to 16 November 2026. Plays after that are not excluded.
- The response does not list the excluded titles, because the response contract allows no extra fields.
