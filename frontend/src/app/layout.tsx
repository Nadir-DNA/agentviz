import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AgentViz - Mission Control",
  description: "Real-time AI Agent Visualization",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="fr">
      <body>{children}</body>
    </html>
  );
}