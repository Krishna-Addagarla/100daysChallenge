"use client";

import { useParams } from "next/navigation";
import Shell from "@/components/Shell";
import StepView from "@/components/StepView";

export default function DayPage() {
  const { number } = useParams<{ number: string }>();
  return <Shell><StepView key={number} step={{ kind: "day", number: Number(number) }} /></Shell>;
}
