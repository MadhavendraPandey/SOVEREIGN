if (/^#(?:product-view-[0-6]|stage-[0-5])$/.test(location.hash)) {
  location.replace("platform.html" + location.hash);
} else {
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.setAttribute("data-entered", "");
      observer.unobserve(entry.target);
    }
  }, {threshold: .16});

  for (const scene of document.querySelectorAll("[data-brand-motion]")) observer.observe(scene);
}
