// Client-side SHA-256 verification using SubtleCrypto (external script for strict CSP)
window.addEventListener('DOMContentLoaded', () => {
  const container = document.getElementById('hash-verifier-widget');
  const fileInput = document.getElementById('verify-file-input');
  const verifyBtn = document.getElementById('verify-btn');
  const resultEl = document.getElementById('verify-result');

  if (!container || !fileInput || !verifyBtn || !resultEl) return;

  const expectedHash = (container.dataset.expectedHash || '').trim();

  async function computeSHA256(file) {
    const buffer = await file.arrayBuffer();
    const hashBuf = await crypto.subtle.digest('SHA-256', buffer);
    const hashArr = Array.from(new Uint8Array(hashBuf));
    return hashArr.map((b) => b.toString(16).padStart(2, '0')).join('');
  }

  verifyBtn.addEventListener('click', async () => {
    const file = fileInput.files && fileInput.files[0];
    if (!file) {
      resultEl.className = 'verify-result fail';
      resultEl.textContent = 'Please select a file first.';
      return;
    }

    verifyBtn.textContent = 'Computing...';
    verifyBtn.disabled = true;

    try {
      const hash = await computeSHA256(file);
      const match = hash.toLowerCase() === expectedHash.toLowerCase();
      resultEl.className = `verify-result ${match ? 'pass' : 'fail'}`;
      resultEl.textContent = match
        ? `✓ PASS — Hash matches. Document is authentic. (${hash.slice(0, 16)}...)`
        : `✗ FAIL — Hash does not match! Expected: ${expectedHash.slice(0, 16)}... Got: ${hash.slice(0, 16)}...`;
    } catch (err) {
      resultEl.className = 'verify-result fail';
      resultEl.textContent = `Error computing hash: ${err && err.message ? err.message : err}`;
    }

    verifyBtn.textContent = 'Verify';
    verifyBtn.disabled = false;
  });
});
