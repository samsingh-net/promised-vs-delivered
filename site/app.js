{
  const $ = (s) => [...document.querySelectorAll(s)];
  const rows = $("details"), buttons = $("[data-f]"), company = document.getElementById("co");
  let group = "";
  const show = () => {
    let n = 0;
    for (const g of $(".grp")) {
      let any = false;
      for (const r of g.querySelectorAll("details")) {
        const ok = (!group || g.dataset.s === group) && (!company.value || r.dataset.c.split("|").includes(company.value));
        r.hidden = !ok;
        if (ok) { n++; any = true; }
      }
      g.hidden = !any;
    }
    for (const b of buttons) b.setAttribute("aria-pressed", String(b.dataset.f === group));
    document.getElementById("n").textContent = n + (n === 1 ? " promise shown" : " promises shown");
    document.getElementById("none").hidden = n > 0;
  };
  const open = () => {
    const r = document.getElementById(location.hash.slice(1));
    if (!r || r.tagName !== "DETAILS") return;
    if (r.hidden) { group = ""; company.value = ""; show(); }
    r.open = true;
    r.scrollIntoView({ block: "center" });
    r.firstElementChild.focus({ preventScroll: true });
  };
  for (const b of buttons) b.addEventListener("click", () => { group = b.dataset.f; show(); });
  company.addEventListener("change", show);
  for (const a of $("[data-co]")) a.addEventListener("click", () => { group = ""; company.value = a.dataset.co; show(); });
  for (const a of $('a[href^="#"]')) a.addEventListener("click", () => { if (a.hash === location.hash) open(); });
  addEventListener("hashchange", open);
  open();
}
