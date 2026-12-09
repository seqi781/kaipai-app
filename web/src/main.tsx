import { createRoot } from "react-dom/client";
import App from "./App";
import Home from "./Home";
import Plugins from "./Plugins";
import Workflows from "./Workflows";
import "./style.css";

// "/" is the home page (start box + projects); "/?p=<id>" is that project's workspace.
const inProject = !!new URLSearchParams(location.search).get("p");

// "/?demo=wall": the home page with the video-wall demo (Wall.tsx) instead of the showreel.
const wall = new URLSearchParams(location.search).get("demo") === "wall";

// "/?page=plugins": installed plugins and the plugin market (Plugins.tsx).
// "/?page=workflows": saved workflows and their runs (Workflows.tsx).
const page = new URLSearchParams(location.search).get("page");

createRoot(document.getElementById("root")!).render(
  inProject ? <App /> : page === "plugins" ? <Plugins /> : page === "workflows" ? <Workflows /> : <Home wall={wall} />,
);
