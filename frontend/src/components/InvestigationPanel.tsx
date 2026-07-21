import { useState } from 'react'
import {
  Accordion,
  AccordionDetails,
  AccordionSummary,
  Alert,
  Avatar,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Divider,
  LinearProgress,
  Skeleton,
  Stack,
  TextField,
  Typography,
} from '@mui/material'
import ExpandMoreIcon from '@mui/icons-material/ExpandMore'
import SearchIcon from '@mui/icons-material/Search'
import EngineeringOutlinedIcon from '@mui/icons-material/EngineeringOutlined'
import PersonOutlineIcon from '@mui/icons-material/PersonOutline'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { apiErrorMessage, factoryApi } from '../api/client'
import type { InvestigationResult } from '../types'

export function InvestigationPanel({ incidentId }: { incidentId: number }) {
  const queryClient = useQueryClient()
  const [question, setQuestion] = useState('Apa indikasi penyebab mesin berhenti dan bukti apa yang mendukungnya?')
  const [result, setResult] = useState<InvestigationResult | null>(null)

  const history = useQuery({
    queryKey: ['chat-history', incidentId],
    queryFn: () => factoryApi.chatHistory(incidentId),
  })

  const request = useMutation({
    mutationFn: () => factoryApi.investigate(incidentId, question.trim()),
    onSuccess: (data) => {
      setResult(data)
      setQuestion('')
    },
    onSettled: async () => {
      await queryClient.invalidateQueries({ queryKey: ['chat-history', incidentId] })
    },
  })

  const errorDetail = request.isError ? apiErrorMessage(request.error, 'Investigation request failed') : null

  return (
    <Stack spacing={2}>
      <Card>
        <CardContent>
          <Stack direction={{ xs: 'column', sm: 'row' }} justifyContent="space-between" spacing={1}>
            <Box>
              <Typography variant="overline" color="text.secondary">Investigation log</Typography>
              <Typography variant="h2" sx={{ mt: 0.5 }}>Incident review record</Typography>
            </Box>
            <Chip size="small" label="SQLite memory active" variant="outlined" color="success" />
          </Stack>

          <Divider sx={{ my: 2 }} />

          {history.isLoading && <Stack spacing={1}><Skeleton height={72} /><Skeleton height={72} /></Stack>}
          {history.isError && <Alert severity="error">Could not load the saved investigation history.</Alert>}
          {history.data?.length === 0 && (
            <Box sx={{ py: 3, textAlign: 'center' }}>
              <Typography color="text.secondary">No investigation notes have been recorded for this incident.</Typography>
            </Box>
          )}

          <Stack spacing={1.25} sx={{ maxHeight: 430, overflowY: 'auto', pr: 0.5 }}>
            {history.data?.map((message) => {
              const isOperator = message.role === 'user'
              return (
                <Box
                  key={message.id}
                  sx={{
                    border: '1px solid',
                    borderColor: 'divider',
                    borderLeftWidth: 3,
                    borderLeftColor: isOperator ? 'primary.main' : 'warning.main',
                    borderRadius: 1,
                    p: 1.5,
                    bgcolor: isOperator ? 'transparent' : 'rgba(191, 139, 58, 0.045)',
                  }}
                >
                  <Stack direction="row" spacing={1.25} alignItems="flex-start">
                    <Avatar
                      sx={{
                        width: 30,
                        height: 30,
                        bgcolor: isOperator ? 'primary.main' : 'warning.dark',
                      }}
                    >
                      {isOperator ? <PersonOutlineIcon fontSize="small" /> : <EngineeringOutlinedIcon fontSize="small" />}
                    </Avatar>
                    <Box sx={{ minWidth: 0, flex: 1 }}>
                      <Stack direction={{ xs: 'column', sm: 'row' }} justifyContent="space-between" spacing={0.5}>
                        <Typography variant="caption" fontWeight={700} sx={{ letterSpacing: 0.7 }}>
                          {isOperator ? 'ENGINEER QUERY' : 'EVIDENCE ASSESSMENT'}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          {new Date(message.created_at).toLocaleString()}
                        </Typography>
                      </Stack>
                      <Typography variant="body2" sx={{ mt: 0.75, whiteSpace: 'pre-wrap', lineHeight: 1.65 }}>
                        {message.content}
                      </Typography>
                      {!isOperator && message.confidence !== null && (
                        <Stack direction="row" spacing={1} sx={{ mt: 1 }} flexWrap="wrap" useFlexGap>
                          <Chip size="small" label={`${Math.round(message.confidence * 100)}% confidence`} variant="outlined" />
                          <Chip size="small" label={`${message.citations.length} sources`} variant="outlined" />
                        </Stack>
                      )}
                    </Box>
                  </Stack>
                </Box>
              )
            })}
          </Stack>
        </CardContent>
      </Card>

      <Card>
        <CardContent>
          <Typography variant="overline" color="text.secondary">New investigation query</Typography>
          <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1.5} sx={{ mt: 1 }}>
            <TextField
              fullWidth
              multiline
              minRows={2}
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Ask a follow-up about the incident evidence"
              onKeyDown={(event) => {
                if (event.key === 'Enter' && !event.shiftKey && question.trim().length >= 3 && !request.isPending) {
                  event.preventDefault()
                  request.mutate()
                }
              }}
            />
            <Button
              variant="contained"
              startIcon={request.isPending ? <CircularProgress size={17} /> : <SearchIcon />}
              disabled={request.isPending || question.trim().length < 3}
              onClick={() => request.mutate()}
              sx={{ minWidth: 145 }}
            >
              Investigate
            </Button>
          </Stack>
          {request.isPending && <LinearProgress sx={{ mt: 1.5 }} />}
          {request.isError && (
            <Alert severity="error" sx={{ mt: 1.5 }}>
              {errorDetail}
            </Alert>
          )}
        </CardContent>
      </Card>

      {result && (
        <Card>
          <CardContent>
            <Stack direction={{ xs: 'column', sm: 'row' }} justifyContent="space-between" spacing={1}>
              <Box>
                <Typography variant="overline" color="text.secondary">Latest assessment</Typography>
                <Typography variant="h2" sx={{ mt: 0.5 }}>Evidence review</Typography>
              </Box>
              <Stack direction="row" spacing={1} alignItems="center" flexWrap="wrap" useFlexGap>
                <Chip size="small" label={`${Math.round(result.confidence * 100)}% confidence`} color="warning" variant="outlined" />
                <Chip size="small" label={result.mode.replaceAll('_', ' ')} variant="outlined" />
              </Stack>
            </Stack>
            <Typography sx={{ mt: 2, lineHeight: 1.7 }}>{result.answer}</Typography>
            <Divider sx={{ my: 2.5 }} />
            <Typography variant="h3" sx={{ mb: 1 }}>Findings</Typography>
            <Stack spacing={1}>
              {result.findings.map((finding, index) => (
                <Box key={`${finding.title}-${index}`} sx={{ borderLeft: '3px solid', borderColor: 'primary.main', pl: 1.5, py: 0.5 }}>
                  <Stack direction="row" spacing={1} alignItems="center">
                    <Typography fontWeight={700}>{finding.title}</Typography>
                    <Chip size="small" label={finding.support} variant="outlined" />
                  </Stack>
                  <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>{finding.detail}</Typography>
                </Box>
              ))}
            </Stack>

            {(result.missing_information.length > 0 || result.verification_steps.length > 0) && <Divider sx={{ my: 2.5 }} />}
            <Stack direction={{ xs: 'column', md: 'row' }} spacing={3}>
              {result.missing_information.length > 0 && (
                <Box flex={1}>
                  <Typography variant="h3">Missing information</Typography>
                  {result.missing_information.map((item) => <Typography key={item} variant="body2" color="text.secondary" sx={{ mt: 1 }}>— {item}</Typography>)}
                </Box>
              )}
              {result.verification_steps.length > 0 && (
                <Box flex={1}>
                  <Typography variant="h3">Verification steps</Typography>
                  {result.verification_steps.map((item) => <Typography key={item} variant="body2" color="text.secondary" sx={{ mt: 1 }}>— {item}</Typography>)}
                </Box>
              )}
            </Stack>

            <Divider sx={{ my: 2.5 }} />
            <Typography variant="h3" sx={{ mb: 1 }}>Traceable sources</Typography>
            {result.citations.map((citation) => (
              <Accordion key={`${citation.evidence_id}-${citation.locator}`} disableGutters elevation={0} sx={{ bgcolor: 'transparent', borderTop: '1px solid', borderColor: 'divider', '&:before': { display: 'none' } }}>
                <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                  <Stack direction={{ xs: 'column', sm: 'row' }} width="100%" justifyContent="space-between" spacing={1} pr={1}>
                    <Typography fontWeight={650}>{citation.filename}</Typography>
                    <Typography variant="caption" color="text.secondary">{citation.locator} · relevance {citation.score.toFixed(3)}</Typography>
                  </Stack>
                </AccordionSummary>
                <AccordionDetails>
                  <Typography variant="body2" color="text.secondary">{citation.excerpt}</Typography>
                </AccordionDetails>
              </Accordion>
            ))}
          </CardContent>
        </Card>
      )}
    </Stack>
  )
}
