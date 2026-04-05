import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "AI Data Analyst - AgentScope Demo",
  description: "Multi-agent CSV analysis pipeline with observability",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
