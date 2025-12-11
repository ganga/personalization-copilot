"use client";

import { useState } from "react";

export default function InputsPanel({
  members,
  triggers,
  loading,
  onGenerate,
}: any) {
  const [memberId, setMemberId] = useState("");
  const [triggerId, setTriggerId] = useState("");

  return (
    <div className="bg-slate-800 p-4 rounded-xl border border-slate-700">
      <h2 className="text-lg font-semibold mb-4">Inputs</h2>

      <label className="block text-sm mb-1">Member</label>
      <select
        className="w-full p-2 rounded bg-slate-900 border border-slate-700 mb-4"
        value={memberId}
        onChange={(e) => setMemberId(e.target.value)}
      >
        <option value="">Select member</option>
        {members.map((m: any) => (
          <option key={m.id} value={m.id}>
            {m.name}
          </option>
        ))}
      </select>

      <label className="block text-sm mb-1">Trigger</label>
      <select
        className="w-full p-2 rounded bg-slate-900 border border-slate-700 mb-4"
        value={triggerId}
        onChange={(e) => setTriggerId(e.target.value)}
      >
        <option value="">Select trigger</option>
        {triggers.map((t: any) => (
          <option key={t.id} value={t.id}>
            {t.name}
          </option>
        ))}
      </select>

      <button
        disabled={!memberId || !triggerId || loading}
        onClick={() => onGenerate(memberId, triggerId)}
        className="w-full bg-blue-500 hover:bg-blue-600 text-white py-2 rounded-lg font-semibold disabled:opacity-50"
      >
        {loading ? "Generating..." : "Generate Personalized Message"}
      </button>
    </div>
  );
}

