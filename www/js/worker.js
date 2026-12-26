// Runs Google's hand and body trackers off the main thread, so a slow look never makes the game stutter.
import { HandLandmarker, PoseLandmarker } from '@mediapipe/tasks-vision';

let hand = null, body = null, files = null, last = 0;
const set = () => ({ wasmLoaderPath: files.loader, wasmBinaryPath: files.wasm });
const model = name => new Uint8Array(files[name].slice(0));

async function make(name) {
  if (hand) { try { hand.close(); } catch { /* already gone */ } hand = null; }
  hand = await HandLandmarker.createFromOptions(set(), { baseOptions: { modelAssetBuffer: model(name), delegate: 'CPU' }, runningMode: 'VIDEO', numHands: 1, minHandDetectionConfidence: 0.35, minHandPresenceConfidence: 0.4, minTrackingConfidence: 0.3 });
  if (!body) body = await PoseLandmarker.createFromOptions(set(), { baseOptions: { modelAssetBuffer: model('body'), delegate: 'CPU' }, runningMode: 'IMAGE', numPoses: 1, minPoseDetectionConfidence: 0.4 });
}

onmessage = async ({ data: m }) => {
  if (m.files) files = m.files;
  if (m.setup) {
    try { await make(m.setup); postMessage({ ready: m.setup }); } catch (e) { postMessage({ failed: m.setup, why: String(e && e.message || e) }); }
    return;
  }
  if (!m.frame) return;
  const t0 = performance.now(), out = { t: m.t, kind: m.kind };
  try {
    if (m.kind === 'body') {
      const r = body.detect(m.frame); if (r.landmarks.length) out.body = r.landmarks[0].map(q => [q.x, q.y, q.visibility]);
    } else {
      last = Math.max(last + 1, Math.round(m.t)); const r = hand.detectForVideo(m.frame, last);
      if (r.landmarks.length) out.hand = { p: r.landmarks[0].map(q => [q.x, q.y]), w: r.worldLandmarks[0].map(q => [q.x, q.y, q.z]) };
    }
  } catch (e) { out.why = String(e && e.message || e); }
  m.frame.close(); out.ms = performance.now() - t0; postMessage(out);
};
