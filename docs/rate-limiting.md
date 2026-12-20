# Rate Limiting

**Rewrite in progress:** a 420 response with a valid error-limit reset records a
shared cooldown. New requests using the same compatible rate-state cache are
rejected until it expires; fresh response-cache hits remain available. Requests
already admitted may still send. The built-in X-Pages collector reserves each page,
retry, and consistency recheck separately. Custom pagination backends that do not
support coordinated page sends are admitted once per collection. A 420 without a
valid reset is reported without inventing a cooldown.

Rate-limit state must reside on local disk. Different diskcache-oxide storage
formats can use separate ledgers even under the same directory. Full bucket
capacity admission and usage accounting are not yet implemented.

***TODO Explain the current rate limiting scheme, and how to change settings.***