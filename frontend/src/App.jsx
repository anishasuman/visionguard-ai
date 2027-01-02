/*
 * Beginner note (Anisha):
 * This is my React page. It has 3 simple parts:
 * 1. choose an image and show its preview,
 * 2. send the image to the NestJS backend when the button is clicked,
 * 3. draw green boxes on the image and list the results below.
 * Box positions use percentages, so they stay correct at any screen size.
 */

import { useMemo, useState } from 'react';

// Locally the NestJS backend runs on port 3000. On Vercel the API is
// on the same domain (a serverless function), so the base URL is empty.
const API_URL =
  import.meta.env.VITE_API_URL ??
  (import.meta.env.DEV ? 'http://localhost:3000' : '');

export default function App() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const previewUrl = useMemo(
    () => (file ? URL.createObjectURL(file) : ''),
    [file],
  );
  const detections = result?.result?.detections ?? [];
  const image = result?.result?.image;

  async function analyze() {
    if (!file) return;
    setLoading(true);
    setError('');
    try {
      const form = new FormData();
      form.append('file', file);
      const response = await fetch(`${API_URL}/detections/analyze`, {
        method: 'POST',
        body: form,
      });
      if (!response.ok) throw new Error('Analysis failed. Is the backend running?');
      setResult(await response.json());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="page">
      <header>
        <p className="eyebrow">Computer Vision + Microservices</p>
        <h1>VisionGuard AI</h1>
        <p>Upload an image and detect objects with a Python inference service.</p>
        <p className="author">Built by Anisha</p>
      </header>

      <section className="card">
        <input
          type="file"
          accept="image/*"
          onChange={(event) => {
            setFile(event.target.files?.[0] ?? null);
            setResult(null);
          }}
        />
        <button disabled={!file || loading} onClick={analyze}>
          {loading ? 'Analyzing…' : 'Analyze image'}
        </button>
        {error && <p className="error">{error}</p>}
      </section>

      {previewUrl && (
        <section className="card">
          <div className="image-wrap">
            <img src={previewUrl} alt="Uploaded preview" />
            {image &&
              detections.map((d, index) => (
                <span
                  key={index}
                  className="box"
                  style={{
                    left: `${(d.x_min / image.width) * 100}%`,
                    top: `${(d.y_min / image.height) * 100}%`,
                    width: `${((d.x_max - d.x_min) / image.width) * 100}%`,
                    height: `${((d.y_max - d.y_min) / image.height) * 100}%`,
                  }}
                >
                  {d.label} {Math.round(d.confidence * 100)}%
                </span>
              ))}
          </div>

          {result && (
            <>
              <h2>
                {result.result.total} object(s) detected in{' '}
                {result.result.inference_ms} ms
              </h2>
              <ul>
                {detections.map((d, index) => (
                  <li key={index}>
                    <strong>{d.label}</strong> — {Math.round(d.confidence * 100)}%
                    confidence, box ({d.x_min}, {d.y_min}) to ({d.x_max}, {d.y_max})
                  </li>
                ))}
              </ul>
            </>
          )}
        </section>
      )}
      <footer className="footer">
        VisionGuard AI · Designed and built by Anisha
      </footer>
    </main>
  );
}
