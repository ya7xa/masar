import ReactMarkdown from "react-markdown";

/** Renders editor-written Markdown. Raw HTML is never rendered (react-markdown default). */
export function Markdown({ children }: { children: string }) {
  return (
    <div className="prose-masar">
      <ReactMarkdown
        components={{
          a: ({ href, children: c }) =>
            href?.startsWith("http") ? (
              <a href={href} target="_blank" rel="noopener noreferrer" className="text-primary underline">
                {c}
              </a>
            ) : (
              <a href={href} className="text-primary underline">
                {c}
              </a>
            ),
        }}
      >
        {children}
      </ReactMarkdown>
    </div>
  );
}
