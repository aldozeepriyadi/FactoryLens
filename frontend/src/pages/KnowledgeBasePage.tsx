import { Alert, Card, CardContent, Stack, Typography } from '@mui/material'
import { useQuery } from '@tanstack/react-query'
import { factoryApi } from '../api/client'
import { EvidenceTable } from '../components/EvidenceTable'

export function KnowledgeBasePage() {
  const query = useQuery({ queryKey: ['evidence'], queryFn: () => factoryApi.evidence() })
  if (query.isError) return <Alert severity="error">Could not load the evidence index.</Alert>
  return (
    <Stack spacing={3}>
      <div><Typography variant="overline" color="primary.main">Document control</Typography><Typography variant="h1">Knowledge base</Typography><Typography color="text.secondary" sx={{ mt: 1 }}>Trace every retrieved statement back to an original file.</Typography></div>
      <Card><CardContent><EvidenceTable rows={query.data ?? []} /></CardContent></Card>
    </Stack>
  )
}
