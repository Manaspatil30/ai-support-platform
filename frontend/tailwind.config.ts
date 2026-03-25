import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "#f4efe7",
        foreground: "#1f2937",
        panel: "#fffdf8",
        border: "#dccfbe",
        accent: "#0f766e",
        accentSoft: "#d5f5ef",
        warning: "#b45309",
        danger: "#b91c1c",
      },
      fontFamily: {
        sans: ["var(--font-sans)", "sans-serif"],
      },
      boxShadow: {
        panel: "0 20px 60px rgba(45, 37, 27, 0.08)",
      },
      backgroundImage: {
        "mesh-warm":
          "radial-gradient(circle at top left, rgba(15,118,110,0.18), transparent 30%), radial-gradient(circle at bottom right, rgba(217,119,6,0.16), transparent 28%)",
      },
    },
  },
  plugins: [],
};

export default config;
