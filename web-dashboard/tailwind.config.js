/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'bg-primary': '#0b0f14',
        'bg-secondary': '#111827',
        'bg-tertiary': '#1f2937',
        'accent-primary': '#06b6d4',
        'accent-secondary': '#f59e0b',
        'text-primary': '#f8fafc',
        'text-secondary': '#cbd5f5',
        'text-muted': '#94a3b8',
        'success': '#22c55e',
        'warning': '#f59e0b',
        'error': '#ef4444',
      },
      backdropBlur: {
        xs: '2px',
      },
    },
  },
  plugins: [],
}
