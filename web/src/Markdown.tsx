// Markdown from the model (chat and canvas). Raw HTML from the model is shown as text, not rendered.
// project: pictures and links to the project's own files ("media/a.png") are fetched from that project.
import { useMemo } from "react";
import { Marked } from "marked";
import { fileUrl } from "./common";

const md = new Marked({ gfm: true, breaks: true });
md.use({
  renderer: {
    html(token: { text: string }) {
      return token.text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    },
  },
});

/** "media/a.png", "./output/b.mp4" or the full path on this computer -> where the page gets it; others stay. */
function projectUrl(project: string, href: string) {
  if (/^[a-z][a-z0-9+.-]*:/i.test(href) && !href.startsWith("file:")) return href;
  let path = href;
  try {
    path = decodeURIComponent(href);
  } catch {
    /* a lone % in a file name */
  }
  const at = path.startsWith("/") || path.startsWith("file:") ? path.indexOf(`/${project}/`) : 0;
  if (at < 0) return href;
  const own = (at ? path.slice(at + project.length + 2) : path).replace(/^\.\//, "");
  return /^(media|output)\//.test(own) ? fileUrl(project, own) : href;
}

function render(text: string, project?: string) {
  if (!project) return md.parse(text) as string;
  const html = md.parse(text, {
    walkTokens: (token) => {
      if (token.type === "image" || token.type === "link") token.href = projectUrl(project, token.href);
    },
  }) as string;
  return html.replace(/<a href="\/api\/file/g, '<a target="_blank" rel="noreferrer" href="/api/file'); // keep the chat open
}

export default function Markdown({ text, project }: { text: string; project?: string }) {
  const html = useMemo(() => render(text, project), [text, project]);
  return <div className="md" dangerouslySetInnerHTML={{ __html: html }} />;
}
