import { alpha, createTheme } from '@mui/material/styles'

const graphite = '#161B1F'
const panel = '#20272C'
const steel = '#586770'
const amber = '#E7A42B'
const blue = '#4C829B'

export const theme = createTheme({
  palette: {
    mode: 'dark',
    primary: { main: amber, contrastText: '#171717' },
    secondary: { main: blue },
    background: { default: '#111518', paper: panel },
    text: { primary: '#EEF2F3', secondary: '#AAB4B9' },
    divider: alpha('#CFD8DC', 0.12),
    error: { main: '#D95C5C' },
    warning: { main: amber },
    success: { main: '#62A77B' },
    info: { main: blue },
  },
  typography: {
    fontFamily: 'Inter, "IBM Plex Sans", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
    h1: { fontSize: '2rem', fontWeight: 650, letterSpacing: '-0.03em' },
    h2: { fontSize: '1.35rem', fontWeight: 650, letterSpacing: '-0.02em' },
    h3: { fontSize: '1rem', fontWeight: 650 },
    button: { textTransform: 'none', fontWeight: 650 },
    overline: { letterSpacing: '0.12em', fontWeight: 700 },
  },
  shape: { borderRadius: 8 },
  components: {
    MuiCssBaseline: {
      styleOverrides: {
        body: {
          backgroundColor: '#111518',
          backgroundImage: `linear-gradient(${alpha('#FFFFFF', 0.018)} 1px, transparent 1px), linear-gradient(90deg, ${alpha('#FFFFFF', 0.018)} 1px, transparent 1px)`,
          backgroundSize: '32px 32px',
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          backgroundImage: 'none',
          border: `1px solid ${alpha('#FFFFFF', 0.09)}`,
          boxShadow: '0 16px 40px rgba(0,0,0,0.14)',
        },
      },
    },
    MuiPaper: { styleOverrides: { root: { backgroundImage: 'none' } } },
    MuiButton: { styleOverrides: { root: { borderRadius: 6 } } },
    MuiChip: { styleOverrides: { root: { borderRadius: 4 } } },
    MuiTableCell: { styleOverrides: { root: { borderColor: alpha('#FFFFFF', 0.08) } } },
    MuiDrawer: {
      styleOverrides: {
        paper: {
          backgroundColor: graphite,
          backgroundImage: 'none',
          borderRight: `1px solid ${alpha('#FFFFFF', 0.08)}`,
        },
      },
    },
  },
})
