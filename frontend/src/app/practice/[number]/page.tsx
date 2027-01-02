"use client";

import { useParams } from "next/navigation";
import Shell from "@/components/Shell";
import StepView from "@/components/StepView";

export default function PracticePage() {
  const { number } = useParams<{ number: string }>();
  return <Shell><StepView key={number} step={{ kind: "practice", number: Number(number) }} /></Shell>;
}
