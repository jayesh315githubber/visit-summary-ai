import { useState } from 'react';

const PATIENTS = [
  { id: 'patient_001', name: 'Jane Doe — Diabetes / Hypertension Follow-up' },
];

const SAMPLE_MESSAGE = 'Generate a pre-visit clinical summary';

interface TranscriptInputProps {
  onSubmit: (patientId: string, transcript: string, userMessage: string) => void;
  loading: boolean;
}

export function TranscriptInput({ onSubmit, loading }: TranscriptInputProps) {
  const [patientId, setPatientId] = useState('patient_001');
  const [transcript, setTranscript] = useState('');
  const [userMessage] = useState(SAMPLE_MESSAGE);

  const charCount = transcript.length;
  const maxChars = 50_000;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!transcript.trim()) return;
    onSubmit(patientId, transcript, userMessage);
  };

  const loadSample = async () => {
    const res = await fetch('/sample_transcript.txt');
    const text = await res.text();
    setTranscript(text);
  };

  return (
    <form onSubmit={handleSubmit} style={styles.form}>
      <div style={styles.field}>
        <label style={styles.label}>Patient</label>
        <select
          value={patientId}
          onChange={e => setPatientId(e.target.value)}
          style={styles.select}
        >
          {PATIENTS.map(p => (
            <option key={p.id} value={p.id}>{p.name}</option>
          ))}
        </select>
      </div>

      <div style={styles.field}>
        <div style={styles.labelRow}>
          <label style={styles.label}>Session Transcript</label>
          <button type="button" onClick={loadSample} style={styles.linkBtn}>
            Load sample transcript
          </button>
        </div>
        <textarea
          value={transcript}
          onChange={e => setTranscript(e.target.value)}
          placeholder="Paste the doctor-patient conversation transcript here..."
          rows={12}
          style={styles.textarea}
          maxLength={maxChars}
        />
        <p style={styles.charCount}>
          {charCount.toLocaleString()} / {maxChars.toLocaleString()} characters
        </p>
      </div>

      <button
        type="submit"
        disabled={loading || !transcript.trim()}
        style={{ ...styles.btn, opacity: loading || !transcript.trim() ? 0.6 : 1 }}
      >
        {loading ? '⏳ Generating...' : '🔄 Generate Clinical Summary'}
      </button>
    </form>
  );
}

const styles: Record<string, React.CSSProperties> = {
  form: { display: 'flex', flexDirection: 'column', gap: 20 },
  field: { display: 'flex', flexDirection: 'column', gap: 6 },
  label: { fontSize: 14, fontWeight: 600, color: '#374151' },
  labelRow: { display: 'flex', justifyContent: 'space-between', alignItems: 'center' },
  select: { padding: '10px 12px', borderRadius: 8, border: '1px solid #d1d5db', fontSize: 14, background: '#fff' },
  textarea: { padding: '12px', borderRadius: 8, border: '1px solid #d1d5db', fontSize: 14, resize: 'vertical', fontFamily: 'monospace', lineHeight: 1.6 },
  charCount: { fontSize: 12, color: '#94a3b8', textAlign: 'right' },
  btn: { padding: '12px 24px', background: '#2563eb', color: '#fff', border: 'none', borderRadius: 8, fontSize: 15, fontWeight: 600, cursor: 'pointer', transition: 'opacity 0.2s' },
  linkBtn: { background: 'none', border: 'none', color: '#2563eb', fontSize: 13, cursor: 'pointer', textDecoration: 'underline', padding: 0 },
};
