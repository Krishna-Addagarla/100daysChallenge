/** Shows Markdown from the curriculum: paragraphs, bullet and numbered lists, tables and code blocks. */

import { Rich } from "@/components/bits";

type Kind = "code" | "table" | "ul" | "ol" | "p";

const BULLET = /^- /;
const NUMBER = /^\d+\. /;

function kindOf(line: string): Kind {
  if (line.startsWith("|")) return "table";
  if (BULLET.test(line)) return "ul";
  if (NUMBER.test(line)) return "ol";
  return "p";
}

/** Neighbouring lines of the same kind belong together. A blank line ends a block. */
function toBlocks(text: string) {
  const blocks: { kind: Kind; lines: string[] }[] = [];
  let open = false;
  let inCode = false;
  for (const line of text.split("\n")) {
    if (line.startsWith("```")) {
      if (!inCode) blocks.push({ kind: "code", lines: [] });
      inCode = !inCode;
      open = false;
    } else if (inCode) {
      blocks[blocks.length - 1].lines.push(line);
    } else if (!line.trim()) {
      open = false;
    } else {
      const kind = kindOf(line);
      if (!open || blocks[blocks.length - 1].kind !== kind) blocks.push({ kind, lines: [] });
      blocks[blocks.length - 1].lines.push(line);
      open = true;
    }
  }
  return blocks;
}

const cells = (row: string) => row.split("|").slice(1, -1).map((c) => c.trim());

function Table({ lines }: { lines: string[] }) {
  const [head, , ...rows] = lines.map(cells); // the second line is only |---|---|
  return (
    <div className="overflow-x-auto" tabIndex={0} role="group" aria-label="Table">
      <table className="w-full border-collapse text-left text-[0.95rem]">
        <thead>
          <tr>
            {head.map((c, i) => <th key={i} className="border-b-2 border-line py-2 pr-4 align-bottom font-semibold"><Rich text={c} /></th>)}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, r) => (
            <tr key={r}>
              {row.map((c, i) => <td key={i} className="border-b border-line py-2 pr-4 align-top [&_.inline-code]:whitespace-nowrap"><Rich text={c} /></td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default function Lesson({ text }: { text: string }) {
  if (!text) return null;
  return (
    <div className="mt-3 grid max-w-[68ch] gap-3 *:min-w-0">
      {toBlocks(text).map(({ kind, lines }, i) => {
        if (kind === "code")
          return (
            <pre key={i} tabIndex={0} className="overflow-x-auto rounded-lg bg-(--code-bg) p-4 text-sm leading-relaxed text-(--code-ink)">
              <code className="font-mono">{lines.join("\n")}</code>
            </pre>
          );
        if (kind === "table") return <Table key={i} lines={lines} />;
        if (kind === "p") return <p key={i}><Rich text={lines.join(" ")} /></p>;
        const List = kind;
        const marker = kind === "ul" ? BULLET : NUMBER;
        return (
          <List key={i} {...(kind === "ol" && { start: parseInt(lines[0]) })} className={`grid grid-cols-1 gap-1.5 pl-5 ${kind === "ul" ? "list-disc" : "list-decimal"}`}>
            {lines.map((l, j) => <li key={j}><Rich text={l.replace(marker, "")} /></li>)}
          </List>
        );
      })}
    </div>
  );
}
