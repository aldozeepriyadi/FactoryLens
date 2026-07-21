import axios from 'axios'
import type { Asset, ConversationMessage, DashboardStats, Evidence, Incident, InvestigationResult, SensorPoint } from '../types'


export function apiErrorMessage(error: unknown, fallback = 'Request failed'): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail
    if (typeof detail === 'string' && detail.trim()) return detail
    if (Array.isArray(detail)) {
      return detail
        .map((item) => item?.msg ?? JSON.stringify(item))
        .filter(Boolean)
        .join('; ') || fallback
    }
    if (detail && typeof detail === 'object') return JSON.stringify(detail)
    return error.message || fallback
  }
  return error instanceof Error ? error.message : fallback
}

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? 'http://localhost:8000/api',
  timeout: 120_000,
})

export const factoryApi = {
  health: async () => (await api.get('/health')).data,
  stats: async (): Promise<DashboardStats> => (await api.get('/dashboard/stats')).data,
  assets: async (): Promise<Asset[]> => (await api.get('/assets')).data,
  incidents: async (): Promise<Incident[]> => (await api.get('/incidents')).data,
  incident: async (id: number): Promise<Incident> => (await api.get(`/incidents/${id}`)).data,
  sensorSeries: async (id: number): Promise<SensorPoint[]> => (await api.get(`/incidents/${id}/sensor-series`)).data,
  evidence: async (incidentId?: number): Promise<Evidence[]> =>
    (await api.get('/evidence', { params: incidentId ? { incident_id: incidentId } : undefined })).data,
  uploadEvidence: async (assetId: number, incidentId: number, file: File): Promise<Evidence> => {
    const form = new FormData()
    form.append('asset_id', String(assetId))
    form.append('incident_id', String(incidentId))
    form.append('file', file)
    return (await api.post('/evidence/upload', form)).data
  },
  chatHistory: async (incidentId: number): Promise<ConversationMessage[]> =>
    (await api.get(`/chat/history/${incidentId}`)).data,
  investigate: async (incidentId: number, question: string): Promise<InvestigationResult> =>
    (await api.post('/chat', { incident_id: incidentId, question, top_k: 5 })).data,
  evidenceDownloadUrl: (id: number) => `${api.defaults.baseURL}/evidence/${id}/download`,
}
