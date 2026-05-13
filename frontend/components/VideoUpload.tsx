"use client";

import { useState } from "react";
import { getLabelInfo } from "@/lib/labels";

interface Detection {
  label: string;
  confidence: number;
}

export default function VideoUpload() {
  const [currentFrame, setCurrentFrame] = useState<string | null>(null);
  const [progress, setProgress] = useState(0);
  const [processing, setProcessing] = useState(false);
  const [detections, setDetections] = useState<Detection[]>([]);
  const [summary, setSummary] = useState<Record<string, number> | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [frameInfo, setFrameInfo] = useState({ current: 0, total: 0 });
  const [fileName, setFileName] = useState<string | null>(null);

  const processVideo = async (file: File) => {
    if (processing) return;
    setFileName(file.name);
    setProcessing(true);
    setProgress(0);
    setCurrentFrame(null);
    setSummary(null);
    setDetections([]);
    setFrameInfo({ current: 0, total: 0 });

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch("http://localhost:8000/process-video", {
        method: "POST",
        body: formData,
      });
      if (!response.ok || !response.body) throw new Error("Sunucu hatası");

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop() ?? "";
        for (const line of lines) {
          if (!line.startsWith("data: ")) continue;
          try {
            const data = JSON.parse(line.slice(6));
            if (data.type === "frame") {
              setCurrentFrame(data.frame);
              setProgress(data.progress);
              setFrameInfo({
                current: data.frame_number,
                total: data.total_frames,
              });
              if (data.detections.length > 0) setDetections(data.detections);
            } else if (data.type === "done") {
              setSummary(data.summary);
              setProgress(100);
            } else if (data.type === "error") {
              alert("Hata: " + data.message);
            }
          } catch {}
        }
      }
    } catch {
      alert("Bağlantı hatası. Backend çalışıyor mu?");
    } finally {
      setProcessing(false);
    }
  };

  const handleFile = (file: File) => {
    if (!file.type.startsWith("video/")) {
      alert("Lütfen bir video dosyası seçin.");
      return;
    }
    processVideo(file);
  };

  const reset = () => {
    setCurrentFrame(null);
    setProgress(0);
    setDetections([]);
    setSummary(null);
    setFrameInfo({ current: 0, total: 0 });
    setFileName(null);
  };

  const hasContent = processing || currentFrame;

  return (
    <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
      {/* Left — viewer */}
      <div className="lg:col-span-3 space-y-3">
        {!hasContent ? (
          /* Drop zone */
          <label
            onDrop={(e) => {
              e.preventDefault();
              setIsDragging(false);
              const f = e.dataTransfer.files[0];
              if (f) handleFile(f);
            }}
            onDragOver={(e) => {
              e.preventDefault();
              setIsDragging(true);
            }}
            onDragLeave={() => setIsDragging(false)}
            className={`group flex flex-col items-center justify-center rounded-2xl border-2 border-dashed cursor-pointer transition-all duration-300 py-24 ${
              isDragging
                ? "border-blue-400 bg-blue-500/6 shadow-[0_0_40px_rgba(59,130,246,0.12)]"
                : "border-white/10 hover:border-white/20 hover:bg-white/2"
            }`}
          >
            <div
              className={`w-16 h-16 rounded-2xl flex items-center justify-center mb-5 transition-colors duration-300 ${
                isDragging
                  ? "bg-blue-500/20"
                  : "bg-white/5 group-hover:bg-white/8"
              }`}
            >
              <svg
                width="28"
                height="28"
                viewBox="0 0 24 24"
                fill="none"
                strokeWidth="1.5"
                strokeLinecap="round"
                strokeLinejoin="round"
                stroke={isDragging ? "#60a5fa" : "#475569"}
              >
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                <polyline points="17 8 12 3 7 8" />
                <line x1="12" y1="3" x2="12" y2="15" />
              </svg>
            </div>

            <p className="text-slate-300 font-medium text-sm mb-1">
              Video dosyanızı sürükleyin
            </p>
            <p className="text-slate-600 text-sm mb-5">veya tıklayarak seçin</p>

            <span className="px-5 py-2 rounded-lg bg-linear-to-r from-blue-600 to-blue-500 text-sm font-medium text-white shadow-md shadow-blue-600/25 group-hover:shadow-blue-500/35 transition-shadow">
              Dosya Seç
            </span>
            <p className="text-slate-700 text-xs mt-4">MP4 · AVI · MOV · MKV</p>
            <input
              type="file"
              accept="video/*"
              className="hidden"
              onChange={(e) =>
                e.target.files?.[0] && handleFile(e.target.files[0])
              }
            />
          </label>
        ) : (
          /* Frame viewer */
          <div className="space-y-3">
            <div className="rounded-2xl overflow-hidden bg-black/60 border border-white/[0.07] shadow-2xl">
              {currentFrame ? (
                <img
                  src={`data:image/jpeg;base64,${currentFrame}`}
                  alt="İşlenmiş kare"
                  className="w-full"
                />
              ) : (
                <div className="aspect-video flex items-center justify-center text-slate-700 text-sm">
                  Hazırlanıyor...
                </div>
              )}
            </div>

            {/* Progress bar */}
            {processing && (
              <div className="bg-white/4 border border-white/8 rounded-xl px-4 py-3">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-blue-400 live-dot" />
                    <span className="text-xs text-slate-500">
                      {fileName && (
                        <span className="text-slate-300 mr-1.5">
                          {fileName}
                        </span>
                      )}
                      Kare {frameInfo.current} / {frameInfo.total}
                    </span>
                  </div>
                  <span className="text-xs font-mono text-blue-400">
                    {progress.toFixed(1)}%
                  </span>
                </div>
                <div className="w-full bg-white/8 rounded-full h-1 progress-shimmer">
                  <div
                    className="bg-linear-to-r from-blue-500 to-cyan-400 h-1 rounded-full transition-all duration-200"
                    style={{ width: `${progress}%` }}
                  />
                </div>
              </div>
            )}

            {!processing && (
              <button
                onClick={reset}
                className="w-full py-2.5 rounded-xl text-sm text-slate-400 bg-white/4 hover:bg-white/7 border border-white/7 transition-colors"
              >
                ← Yeni Video Seç
              </button>
            )}
          </div>
        )}
      </div>

      {/* Right — detections */}
      <div className="lg:col-span-2 space-y-4">
        {/* Current frame */}
        <Panel
          label="Anlık Tespitler"
          count={
            detections.length > 0 ? `${detections.length} levha` : undefined
          }
        >
          {detections.length > 0 ? (
            <div className="space-y-2">
              {detections.map((d, i) => (
                <DetectionCard
                  key={i}
                  label={d.label}
                  confidence={d.confidence}
                />
              ))}
            </div>
          ) : (
            <EmptyState
              message={processing ? "Analiz ediliyor..." : "Video seçilmedi"}
            />
          )}
        </Panel>

        {/* Summary */}
        {summary && Object.keys(summary).length > 0 && (
          <Panel label="Video Özeti">
            <div className="space-y-3">
              {Object.entries(summary)
                .sort(([, a], [, b]) => b - a)
                .map(([lbl, count]) => {
                  const info = getLabelInfo(lbl);
                  const max = Math.max(...Object.values(summary));
                  return (
                    <div key={lbl}>
                      <div className="flex items-center justify-between mb-1">
                        <span className={`text-sm font-medium ${info.color}`}>
                          {info.name}
                        </span>
                        <span className="text-xs text-slate-500 font-mono">
                          {count}×
                        </span>
                      </div>
                      <div className="w-full bg-white/[0.07] rounded-full h-1">
                        <div
                          className={`h-1 rounded-full ${info.bar} transition-all duration-500`}
                          style={{ width: `${(count / max) * 100}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
            </div>
          </Panel>
        )}
      </div>
    </div>
  );
}

/* ---- Shared sub-components ---- */

function Panel({
  label,
  count,
  children,
}: {
  label: string;
  count?: string;
  children: React.ReactNode;
}) {
  return (
    <div className="bg-white/3 border border-white/7 rounded-2xl p-4">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-[11px] font-semibold text-slate-500 uppercase tracking-widest">
          {label}
        </h3>
        {count && <span className="text-[11px] text-slate-600">{count}</span>}
      </div>
      {children}
    </div>
  );
}

function DetectionCard({
  label,
  confidence,
}: {
  label: string;
  confidence: number;
}) {
  const info = getLabelInfo(label);
  return (
    <div
      className={`flex items-center justify-between px-3 py-2.5 rounded-xl bg-white/4 border border-white/6 border-l-2 ${info.border}`}
    >
      <div className="flex items-center gap-2">
        <span className={`w-2 h-2 rounded-full shrink-0 ${info.dot}`} />
        <span className="text-sm font-medium text-slate-200">{info.name}</span>
      </div>
      <div className="flex items-center gap-2">
        <div className="w-14 bg-white/8 rounded-full h-1">
          <div
            className={`h-1 rounded-full ${info.bar}`}
            style={{ width: `${confidence}%` }}
          />
        </div>
        <span className={`text-xs font-mono w-9 text-right ${info.color}`}>
          %{confidence}
        </span>
      </div>
    </div>
  );
}

function EmptyState({ message }: { message: string }) {
  return (
    <div className="flex flex-col items-center justify-center py-10 text-slate-700">
      <svg
        width="30"
        height="30"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.2"
        className="mb-2 opacity-30"
      >
        <circle cx="11" cy="11" r="8" />
        <path d="m21 21-4.35-4.35" />
      </svg>
      <p className="text-sm">{message}</p>
    </div>
  );
}
