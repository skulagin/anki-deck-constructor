import { v4 as uuidv4 } from "uuid";

export type BlockType =
  | "word"
  | "translation"
  | "grammar"
  | "examples"
  | "image"
  | "audio"
  | "notes"
  | "divider"
  | "spacer"
  | "type_input"
  | "custom_html";

export interface BlockStyles {
  fontSize?: string;
  fontWeight?: string;
  color?: string;
  backgroundColor?: string;
  padding?: string;
  borderRadius?: string;
  textAlign?: string;
}

export interface Block {
  id: string;
  type: BlockType;
  field?: string;
  conditionalField?: string;
  customHtml?: string;
  styles: BlockStyles;
}

export interface CardStyles {
  background: string;
  fontFamily: string;
  baseColor: string;
  nightModeBackground: string;
  nightModeColor: string;
}

export interface CardTemplate {
  id: string;
  name: string;
  front: Block[];
  back: Block[];
  styles: CardStyles;
}

export const BLOCK_LABELS: Record<BlockType, string> = {
  word: "Word",
  translation: "Translation",
  grammar: "Grammar",
  examples: "Examples",
  image: "Image",
  audio: "Audio",
  notes: "Notes",
  divider: "Divider",
  spacer: "Spacer",
  type_input: "Type-in Input",
  custom_html: "Custom HTML",
};

export const BLOCK_DEFAULT_FIELDS: Partial<Record<BlockType, string>> = {
  word: "Word_RO",
  translation: "Word_EN",
  grammar: "Grammar",
  examples: "Examples",
  image: "Image",
  audio: "Audio",
  notes: "Notes",
  type_input: "Word_RO",
};

export function makeBlock(type: BlockType): Block {
  return {
    id: uuidv4(),
    type,
    field: BLOCK_DEFAULT_FIELDS[type],
    conditionalField: type === "image" || type === "audio" ? BLOCK_DEFAULT_FIELDS[type] : undefined,
    styles: {},
  };
}

function blockToHtml(block: Block): string {
  const field = block.field ?? "";
  const cls = `block block-${block.type}`;

  let inner = "";
  switch (block.type) {
    case "word":
    case "translation":
    case "notes":
      inner = `{{${field}}}`;
      break;
    case "type_input":
      inner = `{{type:${field}}}`;
      break;
    case "grammar":
      inner = `<pre class="block-grammar-pre">{{${field}}}</pre>`;
      break;
    case "examples":
      inner = `{{${field}}}`;
      break;
    case "image":
      inner = `{{${field}}}`;
      break;
    case "audio":
      inner = `{{${field}}}`;
      break;
    case "divider":
      return `<hr class="${cls}" />`;
    case "spacer":
      return `<div class="${cls}" style="height:${block.styles.padding ?? "1rem"}"></div>`;
    case "custom_html":
      return block.customHtml ?? "";
    default:
      inner = `{{${field}}}`;
  }

  const style = blockStylesToInline(block.styles);
  const content = `<div class="${cls}"${style ? ` style="${style}"` : ""}>${inner}</div>`;

  if (block.conditionalField) {
    return `{{#${block.conditionalField}}}${content}{{/${block.conditionalField}}}`;
  }
  return content;
}

function blockStylesToInline(styles: BlockStyles): string {
  const parts: string[] = [];
  if (styles.fontSize) parts.push(`font-size:${styles.fontSize}`);
  if (styles.fontWeight) parts.push(`font-weight:${styles.fontWeight}`);
  if (styles.color) parts.push(`color:${styles.color}`);
  if (styles.backgroundColor) parts.push(`background-color:${styles.backgroundColor}`);
  if (styles.padding) parts.push(`padding:${styles.padding}`);
  if (styles.borderRadius) parts.push(`border-radius:${styles.borderRadius}`);
  if (styles.textAlign) parts.push(`text-align:${styles.textAlign}`);
  return parts.join(";");
}

export function serializeToAnkiHTML(template: CardTemplate): {
  front: string;
  back: string;
  css: string;
} {
  const front = template.front.map(blockToHtml).join("\n");
  const back = `{{FrontSide}}\n<hr class="card-divider" />\n` + template.back.map(blockToHtml).join("\n");

  const s = template.styles;
  const css = `
.card {
  font-family: ${s.fontFamily}, sans-serif;
  background: ${s.background};
  color: ${s.baseColor};
  max-width: 600px;
  margin: 0 auto;
  padding: 1.5rem;
  box-sizing: border-box;
}
.nightMode .card {
  background: ${s.nightModeBackground};
  color: ${s.nightModeColor};
}
.block { margin: 0.5rem 0; }
.block-word { font-size: 2rem; font-weight: 700; }
.block-translation { font-size: 1.25rem; color: #6b7280; }
.nightMode .block-translation { color: #9ca3af; }
.block-grammar { font-size: 0.875rem; }
.block-grammar-pre { font-family: monospace; white-space: pre-wrap; background: rgba(0,0,0,0.05); padding: 0.5rem; border-radius: 4px; }
.nightMode .block-grammar-pre { background: rgba(255,255,255,0.1); }
.block-examples { font-size: 0.9rem; line-height: 1.6; }
.block-image img { max-width: 100%; border-radius: 8px; }
.block-audio { margin: 0.5rem 0; }
.block-notes { font-size: 0.875rem; font-style: italic; color: #6b7280; }
.nightMode .block-notes { color: #9ca3af; }
.card-divider { border: none; border-top: 1px solid #e5e7eb; margin: 1rem 0; }
.nightMode .card-divider { border-color: #374151; }
  `.trim();

  return { front, back, css };
}

export function extractFields(template: CardTemplate): string[] {
  const seen: string[] = [];
  for (const block of [...template.front, ...template.back]) {
    if (block.field && !seen.includes(block.field)) {
      seen.push(block.field);
    }
  }
  return seen;
}

const DEFAULT_STYLES: CardStyles = {
  background: "#ffffff",
  fontFamily: "Inter",
  baseColor: "#111827",
  nightModeBackground: "#1a1a1a",
  nightModeColor: "#f9fafb",
};

export const PRESETS: CardTemplate[] = [
  {
    id: "vocabulary-classic",
    name: "Vocabulary Classic",
    styles: DEFAULT_STYLES,
    front: [
      { id: uuidv4(), type: "translation", field: "Word_EN", styles: {} },
      { id: uuidv4(), type: "type_input", field: "Word_RO", styles: {} },
    ],
    back: [
      { id: uuidv4(), type: "word", field: "Word_RO", styles: {} },
      { id: uuidv4(), type: "grammar", field: "Grammar", conditionalField: "Grammar", styles: {} },
      { id: uuidv4(), type: "examples", field: "Examples", conditionalField: "Examples", styles: {} },
      { id: uuidv4(), type: "image", field: "Image", conditionalField: "Image", styles: {} },
      { id: uuidv4(), type: "audio", field: "Audio", conditionalField: "Audio", styles: {} },
    ],
  },
  {
    id: "minimal",
    name: "Minimal",
    styles: DEFAULT_STYLES,
    front: [
      { id: uuidv4(), type: "word", field: "Word", styles: {} },
    ],
    back: [
      { id: uuidv4(), type: "translation", field: "Translation", styles: {} },
    ],
  },
  {
    id: "recognition",
    name: "Recognition",
    styles: DEFAULT_STYLES,
    front: [
      { id: uuidv4(), type: "word", field: "Word_RO", styles: {} },
    ],
    back: [
      { id: uuidv4(), type: "translation", field: "Word_EN", styles: {} },
      { id: uuidv4(), type: "image", field: "Image", conditionalField: "Image", styles: {} },
    ],
  },
];
