import { mkdirSync, renameSync } from "node:fs";
import { resolve } from "node:path";
import preact from "@preact/preset-vite";
import { defineConfig, type Plugin } from "vite";
import { viteSingleFile } from "vite-plugin-singlefile";

function emitTemplateHtml(): Plugin {
  return {
    name: "emit-refgraph-template",
    closeBundle() {
      const src = resolve(__dirname, "dist/index.html");
      const outDir = resolve(__dirname, "../src/refgraph/assets");
      const dest = resolve(outDir, "template.html");
      mkdirSync(outDir, { recursive: true });
      renameSync(src, dest);
    },
  };
}

export default defineConfig({
  plugins: [preact(), viteSingleFile(), emitTemplateHtml()],
  build: {
    outDir: "dist",
    emptyOutDir: true,
    assetsInlineLimit: 100_000_000,
    cssCodeSplit: false,
    rollupOptions: {
      output: {
        inlineDynamicImports: true,
      },
    },
  },
});
