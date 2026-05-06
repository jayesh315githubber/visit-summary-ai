export interface SummaryRequest {
  patient_id: string;
  transcript: string;
  user_message: string;
}

export interface SummaryResponse {
  session_id: string;
  intent: string;
  entities: {
    diagnoses: string[];
    medications: Array<{ name: string; dose?: string; frequency?: string }>;
    symptoms: string[];
    tests: string[];
    procedures: string[];
    vitals: string[];
  } | null;
  soap_note: string;
  is_complete: boolean;
  retry_count: number;
  error: string | null;
}

export type StepStatus = 'idle' | 'running' | 'done' | 'error';

export interface GraphStep {
  label: string;
  status: StepStatus;
}
