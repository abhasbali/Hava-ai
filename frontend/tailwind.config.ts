import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        hava: {
          50: "#f0f5ff",
          100: "#e0eaff",
          200: "#c2d5ff",
          300: "#93b4ff",
          400: "#6490ff",
          500: "#3b6cf7",
          600: "#1e4dd6",
          700: "#163dad",
          800: "#17348e",
          900: "#192f74",
          950: "#111d47",
        },
        surface: {
          0: "#ffffff",
          1: "#f8f9fb",
          2: "#f1f3f7",
          3: "#e8ecf1",
        },
        ink: {
          0: "#0f172a",
          1: "#334155",
          2: "#64748b",
          3: "#94a3b8",
        },
        accent: {
          red: "#ef4444",
          amber: "#f59e0b",
          green: "#10b981",
          cyan: "#06b6d4",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
    },
  },
  plugins: [],
};
export default config;
