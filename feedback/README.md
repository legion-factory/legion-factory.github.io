# /feedback/ — extension feedback page

Opened by Legion Labs extensions after uninstall (`chrome.runtime.setUninstallURL`) and from the rating row when a user gives 1–3 stars.

URL: `https://legion-factory.dev/feedback/?p=<slug>&v=<version>&src=uninstall|rating&stars=<1-3>`

- `p` — product slug (`rulefold`, `font-for-this-site`, `save-tabs`, `keyword-highlighter`, `page-link-status`, `on-device-text-shortcuts`, `http-redirect-path`, `paperwick`, `named-window-tabs`). Unknown or missing slugs show a generic heading.
- `src` — `rating` shows the rating reasons and the given stars; anything else shows the uninstall reasons.
- Language: Russian if the browser prefers Russian, otherwise English. The EN/RU button switches it.
- Theme: Nord dark by default; the theme button switches to light (shared `legion-theme` key with the rest of the site).
- No cookies, no analytics, no account. `noindex`.

## Backend

- Submit: `POST https://feedback.legion-spark.dev:4443/v1/feedback` (`config.js` → `window.FEEDBACK_ENDPOINT`).
- Questions: `GET https://feedback.legion-spark.dev:4443/v1/forms/<p>?src=<src>&stars=<n>`; the forms base is derived from the endpoint. The page uses the server title, lead, reasons, labels, message/e-mail labels and sends back `form_version`.
- If GET fails, the built-in lists are shown. For Rulefold uninstall the fallback omits `looks_bad` and includes `rules_confusing`, matching the server form.
- Payload: `product, src, stars, reasons[], message, email, version, lang, website, elapsed_ms, form_version` (only these fields; unknown fields are rejected).
- 201/202 → thank-you. 429 → “too many answers, try later” plus a mail link. 400 (unknown_reason / unknown_product), other errors and network failures → pre-filled `mailto:ppo.viktorov.aa@gmail.com`.
- The server still returns the RU rating title “Жаль, что {p} вас разочаровал(о)”; the page replaces that exact string with “Жаль, что вам не понравилось, как работает {p}”.
