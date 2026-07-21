import { Box, IconButton, Stack, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Tooltip, Typography } from '@mui/material'
import OpenInNewIcon from '@mui/icons-material/OpenInNew'
import DescriptionOutlinedIcon from '@mui/icons-material/DescriptionOutlined'
import ImageOutlinedIcon from '@mui/icons-material/ImageOutlined'
import GraphicEqOutlinedIcon from '@mui/icons-material/GraphicEqOutlined'
import TableChartOutlinedIcon from '@mui/icons-material/TableChartOutlined'
import type { Evidence } from '../types'
import { factoryApi } from '../api/client'
import { StatusChip } from './StatusChip'

function modalityIcon(modality: string) {
  if (modality === 'image') return <ImageOutlinedIcon fontSize="small" />
  if (modality === 'audio') return <GraphicEqOutlinedIcon fontSize="small" />
  if (modality === 'tabular') return <TableChartOutlinedIcon fontSize="small" />
  return <DescriptionOutlinedIcon fontSize="small" />
}

export function EvidenceTable({ rows, compact = false }: { rows: Evidence[]; compact?: boolean }) {
  if (!rows.length) return <Typography color="text.secondary">No evidence has been indexed.</Typography>

  return (
    <TableContainer sx={{ maxHeight: compact ? 360 : undefined }}>
      <Table size="small" stickyHeader={compact}>
        <TableHead>
          <TableRow>
            <TableCell>Evidence</TableCell>
            <TableCell>Status</TableCell>
            {!compact && <TableCell>Indexed details</TableCell>}
            <TableCell align="right">Open</TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {rows.map((row) => (
            <TableRow key={row.id} hover>
              <TableCell>
                <Stack direction="row" spacing={1.25} alignItems="center">
                  <Box sx={{ color: 'secondary.main', display: 'grid' }}>{modalityIcon(row.modality)}</Box>
                  <Box sx={{ minWidth: 0 }}>
                    <Typography variant="body2" fontWeight={650} noWrap>{row.filename}</Typography>
                    <Typography variant="caption" color="text.secondary">{row.modality} · {(row.file_size / 1024).toFixed(1)} KB</Typography>
                    {row.error_message && (
                      <Typography variant="caption" color="error.main" display="block" sx={{ maxWidth: 420 }} noWrap title={row.error_message}>
                        {row.error_message}
                      </Typography>
                    )}
                  </Box>
                </Stack>
              </TableCell>
              <TableCell><StatusChip value={row.status} /></TableCell>
              {!compact && <TableCell><Typography variant="caption" color="text.secondary">{Object.keys(row.metadata).slice(0, 3).join(', ') || 'metadata only'}</Typography></TableCell>}
              <TableCell align="right">
                <Tooltip title="Open original file">
                  <IconButton size="small" component="a" href={factoryApi.evidenceDownloadUrl(row.id)} target="_blank" rel="noreferrer"><OpenInNewIcon fontSize="small" /></IconButton>
                </Tooltip>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  )
}
