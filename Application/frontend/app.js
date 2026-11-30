const $ = (id) => document.getElementById(id);
const SESSION_KEY = 'ai-game-master-session';
let sessionId = localStorage.getItem(SESSION_KEY) || `player-${crypto.randomUUID()}`;
const hadSavedSession = Boolean(localStorage.getItem(SESSION_KEY));
let currentState = null;
let latestDebug = null;
let lastFailedInput = "";
localStorage.setItem(SESSION_KEY, sessionId);

function addStory(text, role = 'narrator', rejected = false) {
  const article = document.createElement('article');
  article.className = `story-entry ${role}-entry${rejected ? ' rejected-entry' : ''}`;
  const p = document.createElement('p');
  p.textContent = text;
  article.appendChild(p);
  $('story').appendChild(article);
  $('story').scrollTop = $('story').scrollHeight;
}

function setBusy(busy) {
  const ended = currentState && currentState.status !== 'playing';
  $('send').disabled = busy || ended;
  $('command').disabled = busy || ended;
  $('send').textContent = busy ? 'Thinking…' : ended ? 'Game ended' : 'Send';
}

function updateState(state) {
  currentState = state;
  $('health').textContent = state.health;
  $('coins').textContent = state.coins;
  $('inventory-count').textContent = `${state.inventory.length} / 5`;
  $('inventory').replaceChildren();
  if (!state.inventory.length) {
    const li = document.createElement('li'); li.className = 'muted'; li.textContent = 'Nothing yet'; $('inventory').appendChild(li);
  } else {
    state.inventory.forEach(item => { const li = document.createElement('li'); li.textContent = item.replaceAll('_', ' '); $('inventory').appendChild(li); });
  }
  $('status-pill').textContent = state.status.toUpperCase();
  $('status-pill').className = `pill pill-${state.status}`;
  if (state.status !== 'playing') {
    $('command').placeholder = 'This adventure has ended. Start a new game to play again.';
  } else {
    $('command').placeholder = 'What would you like to do? e.g. take the rope and go east';
  }
  setBusy(false);
}

function renderDebug(data) {
  latestDebug = data;
  const box = $('debug-content');
  box.replaceChildren();
  const title = document.createElement('h4'); title.textContent = 'API response'; box.appendChild(title);
  const pre = document.createElement('pre'); pre.textContent = JSON.stringify(data, null, 2); box.appendChild(pre);
}

async function api(path, body) {
  const response = await fetch(path, {
    method: body ? 'POST' : 'GET',
    headers: body ? {'Content-Type': 'application/json'} : {},
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || data.detail?.error || data.detail || 'Request failed');
  return data;
}

async function newGame() {
  sessionId = `player-${crypto.randomUUID()}`;
  localStorage.setItem(SESSION_KEY, sessionId);
  const data = await api('/api/new', {session_id: sessionId});
  $('story').replaceChildren();
  addStory('Your adventure begins. Look around, inspect your surroundings, or try one of the example commands.', 'system');
  updateState(data.state);
  $('room-name').textContent = data.state.room.replaceAll('_', ' ');
  $('room-description').textContent = 'The world is ready. Type a command to explore.';
  try { const detail = await api('/api/state?session_id=' + encodeURIComponent(sessionId)); $('room-name').textContent = detail.room_name; $('room-description').textContent = detail.description; } catch (_) {}
  renderDebug({event: 'new_game', state: data.state});
  $('command').focus();
}

$('command-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  const input = $('command').value.trim();
  if (!input) return;
  if (!currentState) { addStory('Start a new game before sending a command.', 'system'); return; }
  addStory(input, 'player');
  $('command').value = '';
  $('clarification').classList.add('hidden');
  $('retry-panel').classList.add('hidden');
  lastFailedInput = input;
  setBusy(true);
  const started = performance.now();
  try {
    const data = await api('/api/turn', {session_id: sessionId, input});
    addStory(data.narration, 'narrator', data.actions.some(a => !a.valid));
    updateState(data.state);
    if (data.needs_clarification) {
      $('clarification').textContent = data.narration;
      $('clarification').classList.remove('hidden');
    }
    try { renderDebug(await api('/api/debug?session_id=' + encodeURIComponent(sessionId))); } catch (_) { renderDebug({...data, client_elapsed_ms: Math.round(performance.now() - started)}); }
    const stateInfo = await api('/api/state?session_id=' + encodeURIComponent(sessionId));
    if (stateInfo.room_name) $('room-name').textContent = stateInfo.room_name;
    if (stateInfo.description) $('room-description').textContent = stateInfo.description;
  } catch (error) {
    addStory('The storyteller lost their train of thought. Your game state was not changed. Try again.', 'system', true);
    $('retry-panel').classList.remove('hidden');
  } finally {
    setBusy(false);
    $('command').focus();
  }
});

$('new-game').addEventListener('click', async () => {
  try { await newGame(); } catch (e) { addStory(e.message, 'system', true); }
});
$('save-game').addEventListener('click', async () => {
  try { const data = await api('/api/save', {session_id: sessionId}); addStory('Your progress has been saved.', 'system'); renderDebug(data); }
  catch (e) { addStory(e.message, 'system', true); }
});
$('load-game').addEventListener('click', async () => {
  try {
    const data = await api('/api/load', {session_id: sessionId});
    updateState(data.state);
    const detail = await api('/api/state?session_id=' + encodeURIComponent(sessionId));
    $('room-name').textContent = detail.room_name || data.state.room.replaceAll('_', ' ');
    $('room-description').textContent = detail.description || '';
    addStory('Your saved adventure has been restored.', 'system');
    renderDebug(data);
  } catch (e) { addStory('No saved game was found for this session. Start a new game first.', 'system', true); }
});
$('debug-toggle').addEventListener('change', (e) => $('debug-content').classList.toggle('hidden', !e.target.checked));
$('retry-turn').addEventListener('click', () => { $('command').value = lastFailedInput; $('command-form').requestSubmit(); });
document.querySelectorAll('[data-command]').forEach(button => button.addEventListener('click', () => { $('command').value = button.dataset.command; $('command-form').requestSubmit(); }));

(async () => {
  try {
    const info = await api('/api/startup-info');
    $('mode-pill').textContent = info.mock_llm ? 'MOCK MODE' : info.model;
    $('mode-pill').classList.add('pill-playing');
    if (hadSavedSession) {
      try {
        const saved = await api('/api/load', {session_id: sessionId});
        updateState(saved.state);
        addStory('Your saved adventure has been restored.', 'system');
        const detail = await api('/api/state?session_id=' + encodeURIComponent(sessionId));
        $('room-name').textContent = detail.room_name || saved.state.room.replaceAll('_', ' ');
        $('room-description').textContent = detail.description || '';
        renderDebug(saved);
      } catch (_) { await newGame(); }
    } else { await newGame(); }
  } catch (e) {
    $('mode-pill').textContent = 'Setup required';
    addStory(e.message, 'system', true);
  }
})();
