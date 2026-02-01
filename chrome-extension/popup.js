/**
 * Chess Assistant Popup Script
 */

const BACKEND_URL = 'http://localhost:5000';

async function checkBackend() {
  const statusDot = document.getElementById('statusDot');
  const statusText = document.getElementById('statusText');

  try {
    const response = await fetch(`${BACKEND_URL}/health`, {
      method: 'GET',
      mode: 'cors'
    });

    if (response.ok) {
      statusDot.classList.add('connected');
      statusText.textContent = 'Backend connected';
    } else {
      throw new Error('Backend not responding');
    }
  } catch (error) {
    statusDot.classList.remove('connected');
    statusText.textContent = 'Backend not running';
  }
}

// Check on popup open
checkBackend();
