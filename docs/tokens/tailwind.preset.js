/* UI Gallery tokens for Tailwind v3. Load tokens.css too: the variables carry light and dark.
   module.exports = { presets: [require("ui-gallery-css/tailwind.preset.js")] } */
module.exports = {
  theme: {
    extend: {
      colors: {
      "bg": "var(--bg, #ffffff)",
      "bg-2": "var(--bg-2, #f4f5f7)",
      "fg": "var(--fg, #111318)",
      "fg-hover": "var(--fg-hover, #2a2d36)",
      "muted": "var(--muted, #666e7b)",
      "line": "var(--line, #e5e7eb)",
      "accent": "var(--accent, #2f62e8)",
      "on-accent": "var(--on-accent, #ffffff)",
      "danger": "var(--danger, #b42318)",
      "on-danger": "var(--on-danger, #ffffff)",
      "success": "var(--success, #067647)",
      "warning": "var(--warning, #b54708)",
      },
    },
  },
};
