export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        pitch: "#0b1512",
        panel: "#111827",
        line: "#22332d",
        signal: "#35f48b",
        cyan: "#38d5ff",
      },
      boxShadow: {
        glow: "0 0 32px rgba(53, 244, 139, 0.18)",
      },
    },
  },
  plugins: [],
}
