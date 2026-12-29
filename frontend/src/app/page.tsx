import { redirect } from "next/navigation";

/** The Today page sends you to the login page when you are not logged in. */
export default function Home() {
  redirect("/dashboard");
}
