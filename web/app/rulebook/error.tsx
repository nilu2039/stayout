"use client";

export default function Error({ retry }: { retry: () => void }) {
  return (
    <div role="alert">
      <h1 className="report-heading">Couldn’t load the rulebook</h1>
      <button className="edit-question" onClick={retry}>Try again</button>
    </div>
  );
}
