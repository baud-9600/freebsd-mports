--- a/web/vite.config.ts
+++ b/web/vite.config.ts
@@ -1,7 +1,6 @@
 /// <reference types="vitest" />
 import path, { resolve } from "path";
 import { defineConfig } from "vite";
-import react from "@vitejs/plugin-react-swc";
 import monacoEditorPlugin from "vite-plugin-monaco-editor";
 
 const proxyHost = process.env.PROXY_HOST || "localhost:5000";
@@ -44,7 +43,9 @@
     },
   },
   plugins: [
-    react(),
+    // @vitejs/plugin-react-swc needs @swc/core, which has no FreeBSD
+    // native binding; esbuild transforms the JSX using tsconfig's
+    // react-jsx setting instead.
     monacoEditorPlugin.default({
       customWorkers: [{ label: "yaml", entry: "monaco-yaml/yaml.worker" }],
       languageWorkers: ["editorWorkerService"], // we don't use any of the default languages
