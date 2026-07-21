import { Alert, Card, CardContent, Stack, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Typography } from '@mui/material'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { factoryApi } from '../api/client'
import { StatusChip } from '../components/StatusChip'

export function IncidentsPage() {
  const query = useQuery({ queryKey: ['incidents'], queryFn: factoryApi.incidents })
  if (query.isError) return <Alert severity="error">Could not load incidents.</Alert>
  return (
    <Stack spacing={3}>
      <div><Typography variant="overline" color="primary.main">Event register</Typography><Typography variant="h1">Maintenance incidents</Typography></div>
      <Card><CardContent sx={{ p: 0, '&:last-child': { pb: 0 } }}>
        <TableContainer>
          <Table>
            <TableHead><TableRow><TableCell>Incident</TableCell><TableCell>Asset</TableCell><TableCell>Occurred</TableCell><TableCell>Severity</TableCell><TableCell>Status</TableCell></TableRow></TableHead>
            <TableBody>
              {query.data?.map((incident) => (
                <TableRow key={incident.id} hover component={Link} to={`/incidents/${incident.id}`} sx={{ textDecoration: 'none', cursor: 'pointer' }}>
                  <TableCell><Typography fontWeight={700}>{incident.incident_code}</Typography><Typography variant="caption" color="text.secondary">{incident.title}</Typography></TableCell>
                  <TableCell>{incident.asset?.name ?? incident.asset_id}</TableCell>
                  <TableCell>{new Date(incident.occurred_at).toLocaleString()}</TableCell>
                  <TableCell><StatusChip value={incident.severity} /></TableCell>
                  <TableCell><StatusChip value={incident.status} /></TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </CardContent></Card>
    </Stack>
  )
}
