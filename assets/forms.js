for (const form of document.querySelectorAll("form[data-form]")) {
  const type = form.dataset.form;
  const release = type === "release";
  const endpoint = window.planthopperFormEndpoints?.[type]?.trim();
  const button = form.querySelector('button[type="submit"]');
  const status = form.querySelector('[role="status"]');

  if (!endpoint) {
    status.textContent = release
      ? "Release signups aren’t open yet."
      : "The contact form isn’t available yet.";
    continue;
  }

  button.disabled = false;
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (button.disabled) return;

    button.disabled = true;
    status.textContent = "Sending…";

    try {
      const response = await fetch(endpoint, {
        method: "POST",
        headers: { Accept: "application/json" },
        body: new URLSearchParams(new FormData(form)),
      });

      if (!response.ok) throw new Error("The form endpoint did not accept the submission.");
      const result = await response.json();
      if (result.ok !== true) {
        if (release) {
          status.textContent = "We couldn’t save your email. Please try again.";
        } else if (result.code === "invalid") {
          status.textContent = "Please check your name, email address and message.";
        } else if (result.code === "quota") {
          status.textContent = "We’ve reached our daily email limit. Please try again tomorrow.";
        } else {
          status.textContent = "Our email service couldn’t send your message. Please try again later.";
        }
        return;
      }

      form.reset();
      status.textContent = release
        ? "Thanks! We’ll let you know when Supervillain 2 is near release."
        : "Thanks for getting in touch. Your message has been sent.";
    } catch {
      status.textContent = "We couldn’t confirm delivery. Check your connection and try again.";
    } finally {
      button.disabled = false;
    }
  });
}
