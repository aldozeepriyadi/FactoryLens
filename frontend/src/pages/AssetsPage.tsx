import { Alert, Card, CardContent, Grid, Skeleton, Stack, Typography } from '@mui/material'
import PrecisionManufacturingOutlinedIcon from '@mui/icons-material/PrecisionManufacturingOutlined'
import PlaceOutlinedIcon from '@mui/icons-material/PlaceOutlined'
import BuildOutlinedIcon from '@mui/icons-material/BuildOutlined'
import { useQuery } from '@tanstack/react-query'
import { factoryApi } from '../api/client'
import { StatusChip } from '../components/StatusChip'

export function AssetsPage() {
  const query = useQuery({ queryKey: ['assets'], queryFn: factoryApi.assets })
  if (query.isError) return <Alert severity="error">Could not load assets.</Alert>
  return (
    <Stack spacing={3}>
      <div><Typography variant="overline" color="primary.main">Asset registry</Typography><Typography variant="h1">Plant equipment</Typography></div>
      <Grid container spacing={2}>
        {query.isLoading && Array.from({ length: 3 }).map((_, i) => <Grid key={i} size={{ xs: 12, md: 6, xl: 4 }}><Skeleton variant="rounded" height={230} /></Grid>)}
        {query.data?.map((asset) => (
          <Grid key={asset.id} size={{ xs: 12, md: 6, xl: 4 }}>
            <Card sx={{ height: '100%' }}><CardContent>
              <Stack direction="row" justifyContent="space-between" spacing={2}>
                <PrecisionManufacturingOutlinedIcon color="primary" fontSize="large" />
                <StatusChip value={asset.status} />
              </Stack>
              <Typography variant="h2" sx={{ mt: 2 }}>{asset.name}</Typography>
              <Typography variant="body2" color="text.secondary">{asset.code}</Typography>
              <Stack spacing={1.2} sx={{ mt: 2.5 }}>
                <Stack direction="row" spacing={1}><PlaceOutlinedIcon fontSize="small" color="disabled" /><Typography variant="body2">{asset.location}</Typography></Stack>
                <Stack direction="row" spacing={1}><BuildOutlinedIcon fontSize="small" color="disabled" /><Typography variant="body2">{asset.asset_type}</Typography></Stack>
                <Typography variant="caption" color="text.secondary">Last service: {asset.last_service_date ?? 'not recorded'}</Typography>
              </Stack>
            </CardContent></Card>
          </Grid>
        ))}
      </Grid>
    </Stack>
  )
}
