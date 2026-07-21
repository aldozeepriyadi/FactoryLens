import { Chip } from '@mui/material'

const colorMap: Record<string, 'default' | 'success' | 'warning' | 'error' | 'info'> = {
  operational: 'success',
  ready: 'success',
  resolved: 'success',
  investigating: 'warning',
  investigation: 'warning',
  processing: 'info',
  ready_limited: 'info',
  critical: 'error',
  high: 'error',
  failed: 'error',
  offline: 'default',
}

export function StatusChip({ value }: { value: string }) {
  return <Chip size="small" label={value.replaceAll('_', ' ')} color={colorMap[value] ?? 'default'} variant="outlined" />
}
