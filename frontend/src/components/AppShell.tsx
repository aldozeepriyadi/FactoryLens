import { useState } from 'react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'
import {
  AppBar,
  Box,
  Divider,
  Drawer,
  IconButton,
  List,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Stack,
  Toolbar,
  Typography,
  useMediaQuery,
} from '@mui/material'
import { useTheme } from '@mui/material/styles'
import DashboardOutlinedIcon from '@mui/icons-material/DashboardOutlined'
import PrecisionManufacturingOutlinedIcon from '@mui/icons-material/PrecisionManufacturingOutlined'
import ReportProblemOutlinedIcon from '@mui/icons-material/ReportProblemOutlined'
import FolderOutlinedIcon from '@mui/icons-material/FolderOutlined'
import MenuIcon from '@mui/icons-material/Menu'
import FactoryOutlinedIcon from '@mui/icons-material/FactoryOutlined'

const drawerWidth = 248
const nav = [
  { label: 'Overview', path: '/', icon: <DashboardOutlinedIcon /> },
  { label: 'Assets', path: '/assets', icon: <PrecisionManufacturingOutlinedIcon /> },
  { label: 'Incidents', path: '/incidents', icon: <ReportProblemOutlinedIcon /> },
  { label: 'Knowledge Base', path: '/knowledge', icon: <FolderOutlinedIcon /> },
]

export function AppShell() {
  const [mobileOpen, setMobileOpen] = useState(false)
  const theme = useTheme()
  const desktop = useMediaQuery(theme.breakpoints.up('md'))
  const location = useLocation()
  const current = nav.find((item) => item.path === location.pathname)?.label ?? 'Incident Workspace'

  const content = (
    <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      <Toolbar sx={{ minHeight: 76 }}>
        <Stack direction="row" spacing={1.5} alignItems="center">
          <Box sx={{ width: 38, height: 38, bgcolor: 'primary.main', color: 'primary.contrastText', display: 'grid', placeItems: 'center', borderRadius: 1 }}>
            <FactoryOutlinedIcon />
          </Box>
          <Box>
            <Typography fontWeight={750} letterSpacing="-0.02em">FactoryLens</Typography>
            <Typography variant="caption" color="text.secondary">Maintenance operations</Typography>
          </Box>
        </Stack>
      </Toolbar>
      <Divider />
      <List sx={{ px: 1.5, py: 2 }}>
        {nav.map((item) => (
          <ListItemButton
            key={item.path}
            component={NavLink}
            to={item.path}
            end={item.path === '/'}
            onClick={() => setMobileOpen(false)}
            sx={{
              mb: 0.75,
              borderRadius: 1,
              '&.active': { bgcolor: 'rgba(231,164,43,0.13)', color: 'primary.main' },
            }}
          >
            <ListItemIcon sx={{ color: 'inherit', minWidth: 40 }}>{item.icon}</ListItemIcon>
            <ListItemText primary={item.label} primaryTypographyProps={{ fontWeight: 600 }} />
          </ListItemButton>
        ))}
      </List>
      <Box sx={{ mt: 'auto', p: 2 }}>
        <Box sx={{ border: '1px solid', borderColor: 'divider', borderRadius: 1, p: 1.5 }}>
          <Typography variant="overline" color="text.secondary">System mode</Typography>
          <Typography variant="body2">Evidence-grounded investigation</Typography>
        </Box>
      </Box>
    </Box>
  )

  return (
    <Box sx={{ display: 'flex', minHeight: '100vh' }}>
      <AppBar position="fixed" color="transparent" elevation={0} sx={{ ml: { md: `${drawerWidth}px` }, width: { md: `calc(100% - ${drawerWidth}px)` }, borderBottom: '1px solid', borderColor: 'divider', backdropFilter: 'blur(12px)', bgcolor: 'rgba(17,21,24,0.86)' }}>
        <Toolbar>
          {!desktop && <IconButton edge="start" onClick={() => setMobileOpen(true)} sx={{ mr: 1 }}><MenuIcon /></IconButton>}
          <Typography variant="h3">{current}</Typography>
          <Box sx={{ ml: 'auto' }}>
            <Typography variant="caption" color="text.secondary">Plant A · Shift B</Typography>
          </Box>
        </Toolbar>
      </AppBar>
      <Drawer variant={desktop ? 'permanent' : 'temporary'} open={desktop || mobileOpen} onClose={() => setMobileOpen(false)} ModalProps={{ keepMounted: true }} sx={{ '& .MuiDrawer-paper': { width: drawerWidth, boxSizing: 'border-box' } }}>
        {content}
      </Drawer>
      <Box component="main" sx={{ flexGrow: 1, minWidth: 0, pt: 8, px: { xs: 2, sm: 3, lg: 4 }, pb: 4, ml: { md: `${drawerWidth}px` } }}>
        <Box sx={{ maxWidth: 1500, mx: 'auto' }}><Outlet /></Box>
      </Box>
    </Box>
  )
}
