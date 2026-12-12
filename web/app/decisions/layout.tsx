import { SiteShell } from "@/components/site-shell";

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <SiteShell archive>
      <div className="mt-8 lg:mt-12">{children}</div>
    </SiteShell>
  );
}
