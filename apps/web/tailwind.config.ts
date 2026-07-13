import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{ts,tsx}", "./tests/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#121417",
        paper: "#f7f5f0",
        line: "#d8d5cc",
        signal: "#0f766e",
        amber: "#b45309",
        berry: "#be185d"
      },
      boxShadow: {
        panel: "0 16px 50px rgba(18, 20, 23, 0.10)"
      }
    }
  },
  plugins: []
};

export default config;
