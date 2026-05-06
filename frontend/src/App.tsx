import { TranscriptInput } from './components/TranscriptInput';
import { StatusPanel } from './components/StatusPanel';
import { SummaryOutput } from './components/SummaryOutput';
import { useSummary } from './hooks/useSummary';

export default function App() {
  const { result, loading, error, steps, generate } = useSummary();

  const handleSubmit = (patientId: string, transcript: string, userMessage: string) => {
    generate({ patient_id: patientId, transcript, user_message: userMessage });
  };

  return (
    <div style={styles.page}>
      <div style={styles.container}>

        {/* Header */}
        <div style={styles.header}>
          <h1 style={styles.title}>🏥 Clinical Visit Summary AI</h1>
          <p style={styles.subtitle}>
            LangGraph + GPT-4o-mini · Mirrors EverBetter's ClinicalSummaryAgent
          </p>
        </div>

        {/* Two-column layout */}
        <div style={styles.layout}>

          {/* Left — Input */}
          <div style={styles.panel}>
            <h2 style={styles.panelTitle}>Session Input</h2>
            <TranscriptInput onSubmit={handleSubmit} loading={loading} />
          </div>

          {/* Right — Output */}
          <div style={styles.panel}>
            <h2 style={styles.panelTitle}>Clinical Summary</h2>

            <StatusPanel steps={steps} retryCount={result?.retry_count} />

            {error && (
              <div style={styles.error}>
                ❌ {error}
              </div>
            )}

            {!loading && !error && !result && (
              <div style={styles.placeholder}>
                <p style={styles.placeholderText}>
                  Paste a session transcript and click Generate to produce a structured clinical summary.
                </p>
                <div style={styles.graphInfo}>
                  <p style={styles.graphTitle}>LangGraph Pipeline</p>
                  {[
                    'prepare_input → validate transcript',
                    'route_intent → classify query (LLM)',
                    'extract_entities → medical NLP (LLM)',
                    'fetch_data → encounters, labs, care plan, transcripts',
                    'generate_summary → SOAP note (GPT-4o-mini)',
                    'validate_output → retry if incomplete',
                  ].map((step, i) => (
                    <div key={i} style={styles.graphStep}>
                      <span style={styles.stepNum}>{i + 1}</span>
                      <span style={styles.stepText}>{step}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {result && !loading && <SummaryOutput result={result} />}
          </div>
        </div>
      </div>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  page: { minHeight: '100vh', background: '#f8fafc', padding: '24px 16px' },
  container: { maxWidth: 1400, margin: '0 auto' },
  header: { textAlign: 'center', marginBottom: 32 },
  title: { fontSize: 28, fontWeight: 800, color: '#1e293b', marginBottom: 6 },
  subtitle: { fontSize: 14, color: '#64748b' },
  layout: { display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 24, alignItems: 'start' },
  panel: { background: '#fff', borderRadius: 12, padding: 28, border: '1px solid #e2e8f0', boxShadow: '0 2px 6px rgba(0,0,0,0.05)' },
  panelTitle: { fontSize: 18, fontWeight: 700, color: '#1e293b', marginBottom: 20, paddingBottom: 12, borderBottom: '1px solid #f1f5f9' },
  error: { background: '#fef2f2', border: '1px solid #fecaca', borderRadius: 8, padding: 16, color: '#dc2626', fontSize: 14 },
  placeholder: { display: 'flex', flexDirection: 'column', gap: 24 },
  placeholderText: { fontSize: 14, color: '#94a3b8', textAlign: 'center', padding: '20px 0' },
  graphInfo: { background: '#f8fafc', borderRadius: 8, padding: 20 },
  graphTitle: { fontSize: 13, fontWeight: 700, color: '#475569', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: 14 },
  graphStep: { display: 'flex', alignItems: 'center', gap: 12, padding: '6px 0', borderBottom: '1px dashed #e2e8f0' },
  stepNum: { width: 24, height: 24, background: '#2563eb', color: '#fff', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 11, fontWeight: 700, flexShrink: 0, textAlign: 'center', lineHeight: '24px' },
  stepText: { fontSize: 13, color: '#374151', fontFamily: 'monospace' },
};
