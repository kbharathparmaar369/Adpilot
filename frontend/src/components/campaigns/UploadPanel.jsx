import { useState } from "react";
import { uploadCsv } from "../../services/campaignService";
import { getErrorMessage } from "../../utils/errors";

export default function UploadPanel({ onUploaded }) {
  const [file, setFile] = useState(null);
  const [inputKey, setInputKey] = useState(0); // changing the key clears the file input
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [summary, setSummary] = useState(null);

  async function handleUpload() {
    setError("");
    setSummary(null);
    setUploading(true);
    try {
      const result = await uploadCsv(file);
      setSummary(result);
      setFile(null);
      setInputKey((key) => key + 1);
      onUploaded();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setUploading(false);
    }
  }

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5">
      <h2 className="font-medium text-slate-900">Import campaign data</h2>
      <p className="mb-3 text-sm text-slate-500">
        Upload a CSV report (max 5 MB). Invalid rows are skipped and listed below.
      </p>

      <div className="flex flex-wrap items-center gap-3">
        <input
          key={inputKey}
          type="file"
          accept=".csv"
          onChange={(e) => setFile(e.target.files[0] || null)}
          className="text-sm"
        />
        <button
          onClick={handleUpload}
          disabled={!file || uploading}
          className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
        >
          {uploading ? "Uploading..." : "Upload"}
        </button>
      </div>

      {error && (
        <p className="mt-3 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>
      )}

      {summary && (
        <div className="mt-4 text-sm">
          <p className="rounded-lg bg-green-50 p-3 text-green-800">
            {summary.filename}: imported {summary.rows_imported} of {summary.rows_in_file} rows
            ({summary.campaigns_created} new campaigns).
            {summary.rows_skipped_existing > 0 &&
              ` ${summary.rows_skipped_existing} rows already existed and were skipped.`}
            {summary.rows_skipped_invalid > 0 &&
              ` ${summary.rows_skipped_invalid} rows were invalid and skipped.`}
          </p>
          {summary.errors.length > 0 && (
            <div className="mt-3 max-h-48 overflow-y-auto rounded-lg border border-amber-200 bg-amber-50 p-3">
              {summary.errors.map((item) => (
                <p key={item.row} className="text-amber-900">
                  Row {item.row}: {item.message}
                </p>
              ))}
              {summary.errors_truncated && (
                <p className="mt-1 text-amber-700">...and more rows with errors.</p>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
