export type AssetStatus = 'operational' | 'investigation' | 'maintenance' | 'offline'
export type Severity = 'low' | 'medium' | 'high' | 'critical'

export interface Asset {
  id: number
  code: string
  name: string
  location: string
  asset_type: string
  status: AssetStatus | string
  last_service_date: string | null
  created_at: string
}

export interface Incident {
  id: number
  incident_code: string
  asset_id: number
  title: string
  severity: Severity | string
  status: string
  occurred_at: string
  description: string
  created_at: string
  asset?: Asset
}

export interface Evidence {
  id: number
  asset_id: number
  incident_id: number | null
  filename: string
  mime_type: string
  modality: 'document' | 'tabular' | 'image' | 'audio' | string
  status: string
  file_size: number
  metadata: Record<string, unknown>
  error_message?: string | null
  created_at: string
}

export interface Citation {
  evidence_id: number
  filename: string
  modality: string
  locator: string
  excerpt: string
  score: number
}

export interface Finding {
  title: string
  detail: string
  support: string
}

export interface InvestigationResult {
  answer: string
  confidence: number
  findings: Finding[]
  missing_information: string[]
  verification_steps: string[]
  citations: Citation[]
  mode: string
}

export interface ConversationMessage {
  id: number
  incident_id: number
  role: 'user' | 'assistant' | string
  content: string
  citations: Citation[]
  confidence: number | null
  created_at: string
}

export interface DashboardStats {
  assets: number
  open_incidents: number
  critical_incidents: number
  evidence_items: number
  processed_evidence: number
}

export interface SensorPoint {
  timestamp: string
  temperature?: number | null
  vibration?: number | null
  current?: number | null
  rpm?: number | null
}
