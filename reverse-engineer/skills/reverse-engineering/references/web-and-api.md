# Web apps, private HTTP APIs, and JavaScript

Use this to map an API the user is entitled to use (their own account or data, a
public site, a service they're building against). Respect the site's terms and rate
limits. Don't bypass authentication, paywalls or bot protection, and don't touch
other users' data.

## 1. Look for official or semi-official surfaces first
`/robots.txt`, `/sitemap.xml`, `/.well-known/`, `/openapi.json`, `/swagger.json`,
`/api-docs`, `/graphql` (introspection), RSS and Atom feeds, `?format=json`, and JSON
embedded in the HTML (`__NEXT_DATA__`, `__NUXT__`, `window.__INITIAL_STATE__`,
`application/ld+json`). These often answer the question without any capture at all.

## 2. Capture traffic
- **Browser**: open DevTools → Network → filter Fetch/XHR, then do the action and
  "Copy as cURL". You can also drive it headless with Playwright and log requests:
  ```js
  const { chromium } = require('playwright');
  (async () => {
    const b = await chromium.launch(); const p = await b.newPage();
    p.on('request', r => ['xhr','fetch'].includes(r.resourceType()) &&
      console.log(r.method(), r.url(), r.postData() || ''));
    p.on('response', async r => r.request().resourceType() === 'fetch' &&
      console.log('<-', r.status(), r.url(), (await r.text()).slice(0, 300)));
    await p.goto(process.argv[2], { waitUntil: 'networkidle' }); await b.close();
  })();
  ```
  Save a HAR (`browser.newContext({ recordHar: { path: 'x.har' } })`) and parse it with
  `jq '.log.entries[] | {m: .request.method, u: .request.url, s: .response.status}'`.
- **Mobile or desktop app (user's own device)**: mitmproxy (`mitmweb`) with its CA
  installed. Android 7+ apps ignore user CAs unless the build allows them. Use your
  own debug build or an emulator with the CA in the system store.
- **CLI or SDK**: set `HTTPS_PROXY=http://127.0.0.1:8080` and turn on its verbose or
  debug logging.

## 3. Read the JavaScript
- Find the bundle(s) in the page's `<script src>` tags. Pretty-print with
  `npx prettier --parser babel`, or with js-beautify. If source maps exist
  (`//# sourceMappingURL=`), fetch them, since they hold the original sources.
- Grep for `fetch(`, `axios`, `XMLHttpRequest`, `/api/`, `baseURL`, `graphql`,
  `Authorization`, `x-api-key` and `signature` to find the endpoints and how requests
  are signed.
- Obfuscated code (string arrays, `_0x` names, control-flow flattening): try
  `webcrack` or `synchrony` (deobfuscator.io), or evaluate the string-decoder function
  in isolation with Node in a sandbox, never in the page's context with your
  credentials.
- Request signing or HMAC: find where the header is built and port that function to a
  script. Then confirm one request reproduces byte-for-byte.

## 4. Document the API
For each endpoint, record the method, path, query and body params, required headers
and auth, the response shape (a JSON schema or an example trimmed of personal data),
pagination, rate-limit headers, and error shapes. Then deliver a small typed client
(Python `httpx` or TS `fetch`) with retries and backoff. Add one test that replays a
recorded response.
