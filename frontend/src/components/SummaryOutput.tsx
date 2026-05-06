import { SummaryResponse } from '../types';

interface SummaryOutputProps {
  result: SummaryResponse;
}

const SECTION_ICONS: Record<string, string> = {
  'PATIENT SNAPSHOT': '👤',
  'RECENT ENCOUNTERS': '📋',
  'ACTIVE CARE PLAN': '🎯',
  'RECENT LABS': '🧪',
  'CLINICAL CONCERNS': '⚠️',
};

function parseSections(soapNote: string): Array<{ title: string; content: string }> {
  const sections: Array<{ title: string; content: string }> = [];
  const lines = soapNote.split('\n');
  let current: { title: string; lines: string[] } | null = null;

  for (const line of lines) {
    const headingMatch = line.match(/^##\s+\d+\.\s+(.+)/);
    if (headingMatch) {
      if (current) sections.push({ title: current.title, content: current.lines.join('\n').trim() });
      current = { title: headingMatch[1].trim(), lines: [] };
    } else if (current) {
      current.lines.push(line);
    }
  }
  if (current) sections.push({ title: current.title, content: current.lines.join('\n').trim() });
  return sections;
}

export function SummaryOutput({ result }: SummaryOutputProps) {
  const sections = parseSections(result.soap_note);

  return (
    <div>
      {/* Meta info */}
      <div style={styles.meta}>
        <span style={styles.badge}>Intent: {result.intent.replace('_', ' ')}</span>
        {result.retry_count > 0 && (
          <span style={{ ...styles.badge, background: '#fef3c7', color: '#92400e' }}>
            Retries: {result.retry_count}
          </span>
        )}
        <span style={{ ...styles.badge, background: result.is_complete ? '#dcfce7' : '#fee2e2', color: result.is_complete ? '#166534' : '#991b1b' }}>
          {result.is_complete ? '✓ Complete' : '⚠ Incomplete'}
        </span>
      </div>

      {/* Entities */}
      {result.entities && (
        <div style={styles.entitiesBox}>
          <p style={styles.entitiesTitle}>🔬 Extracted Medical Entities</p>
          <div style={styles.entitiesGrid}>
            {result.entities.diagnoses.length > 0 && (
              <div><strong>Diagnoses:</strong> {result.entities.diagnoses.join(', ')}</div>
            )}
            {result.entities.symptoms.length > 0 && (
              <div><strong>Symptoms:</strong> {result.entities.symptoms.join(', ')}</div>
            )}
            {result.entities.medications.length > 0 && (
              <div>
                <strong>Medications:</strong>{' '}
                {result.entities.medications.map(m =>
                  typeof m === 'string' ? m : `${m.name}${m.dose ? ` ${m.dose}` : ''}${m.frequency ? ` (${m.frequency})` : ''}`
                ).join(', ')}
              </div>
            )}
            {result.entities.tests.length > 0 && (
              <div><strong>Tests ordered:</strong> {result.entities.tests.join(', ')}</div>
            )}
            {result.entities.vitals.length > 0 && (
              <div><strong>Vitals:</strong> {result.entities.vitals.map(v =>
                typeof v === 'string' ? v : Object.values(v as Record<string, string>).join(' ')
              ).join(', ')}</div>
            )}
          </div>
        </div>
      )}

      {/* SOAP Sections */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
        {sections.map((section, i) => (
          <div key={i} style={styles.sectionCard}>
            <div style={styles.sectionHeader}>
              <span style={styles.sectionIcon}>{SECTION_ICONS[section.title] || '📄'}</span>
              <h3 style={styles.sectionTitle}>{section.title}</h3>
            </div>
            <p style={styles.sectionContent}>{section.content || 'No data available.'}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  meta: { display: 'flex', gap: 8, marginBottom: 20, flexWrap: 'wrap' },
  badge: { padding: '4px 12px', borderRadius: 20, fontSize: 12, fontWeight: 600, background: '#e0f2fe', color: '#075985' },
  entitiesBox: { background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 8, padding: 16, marginBottom: 20 },
  entitiesTitle: { fontWeight: 600, marginBottom: 10, color: '#475569', fontSize: 13 },
  entitiesGrid: { display: 'flex', flexDirection: 'column', gap: 6, fontSize: 13, color: '#374151', lineHeight: 1.5 },
  sectionCard: { background: '#fff', border: '1px solid #e2e8f0', borderRadius: 10, padding: 20, boxShadow: '0 1px 3px rgba(0,0,0,0.04)' },
  sectionHeader: { display: 'flex', alignItems: 'center', gap: 10, marginBottom: 12 },
  sectionIcon: { fontSize: 20 },
  sectionTitle: { fontSize: 16, fontWeight: 700, color: '#1e293b' },
  sectionContent: { fontSize: 14, color: '#374151', lineHeight: 1.7, whiteSpace: 'pre-wrap' },
};
