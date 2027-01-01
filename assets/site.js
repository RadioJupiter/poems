(() => {
  if (!("IntersectionObserver" in window) ||
      window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  const root = document.documentElement;
  const elements = [...document.querySelectorAll(".reveal")];
  const observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (entry.isIntersecting) {
        entry.target.classList.remove("pending");
        observer.unobserve(entry.target);
      }
    }
  }, { threshold: 0.06, rootMargin: "0px 0px -4% 0px" });

  root.classList.add("js");
  for (const element of elements) {
    element.classList.add("pending");
    observer.observe(element);
    element.addEventListener("focusin", () => element.classList.remove("pending"));
  }
})();
