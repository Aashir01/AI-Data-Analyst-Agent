"use client";

import {
  Chart as ChartJS,
  ArcElement,
  CategoryScale,
  LinearScale,
  BarElement,
  Tooltip,
  Legend,
} from "chart.js";
import { Bar, Pie } from "react-chartjs-2";

ChartJS.register(ArcElement, CategoryScale, LinearScale, BarElement, Tooltip, Legend);

type Props = {
  chartType: "bar" | "pie";
  spec: { labels: string[]; datasets: { label: string; data: number[] }[] };
};

export function SimpleChart({ chartType, spec }: Props) {
  if (chartType === "pie") return <Pie data={spec} />;
  return <Bar data={spec} />;
}
