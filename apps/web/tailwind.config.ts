import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{ts,tsx}", "./tests/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#111318",
        paper: "#f4f6f2",
        line: "#d8ded6",
        signal: "#08766a",
        gold: "#c8861f",
        cobalt: "#3153c7",
        amber: "#b45309",
        berry: "#be185d"
      },
      boxShadow: {
        panel: "0 18px 55px rgba(17, 19, 24, 0.10)",
        brand: "0 12px 30px rgba(17, 19, 24, 0.22)"
      }
    }
  },
  plugins: []
};

export default config;
