import { createRoot } from "react-dom/client";
import App from "./App";
import Home from "./Home";
import Knowledge from "./Knowledge";
import { IdeasPage, WorksPage } from "./Pages";
import Plugins from "./Plugins";
import SelfHost, { useLimited } from "./SelfHost";
import { navigate } from "./nav";
import Workflows from "./Workflows";
import { useRoute } from "./nav";
import "./style.css";

// "/" is the home page (the start box); "/?p=<id>" is that project's workspace.
// "/?page=works": every finished video; "/?page=ideas": the ideas (Pages.tsx).
// "/?page=plugins": installed plugins and the plugin market (Plugins.tsx).
// "/?page=workflows": saved workflows and their runs (Workflows.tsx).
// "/?page=knowledge[&note=<id>]": the video craft knowledge base as a map (Knowledge.tsx).
// Going from one to another swaps the page in place (nav.ts), without loading the whole page again.
function Root() {
  const search = useRoute();
  const params = new URLSearchParams(search);
  const page = params.get("page");
  const Page = params.get("p")
    ? App
    : page === "plugins"
      ? Plugins
      : page === "workflows"
        ? Workflows
        : page === "knowledge"
          ? Knowledge
          : page === "works"
            ? WorksPage
            : page === "ideas"
              ? IdeasPage
              : Home;
  if (Page === Plugins || Page === Workflows) return <OnlyFull key={search} Page={Page} />;
  return <Page key={search} />;
}

// hosted 开拍 offers plugins and workflows to admins only; others get the home page and a note (SelfHost.tsx)
function OnlyFull({ Page }: { Page: () => React.ReactElement }) {
  const limited = useLimited();
  if (limited === undefined) return null;
  if (!limited) return <Page />;
  return (
    <>
      <Home />
      <SelfHost onClose={() => navigate("/")} />
    </>
  );
}

createRoot(document.getElementById("root")!).render(<Root />);
