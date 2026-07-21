import { useRef, useState } from 'react'
import { Alert, Box, Button, LinearProgress, Stack, Typography } from '@mui/material'
import UploadFileOutlinedIcon from '@mui/icons-material/UploadFileOutlined'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { apiErrorMessage, factoryApi } from '../api/client'

export function EvidenceUploader({ assetId, incidentId }: { assetId: number; incidentId: number }) {
  const inputRef = useRef<HTMLInputElement>(null)
  const [error, setError] = useState<string | null>(null)
  const queryClient = useQueryClient()
  const upload = useMutation({
    mutationFn: (file: File) => factoryApi.uploadEvidence(assetId, incidentId, file),
    onSuccess: (data) => {
      setError(
        data.status === 'failed'
          ? `File tersimpan, tetapi indexing gagal: ${data.error_message ?? 'unknown processing error'}`
          : null,
      )
      void queryClient.invalidateQueries({ queryKey: ['evidence', incidentId] })
      void queryClient.invalidateQueries({ queryKey: ['stats'] })
    },
    onError: (reason) => setError(apiErrorMessage(reason, 'Upload failed')),
  })

  return (
    <Box>
      <input
        ref={inputRef}
        hidden
        type="file"
        accept=".pdf,.csv,.txt,.md,.png,.jpg,.jpeg,.webp,.mp3,.wav,.m4a,.ogg,.flac"
        onChange={(event) => {
          const file = event.target.files?.[0]
          if (file) upload.mutate(file)
          event.target.value = ''
        }}
      />
      <Button fullWidth variant="outlined" startIcon={<UploadFileOutlinedIcon />} onClick={() => inputRef.current?.click()} disabled={upload.isPending}>
        Add evidence
      </Button>
      {upload.isPending && <LinearProgress sx={{ mt: 1 }} />}
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 1 }}>
        PDF, CSV, image, audio, or text · max 30 MB
      </Typography>
      {error && <Alert severity="error" sx={{ mt: 1 }}>{error}</Alert>}
    </Box>
  )
}
