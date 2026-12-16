// Where the feedback form sends answers (POST, JSON).
// Empty string = backend not connected; the form then offers a pre-filled e-mail instead.
window.FEEDBACK_ENDPOINT = "https://feedback.legion-spark.dev:4443/v1/feedback";
// Questions come from GET <base>/v1/forms/<product>?src=<src>&stars=<n>, derived from the endpoint.
window.FEEDBACK_FORMS_BASE = String(window.FEEDBACK_ENDPOINT || "").replace(/\/v1\/feedback\/?$/, "/v1/forms/");
