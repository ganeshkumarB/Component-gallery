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
      borderRadius: {
        "sm": "var(--radius-sm, 4px)",
        "md": "var(--radius-md, 8px)",
        "lg": "var(--radius-lg, 12px)",
        "pill": "var(--radius-pill, 999px)",
      },
      fontSize: {
        "xs": "var(--text-xs, 12px)",
        "sm": "var(--text-sm, 13px)",
        "base": "var(--text-base, 15px)",
        "lg": "var(--text-lg, 18px)",
        "xl": "var(--text-xl, 22px)",
        "2xl": "var(--text-2xl, 28px)",
      },
      boxShadow: {
        "sm": "var(--shadow-sm, 0 1px 2px rgba(16, 24, 40, 0.06))",
        "md": "var(--shadow-md, 0 4px 12px rgba(16, 24, 40, 0.10))",
        "lg": "var(--shadow-lg, 0 12px 32px rgba(16, 24, 40, 0.14))",
      },
    },
  },
};
