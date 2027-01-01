const choices = document.querySelectorAll('.switch a');

function showExample(hash) {
  const active = [...choices].find(link => link.hash === hash) || choices[0];
  for (const link of choices) {
    const selected = active === link;
    link.setAttribute('aria-current', String(selected));
    document.querySelector(link.hash).hidden = !selected;
  }
}

function syncLocation() {
  if (['#sales', '#export', ''].includes(location.hash)) showExample(location.hash);
  const target = document.getElementById(location.hash.slice(1));
  if (target instanceof HTMLDetailsElement) target.open = true;
}

for (const link of choices) {
  link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (location.hash !== link.hash) history.pushState(null, '', link.hash);
    showExample(link.hash);
  });
}
window.addEventListener('hashchange', syncLocation);
showExample(location.hash);
syncLocation();

for (const exercise of document.querySelectorAll('.exercise')) {
  const button = exercise.querySelector('button');
  const prompt = exercise.querySelector('blockquote');
  const status = exercise.querySelector('[role="status"]');
  button.hidden = false;
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(prompt.textContent);
      status.textContent = 'Copied';
    } catch {
      const range = document.createRange();
      range.selectNodeContents(prompt);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      status.textContent = 'Text selected. Copy it manually.';
    }
  });
  exercise.addEventListener('toggle', () => { status.textContent = ''; });
}
