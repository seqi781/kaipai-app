// Moving between pages without loading the whole page again. Every page is "/?…" (main.tsx picks the page from the
// query), so a click on a link to "/?…" only changes the address and tells main.tsx, which swaps the page in place:
// scripts, styles and fonts stay loaded. Links elsewhere (files, downloads, other sites, new tabs) work as before.
import { useEffect, useState } from "react";

const EV = "lev-nav";
const inApp = (u: URL) => u.origin === location.origin && u.pathname === "/";

export function navigate(url: string) {
  const u = new URL(url, location.href);
  if (!inApp(u)) return void (location.href = u.href);
  if (u.search + u.hash !== location.search + location.hash) history.pushState(null, "", u);
  window.dispatchEvent(new Event(EV));
}

// the query that says which page this is; changes on navigate() and on back / forward
export function useRoute(): string {
  const [search, setSearch] = useState(location.search);
  useEffect(() => {
    const on = () => setSearch(location.search);
    window.addEventListener(EV, on);
    window.addEventListener("popstate", on);
    return () => {
      window.removeEventListener(EV, on);
      window.removeEventListener("popstate", on);
    };
  }, []);
  return search;
}

// plain left clicks on links to pages of this app
document.addEventListener("click", (e) => {
  if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  const a = e.target instanceof Element ? e.target.closest<HTMLAnchorElement>("a[href]") : null;
  if (!a || a.target || a.hasAttribute("download")) return;
  const u = new URL(a.href, location.href);
  if (!inApp(u)) return;
  e.preventDefault();
  navigate(u.href);
});
