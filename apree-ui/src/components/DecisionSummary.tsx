"use client";

import React from "react";
import type { PersonalizeResponse } from "@/lib/api";

interface Props {
  result: PersonalizeResponse;
}

export default function DecisionSummary({ result }: Props) {
  const prefs = result.preferences;

  return (
    <div className="bg-slate-800 p-4 rounded-xl border border-slate-700">
      <div className="flex items-center justify-between mb-2">
        <h2 className="text-lg font-semibold">Decision summary</h2>
        <span className="text-xs text-slate-400">
          LLM: {result.llm_provider}
        </span>
      </div>

      {/* Tags row */}
      <div className="flex flex-wrap gap-2 text-xs mb-3">
        <Tag label={`Channel: ${prefs.channel}`} />
        <Tag label={`Tone: ${prefs.tone}`} />
        <Tag label={`Length: ${prefs.length}`} />
        <Tag label={`Send time: ${prefs.send_time}`} />
        <Tag label={`Motivation: ${prefs.motivation_style}`} />
      </div>

      {/* Explicit conditions section */}
      <div className="mt-2 text-sm text-slate-200 space-y-1">
        <div>
          <span className="text-slate-400">Chosen channel:</span>{" "}
          <span className="font-medium">{prefs.channel}</span>
        </div>
        <div>
          <span className="text-slate-400">Tone:</span>{" "}
          <span className="font-medium">{prefs.tone}</span>
        </div>
        <div>
          <span className="text-slate-400">Send time:</span>{" "}
          <span className="font-medium">{prefs.send_time}</span>
        </div>
        <div>
          <span className="text-slate-400">Length:</span>{" "}
          <span className="font-medium">{prefs.length}</span>
        </div>
        <div>
          <span className="text-slate-400">Motivation style:</span>{" "}
          <span className="font-medium">{prefs.motivation_style}</span>
        </div>
      </div>

      {/* Extra explanation from backend (if any) */}
      {result.explanation && result.explanation.length > 0 && (
        <div className="mt-3">
          <p className="text-xs text-slate-400 mb-1">
            Why we chose this combination:
          </p>
          <ul className="list-disc ml-5 text-slate-400 text-xs space-y-1">
            {result.explanation.map((e, idx) => (
              <li key={idx}>{e}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

function Tag({ label }: { label: string }) {
  return (
    <span className="px-2 py-1 rounded-full bg-blue-900/40 border border-blue-700 text-blue-200">
      {label}
    </span>
  );
}
