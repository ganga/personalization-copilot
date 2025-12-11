export default function MessagePreviewOther({ channel, message }: any) {
  return (
    <div className="text-sm whitespace-pre-line">
      <p className="text-xs uppercase text-slate-400 mb-2">{channel}</p>
      <p>{message.body.text}</p>
    </div>
  );
}


