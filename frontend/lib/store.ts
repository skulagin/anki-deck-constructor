"use client";

import { create } from "zustand";
import { CardTemplate, Block, BlockStyles, PRESETS, makeBlock, BlockType } from "./template";
import { v4 as uuidv4 } from "uuid";

interface AppState {
  template: CardTemplate;
  activeTab: "front" | "back";
  selectedBlockId: string | null;
  wordInput: string;
  isExporting: boolean;
  exportError: string | null;

  setTemplate: (t: CardTemplate) => void;
  setActiveTab: (tab: "front" | "back") => void;
  setSelectedBlockId: (id: string | null) => void;
  addBlock: (type: BlockType) => void;
  removeBlock: (id: string) => void;
  updateBlock: (id: string, changes: Partial<Block>) => void;
  updateBlockStyle: (id: string, styles: Partial<BlockStyles>) => void;
  reorderBlocks: (tab: "front" | "back", fromIndex: number, toIndex: number) => void;
  updateCardStyles: (styles: Partial<CardTemplate["styles"]>) => void;
  setWordInput: (text: string) => void;
  setIsExporting: (v: boolean) => void;
  setExportError: (e: string | null) => void;
}

function cloneTemplate(t: CardTemplate): CardTemplate {
  return JSON.parse(JSON.stringify(t));
}

export const useStore = create<AppState>((set, get) => ({
  template: cloneTemplate(PRESETS[0]),
  activeTab: "front",
  selectedBlockId: null,
  wordInput: "",
  isExporting: false,
  exportError: null,

  setTemplate: (t) => set({ template: cloneTemplate(t), selectedBlockId: null }),

  setActiveTab: (tab) => set({ activeTab: tab, selectedBlockId: null }),

  setSelectedBlockId: (id) => set({ selectedBlockId: id }),

  addBlock: (type) => {
    const { template, activeTab } = get();
    const block = makeBlock(type);
    const updated = cloneTemplate(template);
    updated[activeTab] = [...updated[activeTab], block];
    set({ template: updated, selectedBlockId: block.id });
  },

  removeBlock: (id) => {
    const { template } = get();
    const updated = cloneTemplate(template);
    updated.front = updated.front.filter((b) => b.id !== id);
    updated.back = updated.back.filter((b) => b.id !== id);
    set({ template: updated, selectedBlockId: null });
  },

  updateBlock: (id, changes) => {
    const { template } = get();
    const updated = cloneTemplate(template);
    const updateList = (blocks: Block[]) =>
      blocks.map((b) => (b.id === id ? { ...b, ...changes } : b));
    updated.front = updateList(updated.front);
    updated.back = updateList(updated.back);
    set({ template: updated });
  },

  updateBlockStyle: (id, styles) => {
    const { template } = get();
    const updated = cloneTemplate(template);
    const updateList = (blocks: Block[]) =>
      blocks.map((b) => (b.id === id ? { ...b, styles: { ...b.styles, ...styles } } : b));
    updated.front = updateList(updated.front);
    updated.back = updateList(updated.back);
    set({ template: updated });
  },

  reorderBlocks: (tab, fromIndex, toIndex) => {
    const { template } = get();
    const updated = cloneTemplate(template);
    const blocks = [...updated[tab]];
    const [moved] = blocks.splice(fromIndex, 1);
    blocks.splice(toIndex, 0, moved);
    updated[tab] = blocks;
    set({ template: updated });
  },

  updateCardStyles: (styles) => {
    const { template } = get();
    const updated = cloneTemplate(template);
    updated.styles = { ...updated.styles, ...styles };
    set({ template: updated });
  },

  setWordInput: (text) => set({ wordInput: text }),
  setIsExporting: (v) => set({ isExporting: v }),
  setExportError: (e) => set({ exportError: e }),
}));
