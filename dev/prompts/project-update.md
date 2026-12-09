# Project Update

As part of a rewrite pass over the pfmsoft family of apps, it is time to refactor eve-link.

Some things to be considered during this rewrite:

- This is a breaking change rewrite. All code is up for change, including public interfaces. We own all the downstream users, so we do not have to worry about past version compatability, or shims. this is a clean rewrite.
- As able, move to msgspec for validation and serialization, over pydantic. The exception is pydantic-settings. We may move away from pydantic for that later, but that is beyond the scope of this rewrite.
- The pfmsoft-api-request project was initially developed separately as a way to work on smaller chunks of code. But, its usefullness as a separate project has diminished. Consider integrating the http layer into eve-link, with a clear protocol boundry to make it easy to try new backends later.
  - the http cache will now be diskcache-oxide - https://mkennedy.codes/docs/diskcache-oxide/
  - the cache key should now be a string derived from the url, plus some extra info as needed to describe a unique http get request.
  - The actual cached object should now be defined as a msgspec.struct, for performance.
  - the docs for the esi service - https://developers.eveonline.com/docs/services/esi/overview/
  - note the different pagination schemes. x-pages is still the most common, and should be implemented first. It is likely that pagination schemes for different endpoints will change over time. The particular scheme for an endpoint should be derived from the schema.
  - note the different rate limiting schemes. also note that the experienced rate limits for Monolith Rate Limits, and https://esi.evetech.net/markets/{region_id}/history in particular, do not match the documentation. regardless, respect and report the error responses. do not try to anticipate these non standard limits. The particular rate limiting scheme should be derived from the schema.
  - allow progress reporting
  - Most requests, even the one with many pages, complete quickly. But, under the current release, cache-miss market history requests are toping out at about 600 requests per minute. the http layer should support burst request performance while respecting ESI rate limits.
- Program logic should reside in the public api, and not in the cli.
- use the dev branch of pfmsoft-eve-auth-manager until the pfmsoft family rewrite is complete. https://github.com/DonalChilde/pfmsoft-eve-auth-manager/tree/dev
- copy the code helpers used from pfmsoft-eve-snippets into the main eve-link package. after the refactor is complete, pfmsoft-eve-snippets will no longer be a dependency.
- during the planning stage, identify the currnet cli and api capabilities of eve-link, as a starting point for deciding on the same for the rewrite.
- like the other apps in the pfmsoft family, eve-link is designed to work both as a stand alone cli app, and as part of another app.
