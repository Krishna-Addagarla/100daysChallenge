import type { Metadata } from "next";
import AuthForm from "@/components/AuthForm";

export const metadata: Metadata = { title: "Create your account | 100 Days" };

export default function RegisterPage() {
  return <AuthForm mode="register" />;
}
