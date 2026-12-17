document.documentElement.dataset.theme =
  localStorage.getItem("rice.theme") ||
  (matchMedia("(prefers-color-scheme:dark)").matches ? "dark" : "light");
