const API_URL = 'http://127.0.0.1:8000/identify'

const fileInput = document.getElementById('file');
const submitBtn = document.getElementById('submit');
const statusEl = document.getElementById('status');
const resultsEl = document.getElementById('results');

submitBtn.addEventListener('click', async () => {
    const file = fileInput.files?.[0];
    if (!file) {
        statusEl.textContent = "Please choose an audio file.";
        return;
    }
    
    statusEl.textContent = "Uploading & processing…";

    try {
        const form = new FormData();
        form.append("file", file);

        const res = await fetch(API_URL, {
            method: "POST",
            body: form
        });

        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.detail || `HTTP ${res.status}`);
        }

        const data = await res.json();

        resultsEl.innerHTML = "";
        (data.results || []).forEach(item => {
          const li = document.createElement('li');
          const title = item.title ?? "(unknown title)";
          const artist = item.subtitle ?? "(unknown artist)";
          li.textContent = `${title} - ${artist}`;
          resultsEl.appendChild(li);
        });

        if (data.results.length === 1) {
            statusEl.textContent = `Done: 1 unique match.`;
        } else {
            statusEl.textContent = `Done: ${data.results?.length ?? 0} unique matches.`;
        }
        
    } catch (e) {
        statusEl.textContent = `Error: ${e.message}`;
    }
});