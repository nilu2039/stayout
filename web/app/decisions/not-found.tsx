import Link from "next/link";

export default function NotFound() {
  return (
    <>
      <h1 className="report-heading">Decision not found</h1>
      <Link href="/decisions">Browse all decisions →</Link>
    </>
  );
}
