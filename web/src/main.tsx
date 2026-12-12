import { createRoot } from "react-dom/client";
import App from "./App";
import Home from "./Home";
import Knowledge from "./Knowledge";
import { IdeasPage, WorksPage } from "./Pages";
import Plugins from "./Plugins";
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
  return <Page key={search} />;
}

createRoot(document.getElementById("root")!).render(<Root />);
