import { Alert, Box, Card, CardContent, Grid, Skeleton, Stack, Typography } from '@mui/material'
import ReportProblemOutlinedIcon from '@mui/icons-material/ReportProblemOutlined'
import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { factoryApi } from '../api/client'
import { StatusChip } from '../components/StatusChip'
import { EvidenceUploader } from '../components/EvidenceUploader'
import { EvidenceTable } from '../components/EvidenceTable'
import { InvestigationPanel } from '../components/InvestigationPanel'
import { SensorChart } from '../components/SensorChart'

export function IncidentWorkspacePage() {
  const incidentId = Number(useParams().incidentId)
  const incident = useQuery({ queryKey: ['incident', incidentId], queryFn: () => factoryApi.incident(incidentId), enabled: Number.isFinite(incidentId) })
  const evidence = useQuery({ queryKey: ['evidence', incidentId], queryFn: () => factoryApi.evidence(incidentId), enabled: Number.isFinite(incidentId) })

  if (!Number.isFinite(incidentId)) return <Alert severity="error">Invalid incident id.</Alert>
  if (incident.isError || evidence.isError) return <Alert severity="error">Could not load the incident workspace.</Alert>
  if (!incident.data) return <Skeleton variant="rounded" height={400} />

  return (
    <Stack spacing={2.5}>
      <Card>
        <CardContent>
          <Stack direction={{ xs: 'column', md: 'row' }} justifyContent="space-between" spacing={2}>
            <Stack direction="row" spacing={1.5} alignItems="flex-start">
              <Box sx={{ width: 42, height: 42, borderRadius: 1, bgcolor: 'rgba(217,92,92,0.12)', color: 'error.main', display: 'grid', placeItems: 'center' }}><ReportProblemOutlinedIcon /></Box>
              <Box>
                <Typography variant="overline" color="text.secondary">{incident.data.incident_code}</Typography>
                <Typography variant="h1">{incident.data.title}</Typography>
                <Typography color="text.secondary" sx={{ mt: 0.75 }}>{incident.data.asset?.name} · {incident.data.asset?.location}</Typography>
              </Box>
            </Stack>
            <Stack direction="row" spacing={1} alignItems="center"><StatusChip value={incident.data.severity} /><StatusChip value={incident.data.status} /></Stack>
          </Stack>
        </CardContent>
      </Card>

      <Grid container spacing={2} alignItems="flex-start">
        <Grid size={{ xs: 12, lg: 4 }}>
          <Stack spacing={2}>
            <Card><CardContent><Typography variant="h2">Evidence register</Typography><Typography variant="body2" color="text.secondary" sx={{ mt: 0.5, mb: 2 }}>Files scoped to this incident.</Typography><EvidenceUploader assetId={incident.data.asset_id} incidentId={incidentId} /><Box sx={{ mt: 2 }}><EvidenceTable rows={evidence.data ?? []} compact /></Box></CardContent></Card>
            <Card><CardContent><SensorChart incidentId={incidentId} /></CardContent></Card>
          </Stack>
        </Grid>
        <Grid size={{ xs: 12, lg: 8 }}><InvestigationPanel incidentId={incidentId} /></Grid>
      </Grid>
    </Stack>
  )
}
