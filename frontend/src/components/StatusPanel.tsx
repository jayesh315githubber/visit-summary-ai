import { GraphStep } from '../types';

interface StatusPanelProps {
  steps: GraphStep[];
  retryCount?: number;
}

const icons: Record<GraphStep['status'], string> = {
  idle: '○',
  running: '⏳',
  done: '✅',
  error: '❌',
};

export function StatusPanel({ steps, retryCount = 0 }: StatusPanelProps) {
  const hasStarted = steps.some(s => s.status !== 'idle');
  if (!hasStarted) return null;

  return (
    <div style={styles.container}>
      <p style={styles.title}>Processing</p>
      {steps.map((step, i) => (
        <div key={i} style={styles.step}>
          <span style={styles.icon}>{icons[step.status]}</span>
          <span style={{ color: step.status === 'running' ? '#2563eb' : step.status === 'done' ? '#16a34a' : '#64748b' }}>
            {step.label}
          </span>
        </div>
      ))}
      {retryCount > 0 && (
        <p style={styles.retry}>⚠️ Retried {retryCount} time{retryCount > 1 ? 's' : ''} to complete all sections</p>
      )}
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  container: { background: '#f1f5f9', borderRadius: 8, padding: '16px 20px', marginBottom: 24 },
  title: { fontWeight: 600, marginBottom: 12, color: '#475569', fontSize: 13, textTransform: 'uppercase', letterSpacing: '0.05em' },
  step: { display: 'flex', alignItems: 'center', gap: 10, padding: '4px 0', fontSize: 14 },
  icon: { width: 20, textAlign: 'center' },
  retry: { marginTop: 10, fontSize: 13, color: '#b45309' },
};
