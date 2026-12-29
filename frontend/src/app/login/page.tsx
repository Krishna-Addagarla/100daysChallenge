import type { Metadata } from "next";
import AuthForm from "@/components/AuthForm";

export const metadata: Metadata = { title: "Log in | 100 Days" };

export default function LoginPage() {
  return <AuthForm mode="login" />;
}
