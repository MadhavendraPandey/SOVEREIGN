const form = document.getElementById("import-form");
const status = document.getElementById("import-status");
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const file = form.querySelector("input").files[0];
  const button = form.querySelector("button");
  if (!file || file.size > 2 * 1024 * 1024) {
    status.textContent = "Choose a fixture JSON file of at most 2 MiB.";
    return;
  }
  button.disabled = true;
  status.textContent = "Submitting fixture…";
  try {
    const session = await fetch("/api/v1/auth/session");
    if (!session.ok) throw new Error("Sign in again to import.");
    const {csrf} = await session.json();
    const response = await fetch(form.dataset.api, {
      method: "POST",
      headers: {"Content-Type": "application/json", "X-CSRF-Token": csrf},
      body: await file.text(),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error?.message || "Import failed.");
    status.textContent = (result.replayed ? "Existing import receipt " : "Fixture imported. Receipt ") + result.digest;
  } catch (error) {
    status.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});
