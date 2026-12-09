// Markdown from the model (chat and canvas). Raw HTML from the model is shown as text, not rendered.
import { useMemo } from "react";
import { Marked } from "marked";

const md = new Marked({ gfm: true, breaks: true });
md.use({
  renderer: {
    html(token: { text: string }) {
      return token.text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    },
  },
});

export default function Markdown({ text }: { text: string }) {
  const html = useMemo(() => md.parse(text) as string, [text]);
  return <div className="md" dangerouslySetInnerHTML={{ __html: html }} />;
}
