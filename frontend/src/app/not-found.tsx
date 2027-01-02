import type { Metadata } from "next";
import Message from "@/components/Message";

export const metadata: Metadata = { title: "Page not found | 100 Days" };

export default function NotFound() {
  return <Message title="This page does not exist" text="The address may have a typing mistake. Your progress is safe." />;
}
