/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#f0fdfa',
          100: '#ccfbf1',
          200: '#99f6e4',
          300: '#5eead4',
          400: '#2dd4bf',
          500: '#14b8a6',
          600: '#0d9488',
          700: '#0f766e',
          800: '#115e59',
          900: '#134e4a',
        },
        corporate: {
          bg: '#f8fafc',
          card: '#ffffff',
          sidebar: '#0f172a',
          sidebarHover: '#1e293b',
          border: '#e2e8f0',
          subtle: '#64748b',
          text: '#0f172a'
        },
        stress: {
          normal: '#10b981',      // Calm emerald green (< 33)
          normalBg: '#ecfdf5',
          normalBorder: '#a7f3d0',
          acute: '#f59e0b',       // Warm amber (33 - 65.9)
          acuteBg: '#fffbeb',
          acuteBorder: '#fde68a',
          chronic: '#ef4444',     // Muted rose/red (>= 66)
          chronicBg: '#fef2f2',
          chronicBorder: '#fecaca'
        }
      },
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', 'Inter', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
      },
      boxShadow: {
        'card': '0 1px 3px 0 rgb(0 0 0 / 0.05), 0 1px 2px -1px rgb(0 0 0 / 0.05)',
        'card-hover': '0 4px 6px -1px rgb(0 0 0 / 0.07), 0 2px 4px -2px rgb(0 0 0 / 0.07)',
        'subtle': '0 2px 8px rgba(15, 23, 42, 0.04)',
      }
    },
  },
  plugins: [],
}
