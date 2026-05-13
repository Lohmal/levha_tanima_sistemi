"use client";

import { useState } from "react";
import CameraFeed from "@/components/CameraFeed";
import VideoUpload from "@/components/VideoUpload";

export default function Home() {
  const [tab, setTab] = useState<"video" | "camera">("video");

  return (
    <div className="relative min-h-screen text-white">
      {/* Top ambient glow */}
      <div className="fixed top-0 inset-x-0 h-96 bg-linear-to-b from-blue-700/10 via-indigo-700/5 to-transparent pointer-events-none z-0" />

      {/* Header */}
      <header className="relative z-10 px-6 pt-6 pb-5">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          {/* Brand */}
          <div className="flex items-center gap-3.5">
            <div className="relative w-10 h-10 rounded-xl bg-linear-to-br from-blue-500 to-indigo-700 flex items-center justify-center shadow-lg shadow-blue-600/40">
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="white"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <polygon points="12 2 2 7 12 12 22 7" />
                <polyline points="2 17 12 22 22 17" />
                <polyline points="2 12 12 17 22 12" />
              </svg>
              <span className="absolute inset-0 rounded-xl ring-1 ring-blue-400/25" />
            </div>
            <div>
              <h1 className="gradient-text text-lg font-bold tracking-tight leading-none">
                Levha Tanıma Sistemi
              </h1>
              <p className="text-slate-500 text-[11px] mt-1 tracking-wide">
                YOLO ONNX Runtime · Gerçek Zamanlı Tespit
              </p>
            </div>
          </div>
        </div>
      </header>

      {/* Divider */}
      <div className="relative z-10 max-w-6xl mx-auto px-6">
        <div className="h-px bg-linear-to-r from-transparent via-white/10 to-transparent" />
      </div>

      {/* Content */}
      <main className="relative z-10 max-w-6xl mx-auto px-6 pt-8 pb-16">
        {/* Tab switcher */}
        <div className="flex items-center gap-1 p-1 rounded-xl bg-white/4 border border-white/[0.07] w-fit mb-8">
          <TabButton active={tab === "video"} onClick={() => setTab("video")}>
            <VideoIcon />
            Video Yükle
          </TabButton>
          <TabButton active={tab === "camera"} onClick={() => setTab("camera")}>
            <CameraIcon />
            Canlı Kamera
          </TabButton>
        </div>

        {tab === "video" ? <VideoUpload /> : <CameraFeed />}
      </main>
    </div>
  );
}

function TabButton({
  active,
  onClick,
  children,
}: {
  active: boolean;
  onClick: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      onClick={onClick}
      className={`flex items-center gap-2 px-5 py-2 rounded-lg text-sm font-medium transition-all duration-200 ${
        active
          ? "bg-linear-to-r from-blue-600 to-blue-500 text-white shadow-md shadow-blue-600/30"
          : "text-slate-400 hover:text-slate-200 hover:bg-white/4"
      }`}
    >
      {children}
    </button>
  );
}

function VideoIcon() {
  return (
    <svg
      width="13"
      height="13"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <polygon points="23 7 16 12 23 17 23 7" />
      <rect x="1" y="5" width="15" height="14" rx="2" ry="2" />
    </svg>
  );
}

function CameraIcon() {
  return (
    <svg
      width="13"
      height="13"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z" />
      <circle cx="12" cy="13" r="4" />
    </svg>
  );
}
