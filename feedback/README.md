# /feedback/ — extension feedback page

Opened by Legion Labs extensions after uninstall (`chrome.runtime.setUninstallURL`) and from the rating row when a user gives 1–3 stars.

URL: `https://legion-factory.dev/feedback/?p=<slug>&v=<version>&src=uninstall|rating&stars=<1-3>`

- `p` — product slug (`rulefold`, `font-for-this-site`, `save-tabs`, `keyword-highlighter`, `page-link-status`, `on-device-text-shortcuts`, `http-redirect-path`, `paperwick`, `named-window-tabs`). Unknown or missing slugs show a generic heading.
- `src` — `rating` shows the rating reasons and the given stars; anything else shows the uninstall reasons.
- Language: Russian if the browser prefers Russian, otherwise English. The EN/RU button switches it.
- Theme: Nord dark by default; the theme button switches to light (shared `legion-theme` key with the rest of the site).
- No cookies, no analytics, no account. `noindex`.

## Submit target

`config.js` → `window.FEEDBACK_ENDPOINT`. Empty means no backend yet: pressing Send shows a pre-filled `mailto:ppo.viktorov.aa@gmail.com` link instead.

When set, the page sends `POST` with `Content-Type: application/json`:

```json
{"product":"rulefold","version":"0.2.0","src":"rating","stars":3,
 "reasons":["missing_feature"],"message":"…","email":"…","lang":"en","website":""}
```

`website` is a honeypot and must be empty. Reason ids: `not_working`, `hard_to_use`, `missing_feature`, `looks_bad`, `slow`, `other_tool`, `not_needed`, `bug`, `other`.
The endpoint must answer 2xx and allow CORS from `https://legion-factory.dev` (and handle the `OPTIONS` preflight). On any error the page offers the mailto fallback.

**Do not merge/deploy until a receiving backend is chosen and running.**
