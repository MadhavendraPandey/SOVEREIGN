(() => {
  const key = "sovereign-theme";
  const root = document.documentElement;
  let theme = "light";
  try {
    if (localStorage.getItem(key) === "dark") theme = "dark";
  } catch {
    // The current tab can still switch when browser storage is unavailable.
  }
  root.dataset.theme = theme;

  document.addEventListener("DOMContentLoaded", () => {
    const controls = document.querySelectorAll("[data-theme-control]");
    for (const control of controls) {
      control.classList.add("theme-control");
      control.innerHTML = `<button class="theme-switch" type="button" role="switch" aria-label="Dark theme">
        <svg class="theme-sun" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round">
          <circle cx="12" cy="12" r="4"/><path d="M12 2.5v2m0 15v2M2.5 12h2m15 0h2M5.3 5.3l1.4 1.4m10.6 10.6 1.4 1.4m0-13.4-1.4 1.4M6.7 17.3l-1.4 1.4"/>
        </svg>
        <svg class="theme-moon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linejoin="round">
          <path d="M20.7 15.4A9 9 0 0 1 8.6 3.3a9.1 9.1 0 1 0 12.1 12.1Z"/>
        </svg>
      </button>`;
      const button = control.firstElementChild;
      button.setAttribute("aria-checked", String(theme === "dark"));
      button.addEventListener("click", () => {
        theme = theme === "dark" ? "light" : "dark";
        root.dataset.theme = theme;
        button.setAttribute("aria-checked", String(theme === "dark"));
        try {
          localStorage.setItem(key, theme);
        } catch {
          // The applied choice remains available for this page.
        }
      });
    }
  }, {once: true});
})();
