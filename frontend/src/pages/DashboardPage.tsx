import { Alert, Box, Card, CardContent, Grid, Skeleton, Stack, Typography } from '@mui/material'
import PrecisionManufacturingOutlinedIcon from '@mui/icons-material/PrecisionManufacturingOutlined'
import ReportProblemOutlinedIcon from '@mui/icons-material/ReportProblemOutlined'
import WarningAmberOutlinedIcon from '@mui/icons-material/WarningAmberOutlined'
import FolderOutlinedIcon from '@mui/icons-material/FolderOutlined'
import { useQuery } from '@tanstack/react-query'
import { factoryApi } from '../api/client'
import { MetricCard } from '../components/MetricCard'
import { StatusChip } from '../components/StatusChip'
import { SensorChart } from '../components/SensorChart'

export function DashboardPage() {
  const stats = useQuery({ queryKey: ['stats'], queryFn: factoryApi.stats })
  const incidents = useQuery({ queryKey: ['incidents'], queryFn: factoryApi.incidents })

  if (stats.isError || incidents.isError) return <Alert severity="error">Backend is not reachable. Start the FastAPI service on port 8000.</Alert>

  return (
    <Stack spacing={3}>
      <Box>
        <Typography variant="overline" color="primary.main">Plant operations</Typography>
        <Typography variant="h1">Maintenance overview</Typography>
        <Typography color="text.secondary" sx={{ mt: 1 }}>Assets, incident workload, and indexed evidence in one operational workspace.</Typography>
      </Box>

      <Grid container spacing={2}>
        {stats.data ? (
          <>
            <Grid size={{ xs: 12, sm: 6, xl: 3 }}><MetricCard label="Assets" value={stats.data.assets} icon={<PrecisionManufacturingOutlinedIcon fontSize="large" />} detail="Registered plant equipment" /></Grid>
            <Grid size={{ xs: 12, sm: 6, xl: 3 }}><MetricCard label="Open incidents" value={stats.data.open_incidents} icon={<ReportProblemOutlinedIcon fontSize="large" />} detail="Awaiting resolution" /></Grid>
            <Grid size={{ xs: 12, sm: 6, xl: 3 }}><MetricCard label="Critical" value={stats.data.critical_incidents} icon={<WarningAmberOutlinedIcon fontSize="large" />} detail="Immediate review required" /></Grid>
            <Grid size={{ xs: 12, sm: 6, xl: 3 }}><MetricCard label="Evidence" value={stats.data.evidence_items} icon={<FolderOutlinedIcon fontSize="large" />} detail={`${stats.data.processed_evidence} fully indexed`} /></Grid>
          </>
        ) : Array.from({ length: 4 }).map((_, i) => <Grid key={i} size={{ xs: 12, sm: 6, xl: 3 }}><Skeleton variant="rounded" height={170} /></Grid>)}
      </Grid>

      <Grid container spacing={2}>
        <Grid size={{ xs: 12, lg: 7 }}>
          <Card><CardContent><SensorChart /></CardContent></Card>
        </Grid>
        <Grid size={{ xs: 12, lg: 5 }}>
          <Card sx={{ height: '100%' }}>
            <CardContent>
              <Typography variant="h2">Recent incidents</Typography>
              <Stack spacing={1.5} sx={{ mt: 2 }}>
                {incidents.data?.slice(0, 5).map((incident) => (
                  <Box key={incident.id} component="a" href={`/incidents/${incident.id}`} sx={{ textDecoration: 'none', color: 'inherit', border: '1px solid', borderColor: 'divider', borderRadius: 1, p: 1.5, '&:hover': { borderColor: 'primary.main' } }}>
                    <Stack direction="row" justifyContent="space-between" spacing={1}>
                      <Box>
                        <Typography variant="body2" fontWeight={700}>{incident.incident_code}</Typography>
                        <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>{incident.title}</Typography>
                      </Box>
                      <StatusChip value={incident.severity} />
                    </Stack>
                  </Box>
                ))}
              </Stack>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Stack>
  )
}
