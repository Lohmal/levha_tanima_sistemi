"use client";

import { useEffect, useRef, useState } from "react";
import { getLabelInfo } from "@/lib/labels";

interface Detection {
  label: string;
  confidence: number;
}

export default function CameraFeed() {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const fpsCountRef = useRef(0);
  const fpsTimerRef = useRef(Date.now());

  const [isActive, setIsActive] = useState(false);
  const [annotatedFrame, setAnnotatedFrame] = useState<string | null>(null);
  const [detections, setDetections] = useState<Detection[]>([]);
  const [fps, setFps] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [connecting, setConnecting] = useState(false);

  const stopCamera = () => {
    if (intervalRef.current) clearInterval(intervalRef.current);
    if (wsRef.current) wsRef.current.close();
    if (videoRef.current?.srcObject) {
      (videoRef.current.srcObject as MediaStream).getTracks().forEach((t) => t.stop());
      videoRef.current.srcObject = null;
    }
    setIsActive(false);
    setAnnotatedFrame(null);
    setDetections([]);
    setFps(0);
    setConnecting(false);
  };

  const startCamera = async () => {
    setError(null);
    setConnecting(true);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 } });
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        await videoRef.current.play();
      }

      const ws = new WebSocket("ws://localhost:8000/ws/camera");
      wsRef.current = ws;

      ws.onopen = () => {
        setIsActive(true);
        setConnecting(false);
        intervalRef.current = setInterval(() => {
          const canvas = canvasRef.current;
          const video = videoRef.current;
          if (!canvas || !video || ws.readyState !== WebSocket.OPEN) return;
          canvas.width = 640;
          canvas.height = 480;
          canvas.getContext("2d")?.drawImage(video, 0, 0, 640, 480);
          const b64 = canvas.toDataURL("image/jpeg", 0.7).split(",")[1];
          ws.send(JSON.stringify({ frame: b64 }));
        }, 100);
      };

      ws.onmessage = (e) => {
        const data = JSON.parse(e.data);
        setAnnotatedFrame(data.frame);
        setDetections(data.detections ?? []);
        fpsCountRef.current++;
        const now = Date.now();
        if (now - fpsTimerRef.current >= 1000) {
          setFps(fpsCountRef.current);
          fpsCountRef.current = 0;
          fpsTimerRef.current = now;
        }
      };

      ws.onerror = () => {
        setError("WebSocket bağlantı hatası. Backend çalışıyor mu?");
        setConnecting(false);
      };
      ws.onclose = () => setIsActive(false);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Kamera başlatılamadı");
      setConnecting(false);
    }
  };

  useEffect(() => () => stopCamera(), []);

  return (
    <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
      {/* Left — camera viewport */}
      <div className="lg:col-span-3 space-y-3">
        <div className={`relative rounded-2xl overflow-hidden bg-black/60 border transition-all duration-500 ${
          isActive
            ? "border-blue-500/30 shadow-[0_0_35px_rgba(59,130,246,0.1)]"
            : "border-white/[0.07]"
        }`}>
          {annotatedFrame ? (
            <img src={`data:image/jpeg;base64,${annotatedFrame}`} alt="Canlı" className="w-full" />
          ) : (
            <div className="aspect-video flex flex-col items-center justify-center gap-3">
              <svg width="52" height="52" viewBox="0 0 24 24" fill="none" stroke="#334155" strokeWidth="1" strokeLinecap="round" strokeLinejoin="round">
                <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z" />
                <circle cx="12" cy="13" r="4" />
              </svg>
              <p className="text-slate-600 text-sm">Kamera görüntüsü burada görünecek</p>
            </div>
          )}

          {/* Overlays */}
          {isActive && (
            <>
              <div className="absolute top-3 left-3 flex items-center gap-2">
                <span className="flex items-center gap-1.5 bg-red-500/20 border border-red-500/35 backdrop-blur-sm text-red-300 text-xs px-2.5 py-1 rounded-full font-medium">
                  <span className="w-1.5 h-1.5 rounded-full bg-red-400 live-dot" />
                  CANLI
                </span>
                <span className="bg-black/50 backdrop-blur-sm border border-white/[0.1] text-slate-300 text-xs px-2.5 py-1 rounded-full font-mono">
                  {fps} FPS
                </span>
              </div>

              {detections.length > 0 && (
                <div className="absolute top-3 right-3">
                  <span className="bg-blue-500/20 border border-blue-500/35 backdrop-blur-sm text-blue-300 text-xs px-2.5 py-1 rounded-full font-medium">
                    {detections.length} levha
                  </span>
                </div>
              )}
            </>
          )}
        </div>

        {/* Hidden elements */}
        <video ref={videoRef} className="hidden" muted playsInline />
        <canvas ref={canvasRef} className="hidden" />

        {/* Error */}
        {error && (
          <div className="flex items-start gap-2.5 bg-red-500/[0.08] border border-red-500/20 rounded-xl px-4 py-3 text-sm text-red-400">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="shrink-0 mt-0.5">
              <circle cx="12" cy="12" r="10" />
              <line x1="12" y1="8" x2="12" y2="12" />
              <line x1="12" y1="16" x2="12.01" y2="16" />
            </svg>
            {error}
          </div>
        )}

        {/* Action button */}
        <button
          onClick={isActive ? stopCamera : startCamera}
          disabled={connecting}
          className={`w-full py-3 rounded-xl font-medium text-sm transition-all duration-300 text-white ${
            connecting
              ? "bg-white/[0.05] text-slate-500 cursor-wait"
              : isActive
              ? "bg-gradient-to-r from-red-600 to-rose-600 hover:from-red-500 hover:to-rose-500 shadow-lg shadow-red-600/20"
              : "bg-gradient-to-r from-blue-600 to-blue-500 hover:from-blue-500 hover:to-cyan-500 shadow-lg shadow-blue-600/25"
          }`}
        >
          {connecting ? (
            <span className="flex items-center justify-center gap-2">
              <svg className="spin" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                <path d="M21 12a9 9 0 1 1-6.219-8.56" />
              </svg>
              Bağlanıyor...
            </span>
          ) : isActive ? (
            "Kamerayı Durdur"
          ) : (
            "Kamerayı Başlat"
          )}
        </button>
      </div>

      {/* Right — detections panel */}
      <div className="lg:col-span-2">
        <div className="bg-white/[0.03] border border-white/[0.07] rounded-2xl p-4 min-h-64">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-[11px] font-semibold text-slate-500 uppercase tracking-widest">
              Algılanan Levhalar
            </h3>
            {isActive && (
              <span className="text-[10px] text-slate-600 font-mono bg-white/[0.05] px-2 py-0.5 rounded-full">
                {fps} fps
              </span>
            )}
          </div>

          {detections.length > 0 ? (
            <div className="space-y-2">
              {detections.map((d, i) => (
                <DetectionCard key={i} label={d.label} confidence={d.confidence} />
              ))}
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center py-12 gap-2 text-slate-700">
              <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1" className="opacity-25">
                <circle cx="11" cy="11" r="8" />
                <path d="m21 21-4.35-4.35" />
              </svg>
              <p className="text-sm text-center">
                {isActive ? "Levha aranıyor..." : "Kamerayı başlatın"}
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function DetectionCard({ label, confidence }: { label: string; confidence: number }) {
  const info = getLabelInfo(label);
  return (
    <div className={`flex items-center justify-between px-3 py-2.5 rounded-xl bg-white/[0.04] border border-white/[0.06] border-l-2 ${info.border}`}>
      <div className="flex items-center gap-2">
        <span className={`w-2 h-2 rounded-full shrink-0 ${info.dot}`} />
        <span className="text-sm font-medium text-slate-200">{info.name}</span>
      </div>
      <div className="flex items-center gap-2">
        <div className="w-14 bg-white/[0.08] rounded-full h-1">
          <div className={`h-1 rounded-full ${info.bar}`} style={{ width: `${confidence}%` }} />
        </div>
        <span className={`text-xs font-mono w-9 text-right ${info.color}`}>%{confidence}</span>
      </div>
    </div>
  );
}
