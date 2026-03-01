'use client';
import type { Resume } from '@/lib/store';

export default function ResumePreview({ resume: r }: { resume: Resume }) {
  const pi = r.personal_info || {};
  const name = [pi.first_name, pi.last_name].filter(Boolean).join(' ');
  const contacts = [pi.email, pi.phone, pi.location, pi.linkedin, pi.website].filter(Boolean);
  const accent = r.style_config?.color_accent || '#4338ca';

  return (
    <div className="preview-page" style={{ '--accent': accent } as any}>
      {name && <h1>{name}</h1>}
      {pi.title && <div className="subtitle">{pi.title}</div>}
      {contacts.length > 0 && <div className="contacts">{contacts.map((c, i) => <span key={i}>{c}</span>)}</div>}

      {r.summary && (<><div className="sec-title">Summary</div><div className="entry-desc">{r.summary}</div></>)}

      {(r.experience || []).length > 0 && (<>
        <div className="sec-title">Experience</div>
        {r.experience!.map((e, i) => (
          <div key={i} className="entry">
            <div className="entry-head">
              <span className="entry-title">{e.position}{e.company ? ` — ${e.company}` : ''}</span>
              <span className="entry-date">{[e.start_date, e.end_date].filter(Boolean).join(' – ')}</span>
            </div>
            {e.location && <div className="entry-sub">{e.location}</div>}
            {e.description && <div className="entry-desc">{e.description}</div>}
            {e.highlights?.length > 0 && (
              <ul style={{ margin: '4px 0 0 16px', padding: 0 }}>
                {e.highlights.map((h: string, j: number) => <li key={j} className="entry-desc" style={{ fontSize: '8pt' }}>• {h}</li>)}
              </ul>
            )}
          </div>
        ))}
      </>)}

      {(r.education || []).length > 0 && (<>
        <div className="sec-title">Education</div>
        {r.education!.map((e, i) => (
          <div key={i} className="entry">
            <div className="entry-head">
              <span className="entry-title">{e.degree}{e.field_of_study ? ` in ${e.field_of_study}` : ''}</span>
              <span className="entry-date">{[e.start_date, e.end_date].filter(Boolean).join(' – ')}</span>
            </div>
            {e.institution && <div className="entry-sub">{e.institution}{e.gpa ? ` · GPA ${e.gpa}` : ''}</div>}
          </div>
        ))}
      </>)}

      {(r.skills || []).length > 0 && (<>
        <div className="sec-title">Skills</div>
        <div className="skill-pills">
          {r.skills!.map((s: any, i: number) => <span key={i} className="skill-pill">{typeof s === 'string' ? s : s.name}</span>)}
        </div>
      </>)}

      {(r.projects || []).length > 0 && (<>
        <div className="sec-title">Projects</div>
        {r.projects!.map((p, i) => (
          <div key={i} className="entry">
            <div className="entry-title">{p.name}{p.url ? <span className="entry-sub"> — {p.url}</span> : ''}</div>
            {p.description && <div className="entry-desc">{p.description}</div>}
          </div>
        ))}
      </>)}

      {(r.certifications || []).length > 0 && (<>
        <div className="sec-title">Certifications</div>
        {r.certifications!.map((c: any, i: number) => (
          <div key={i} className="entry-desc"><strong>{c.name}</strong>{c.issuer ? ` — ${c.issuer}` : ''}{c.date ? ` (${c.date})` : ''}</div>
        ))}
      </>)}

      {(r.languages || []).length > 0 && (<>
        <div className="sec-title">Languages</div>
        <div className="entry-desc">{r.languages!.map((l: any) => `${l.name} (${l.proficiency || 'Intermediate'})`).join(' · ')}</div>
      </>)}
    </div>
  );
}
