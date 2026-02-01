/**
 * Chess Assistant Background Service Worker
 */

const BACKEND_URL = 'http://localhost:5000';

// Listen for messages from content script or popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'analyze') {
    analyzePosition(request.fen, request.moveHistory)
      .then(result => sendResponse({ success: true, data: result }))
      .catch(error => sendResponse({ success: false, error: error.message }));
    return true; // Keep channel open for async response
  }

  if (request.action === 'checkHealth') {
    checkBackendHealth()
      .then(healthy => sendResponse({ healthy }))
      .catch(() => sendResponse({ healthy: false }));
    return true;
  }
});

async function analyzePosition(fen, moveHistory = []) {
  const response = await fetch(`${BACKEND_URL}/analyze`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ fen, move_history: moveHistory })
  });

  if (!response.ok) {
    throw new Error(`Server error: ${response.status}`);
  }

  return response.json();
}

async function checkBackendHealth() {
  const response = await fetch(`${BACKEND_URL}/health`);
  return response.ok;
}

// Log when service worker starts
console.log('Chess Assistant service worker started');
