"use client";

import {
  Chart as ChartJS,
  ArcElement,
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  PolarAreaController,
  RadialLinearScale,
  TooltipItem,
  Tooltip,
  Legend,
} from "chart.js";
import { Bar, Doughnut, Line, Pie, PolarArea, Scatter } from "react-chartjs-2";

ChartJS.register(
  ArcElement,
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  PolarAreaController,
  RadialLinearScale,
  Tooltip,
  Legend
);

type Props = {
  chartType: "bar" | "pie" | "line" | "doughnut" | "scatter" | "polarArea";
  spec: {
    labels?: string[];
    datasets: Array<{
      label: string;
      data: number[] | Array<{ x: number; y: number }>;
      backgroundColor?: string | string[];
      borderColor?: string | string[];
      borderWidth?: number;
      pointRadius?: number;
    }>;
  };
};

const BG_COLORS = [
  "rgba(45, 212, 191, 0.72)",
  "rgba(56, 189, 248, 0.72)",
  "rgba(250, 204, 21, 0.72)",
  "rgba(251, 146, 60, 0.72)",
  "rgba(244, 114, 182, 0.72)",
  "rgba(167, 139, 250, 0.72)",
  "rgba(129, 140, 248, 0.72)",
  "rgba(74, 222, 128, 0.72)",
];

const BORDER_COLORS = [
  "#2dd4bf",
  "#38bdf8",
  "#facc15",
  "#fb923c",
  "#f472b6",
  "#a78bfa",
  "#818cf8",
  "#4ade80",
];

function withPalette(spec: Props["spec"]): Props["spec"] {
  return {
    labels: spec.labels,
    datasets: spec.datasets.map((dataset, idx) => ({
      ...dataset,
      backgroundColor:
        dataset.backgroundColor ??
        (Array.isArray(dataset.data)
          ? Array.from({ length: (dataset.data as unknown[]).length }).map((_, i) => BG_COLORS[i % BG_COLORS.length])
          : BG_COLORS[idx % BG_COLORS.length]),
      borderColor: dataset.borderColor ?? BORDER_COLORS[idx % BORDER_COLORS.length],
      borderWidth: dataset.borderWidth ?? 2,
      pointRadius: dataset.pointRadius ?? 3,
    })),
  };
}

export function SimpleChart({ chartType, spec }: Props) {
  const coloredSpec = withPalette(spec);

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        labels: {
          color: "#e2e8f0",
        },
      },
      tooltip: {
        callbacks: {
          label: (ctx: TooltipItem<"bar" | "line" | "pie" | "doughnut" | "scatter" | "polarArea">) => {
            const raw = ctx.raw as number | { x: number; y: number };
            if (typeof raw === "object" && raw !== null && "x" in raw && "y" in raw) {
              return `${ctx.dataset.label}: (${raw.x}, ${raw.y})`;
            }
            return `${ctx.dataset.label}: ${raw}`;
          },
        },
      },
    },
    scales: {
      x: {
        ticks: { color: "#cbd5e1" },
        grid: { color: "rgba(148,163,184,0.16)" },
      },
      y: {
        ticks: { color: "#cbd5e1" },
        grid: { color: "rgba(148,163,184,0.16)" },
      },
    },
  };

  const chartClass = "h-[300px]";
  if (chartType === "pie") return <div className={chartClass}><Pie data={coloredSpec} options={options} /></div>;
  if (chartType === "doughnut") return <div className={chartClass}><Doughnut data={coloredSpec} options={options} /></div>;
  if (chartType === "line") return <div className={chartClass}><Line data={coloredSpec} options={options} /></div>;
  if (chartType === "scatter") return <div className={chartClass}><Scatter data={coloredSpec} options={options} /></div>;
  if (chartType === "polarArea") return <div className={chartClass}><PolarArea data={coloredSpec} options={options} /></div>;
  return <div className={chartClass}><Bar data={coloredSpec} options={options} /></div>;
}
