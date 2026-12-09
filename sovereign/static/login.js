const form = document.getElementById("sign-in-form");
const password = document.getElementById("login-password");
const toggle = form.querySelector(".password-toggle");
const submit = form.querySelector("button[type='submit']");
toggle.hidden = false;

toggle.addEventListener("click", () => {
  const reveal = password.type === "password";
  password.type = reveal ? "text" : "password";
  toggle.textContent = reveal ? "Hide password" : "Show password";
});

form.addEventListener("submit", () => {
  password.type = "password";
  submit.disabled = true;
  submit.setAttribute("aria-busy", "true");
  submit.textContent = "Signing in…";
});
window.addEventListener("pageshow", event => {
  if (event.persisted) {
    submit.disabled = false;
    submit.removeAttribute("aria-busy");
    submit.textContent = "Sign in";
    password.type = "password";
    toggle.textContent = "Show password";
  }
});
