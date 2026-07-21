import type { ReactNode } from 'react'
import { Box, Card, CardContent, Stack, Typography } from '@mui/material'

interface MetricCardProps {
  label: string
  value: string | number
  icon: ReactNode
  detail: string
}

export function MetricCard({ label, value, icon, detail }: MetricCardProps) {
  return (
    <Card sx={{ height: '100%' }}>
      <CardContent>
        <Stack direction="row" alignItems="flex-start" justifyContent="space-between" spacing={2}>
          <Box>
            <Typography variant="overline" color="text.secondary">{label}</Typography>
            <Typography variant="h1" sx={{ mt: 0.5 }}>{value}</Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>{detail}</Typography>
          </Box>
          <Box sx={{ color: 'primary.main', display: 'grid', placeItems: 'center', mt: 0.5 }}>{icon}</Box>
        </Stack>
      </CardContent>
    </Card>
  )
}
