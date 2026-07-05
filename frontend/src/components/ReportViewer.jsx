import Markdown from "react-markdown";

/**
 * Markdown report renderer with copy/download and table of contents.
 */
export default function ReportViewer({ report, title = "Research Report" }) {
  if (!report) return null;

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(report);
    } catch {
      // fallback
      const el = document.createElement("textarea");
      el.value = report;
      document.body.appendChild(el);
      el.select();
      document.execCommand("copy");
      document.body.removeChild(el);
    }
  };

  const handleDownload = () => {
    const blob = new Blob([report], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${title.replace(/\s+/g, "_")}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="animate-fade-in">
      {/* Action bar */}
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-bold gradient-text">{title}</h2>
        <div className="flex gap-2">
          <button
            onClick={handleCopy}
            className="px-4 py-2 rounded-xl glass text-sm text-text-secondary hover:text-text-primary hover:bg-glass-hover transition-all cursor-pointer flex items-center gap-2"
            id="copy-report-btn"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
            </svg>
            Copy
          </button>
          <button
            onClick={handleDownload}
            className="px-4 py-2 rounded-xl glass text-sm text-text-secondary hover:text-text-primary hover:bg-glass-hover transition-all cursor-pointer flex items-center gap-2"
            id="download-report-btn"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            Download
          </button>
        </div>
      </div>

      {/* Report content */}
      <div className="glass rounded-2xl p-6 sm:p-8 report-content">
        <Markdown>{report}</Markdown>
      </div>
    </div>
  );
}
