"use client";

import { useEffect, useState } from "react";
import { getMembers, getTriggers, personalize } from "@/lib/api";
import InputsPanel from "../components/InputsPanel";
import DecisionSummary from "../components/DecisionSummary";
import MessagePreviewEmail from "../components/MessagePreviewEmail";
import MessagePreviewOther from "../components/MessagePreviewOther";

export default function Home() {
  const [members, setMembers] = useState([]);
  const [triggers, setTriggers] = useState([]);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);

  useEffect(() => {
    async function load() {
      const [m, t] = await Promise.all([getMembers(), getTriggers()]);
      setMembers(m);
      setTriggers(t);
    }
    load();
  }, []);

  async function handleGenerate(memberId: string, triggerId: string) {
    setLoading(true);
    const res = await personalize(memberId, triggerId);
    setResult(res);
    setLoading(false);
  }

  return (
    <div className="min-h-screen bg-slate-900 p-6 text-slate-100">
      <h1 className="text-2xl font-bold mb-2">Apree Personalization Copilot</h1>
      <p className="text-slate-400 mb-6">
        Generate personalized outreach messages based on member behavior.
      </p>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <InputsPanel
          members={members}
          triggers={triggers}
          loading={loading}
          onGenerate={handleGenerate}
        />

        {/* Right panel with output */}
        {result && (
          <div className="md:col-span-2 flex flex-col gap-4">
            <DecisionSummary result={result} />

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Generic message */}
              <div className="bg-slate-800 p-4 rounded-xl border border-slate-700">
                <h2 className="text-lg font-semibold mb-2">Generic Template</h2>
                <p className="text-slate-300 whitespace-pre-line">
                  {result.generic_message}
                </p>
              </div>

              {/* Personalized message */}
              <div className="bg-slate-800 p-4 rounded-xl border border-slate-700">
                <h2 className="text-lg font-semibold mb-2">
                  Personalized Message
                </h2>

                {result.personalized_message.subject ? (
                  <MessagePreviewEmail message={result.personalized_message} />
                ) : (
                  <MessagePreviewOther
                    channel={result.preferences.channel}
                    message={result.personalized_message}
                  />
                )}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

