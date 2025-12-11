export default function MessagePreviewEmail({ message }: any) {
  const { subject, body } = message;

  return (
    <div className="text-sm">
      <p>
        <strong>Subject:</strong> {subject}
      </p>

      <hr className="my-2 border-slate-700" />

      <p>{body.greeting}</p>

      <div className="mt-2">
        {body.paragraphs.map((p: string, idx: number) => (
          <p key={idx} className="mb-2">
            {p}
          </p>
        ))}
      </div>

      <div className="mt-3">
        {body.signature.map((s: string, idx: number) => (
          <p key={idx}>{s}</p>
        ))}
      </div>
    </div>
  );
}

