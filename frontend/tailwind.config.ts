import type { Config } from "tailwindcss";

/**
 * Design tokens for the "blueprint / cyanotype" visual direction.
 *
 * Grounded in the subject matter: isometric piping drawings are
 * traditionally reproduced as cyanotype blueprints (white/cyan linework
 * on deep blue). The palette, corner registration marks, and monospace
 * data typography all derive from that same drafting-table vocabulary
 * rather than a generic dashboard theme.
 */
const config: Config = {
  content: [
    "./src/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        blueprint: {
          950: "#0A1F33", // page background
          900: "#0F2C47", // panel background
          800: "#163A5C", // borders / raised surfaces
          700: "#1F4A73", // hover surfaces
          600: "#2E5F8F", // muted borders / dividers
        },
        linework: {
          DEFAULT: "#67E8F9", // primary cyan accent (blueprint linework)
          dim: "#22D3EE",
          bright: "#A5F3FC",
        },
        paper: {
          DEFAULT: "#F0F7FA", // primary text on dark surfaces
          dim: "#B8CBD9", // secondary text
          faint: "#7E93A3", // tertiary / placeholder text
        },
        signal: {
          amber: "#F5A623",
          red: "#F2545B",
          green: "#34D399",
        },
      },
      fontFamily: {
        display: ["var(--font-display)", "system-ui", "sans-serif"],
        body: ["var(--font-body)", "system-ui", "sans-serif"],
        mono: ["var(--font-mono)", "ui-monospace", "monospace"],
      },
      backgroundImage: {
        "blueprint-grid":
          "linear-gradient(rgba(103, 232, 249, 0.05) 1px, transparent 1px), " +
          "linear-gradient(90deg, rgba(103, 232, 249, 0.05) 1px, transparent 1px)",
      },
      backgroundSize: {
        grid: "24px 24px",
      },
      boxShadow: {
        panel: "0 1px 2px rgba(0,0,0,0.4), 0 8px 24px -8px rgba(10, 31, 51, 0.6)",
        "glow-cyan": "0 0 0 1px rgba(103, 232, 249, 0.15), 0 0 24px rgba(103, 232, 249, 0.08)",
      },
      borderRadius: {
        panel: "0.875rem",
      },
      keyframes: {
        "fade-in": {
          "0%": { opacity: "0", transform: "translateY(4px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        "pulse-ring": {
          "0%": { transform: "scale(0.9)", opacity: "0.8" },
          "80%, 100%": { transform: "scale(1.4)", opacity: "0" },
        },
      },
      animation: {
        "fade-in": "fade-in 0.35s ease-out",
        "pulse-ring": "pulse-ring 1.6s cubic-bezier(0.2, 0.6, 0.4, 1) infinite",
      },
    },
  },
  plugins: [],
};

export default config;
