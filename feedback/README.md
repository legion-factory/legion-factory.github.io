# /feedback/ — extension feedback page

Opened by Legion Labs extensions after uninstall (`chrome.runtime.setUninstallURL`) and from the rating row when a user gives 1–3 stars.

URL: `https://legion-factory.dev/feedback/?p=<slug>&v=<version>&src=uninstall|rating&stars=<1-3>&lang=<code>`

- `p` — product slug (`rulefold`, `font-for-this-site`, `save-tabs`, `keyword-highlighter`, `page-link-status`, `on-device-text-shortcuts`, `http-redirect-path`, `paperwick`, `named-window-tabs`). Unknown or missing slugs show a generic heading.
- `src` — `rating` shows the rating reasons and the given stars; anything else shows the uninstall reasons.
- Language: `&lang=<code>` from the extension first (part before underscore or hyphen, lowercase; `ru*` → RU, `en*` → EN, other codes -> browser language). Without it, Russian if the browser prefers Russian, otherwise English. The EN/RU button switches it. The chosen language is sent as `lang`.
- Theme: Nord dark by default; the theme button switches to light (shared `legion-theme` key with the rest of the site).
- No cookies, no analytics, no account. `noindex`.

## Backend

- Submit: `POST https://feedback.legion-spark.dev:4443/v1/feedback` (`config.js` → `window.FEEDBACK_ENDPOINT`).
- Questions: `GET https://feedback.legion-spark.dev:4443/v1/forms/<p>?src=<src>&stars=<n>`; the forms base is derived from the endpoint. The page uses the server title, lead, reasons, labels, message/e-mail labels, optional reason `prompt`/`placeholder`, `message.placeholders`, the `site` field config, and sends back `form_version`.
- If GET fails or returns the older schema, the built-in lists and EN/RU follow-up strings are shown.
- When `not_working` is checked, an optional `site` field (`maxlength` 500) appears. When `missing_feature` is checked, the message placeholder asks which feature was missing. Both reasons together keep the site field and switch the message placeholder to the missing-feature prompt.
- Payload: `product, src, stars, reasons[], message, email, version, lang, website, elapsed_ms, form_version`, plus optional `site` when the user filled it. The `website` honeypot stays empty and is unrelated to `site`.
- 201/202 → thank-you. 429 → “too many answers, try later” plus a mail link. 400 (unknown_reason / unknown_product), other errors and network failures → pre-filled `mailto:ppo.viktorov.aa@gmail.com`.
- Server form_version 2000 returns `legend` and the fixed RU rating title; no client-side text replacement.
