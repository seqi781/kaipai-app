import { createRoot } from "react-dom/client";
import App from "./App";
import Home from "./Home";
import Knowledge from "./Knowledge";
import { IdeasPage, WorksPage } from "./Pages";
import Plugins from "./Plugins";
import Workflows from "./Workflows";
import "./style.css";

// "/" is the home page (start box + projects); "/?p=<id>" is that project's workspace.
const inProject = !!new URLSearchParams(location.search).get("p");

// "/?page=works": every finished video; "/?page=ideas": the ideas (Pages.tsx).
// "/?page=plugins": installed plugins and the plugin market (Plugins.tsx).
// "/?page=workflows": saved workflows and their runs (Workflows.tsx).
// "/?page=knowledge[&note=<id>]": the video craft knowledge base as a map (Knowledge.tsx).
const page = new URLSearchParams(location.search).get("page");

createRoot(document.getElementById("root")!).render(
  inProject ? (
    <App />
  ) : page === "plugins" ? (
    <Plugins />
  ) : page === "workflows" ? (
    <Workflows />
  ) : page === "knowledge" ? (
    <Knowledge />
  ) : page === "works" ? (
    <WorksPage />
  ) : page === "ideas" ? (
    <IdeasPage />
  ) : (
    <Home />
  ),
);
