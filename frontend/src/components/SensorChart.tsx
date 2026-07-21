import { Box, Skeleton, Typography, useTheme } from '@mui/material'
import { useQuery } from '@tanstack/react-query'
import { CartesianGrid, Legend, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { factoryApi } from '../api/client'
import type { SensorPoint } from '../types'

const fallback: SensorPoint[] = [
  { timestamp: '13:30', temperature: 68, vibration: 2.4 },
  { timestamp: '13:35', temperature: 70, vibration: 2.7 },
  { timestamp: '13:40', temperature: 73, vibration: 3.1 },
  { timestamp: '13:45', temperature: 78, vibration: 3.8 },
  { timestamp: '13:50', temperature: 84, vibration: 4.9 },
  { timestamp: '13:55', temperature: 89, vibration: 6.1 },
  { timestamp: '14:00', temperature: 91, vibration: 7.2 },
  { timestamp: '14:05', temperature: 0, vibration: 0 },
]

function formatPoints(points: SensorPoint[]) {
  const sampled = points.length > 80 ? points.filter((_, index) => index % Math.ceil(points.length / 80) === 0) : points
  return sampled.map((point) => ({
    ...point,
    time: point.timestamp.includes('T') ? point.timestamp.split('T')[1]?.slice(0, 5) : point.timestamp.slice(0, 5),
  }))
}

export function SensorChart({ incidentId }: { incidentId?: number }) {
  const theme = useTheme()
  const query = useQuery({
    queryKey: ['sensor-series', incidentId],
    queryFn: () => factoryApi.sensorSeries(incidentId!),
    enabled: Boolean(incidentId),
  })
  if (query.isLoading) return <Skeleton variant="rounded" height={270} />
  const data = formatPoints(query.data?.length ? query.data : fallback)

  return (
    <Box sx={{ height: 290 }}>
      <Typography variant="h3" sx={{ mb: 2 }}>Pre-stop sensor timeline</Typography>
      <ResponsiveContainer width="100%" height="90%">
        <LineChart data={data} margin={{ top: 5, right: 12, left: -20, bottom: 0 }}>
          <CartesianGrid stroke={theme.palette.divider} strokeDasharray="3 3" />
          <XAxis dataKey="time" stroke={theme.palette.text.secondary} fontSize={12} minTickGap={22} />
          <YAxis yAxisId="left" stroke={theme.palette.text.secondary} fontSize={12} />
          <YAxis yAxisId="right" orientation="right" stroke={theme.palette.text.secondary} fontSize={12} />
          <Tooltip contentStyle={{ background: theme.palette.background.paper, border: `1px solid ${theme.palette.divider}` }} />
          <Legend />
          <ReferenceLine yAxisId="left" y={85} label="Temp threshold" stroke={theme.palette.warning.main} strokeDasharray="5 5" />
          <Line yAxisId="left" type="monotone" dataKey="temperature" name="Temperature °C" stroke={theme.palette.warning.main} strokeWidth={2.4} dot={false} connectNulls />
          <Line yAxisId="right" type="monotone" dataKey="vibration" name="Vibration mm/s" stroke={theme.palette.info.main} strokeWidth={2.4} dot={false} connectNulls />
        </LineChart>
      </ResponsiveContainer>
    </Box>
  )
}
