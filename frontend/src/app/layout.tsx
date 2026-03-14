import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "DataSense AI",
  description: "AI Data Analyst Agent for business datasets",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
