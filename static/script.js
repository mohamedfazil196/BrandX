
// ── Custom Dropdown Logic ────────────────────
function initCustomSelects() {
  document.querySelectorAll('.custom-select').forEach(cs => {
    const trigger = cs.querySelector('.cs-trigger');
    const label   = cs.querySelector('.cs-label');
    const options = cs.querySelectorAll('.cs-option');
    const hiddenId = cs.id.replace('cselect-', '');
    const hiddenInput = document.getElementById(hiddenId);

    trigger.addEventListener('click', (e) => {
      e.stopPropagation();
      // Close all others
      document.querySelectorAll('.custom-select.open').forEach(o => {
        if (o !== cs) o.classList.remove('open');
      });
      cs.classList.toggle('open');
    });

    options.forEach(opt => {
      opt.addEventListener('click', () => {
        const val  = opt.dataset.value;
        const text = opt.textContent;
        label.textContent = text;
        trigger.classList.add('selected');
        hiddenInput.value = val;

        options.forEach(o => o.classList.remove('selected'));
        opt.classList.add('selected');
        cs.classList.remove('open');
      });
    });
  });

  // Close on outside click
  document.addEventListener('click', () => {
    document.querySelectorAll('.custom-select.open').forEach(cs => {
      cs.classList.remove('open');
    });
  });
}

initCustomSelects();


// ── Screen navigation ────────────────────────
let apiResult = null;

function goto(n) {
  document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
  const el = document.getElementById('s' + n);
  el.classList.add('active');
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function restart() {
  apiResult = null;
  document.getElementById('brandForm').reset();
  goto(1);
}

// ── Form submit ──────────────────────────────
document.getElementById('brandForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const errMsg = document.getElementById('errMsg');
  errMsg.style.display = 'none';

  const idea     = document.getElementById('idea').value.trim();
  const brand    = document.getElementById('brand').value.trim();
  const category = document.getElementById('category').value;
  const mood     = document.getElementById('mood').value;

  if (!idea || !category || !mood) {
    errMsg.textContent = 'Please fill in all required fields (idea, category, and mood).';
    errMsg.style.display = 'block';
    return;
  }

  // Go to loading screen
  goto(4);
  animateLoadSteps();

  // Store params globally for logo regeneration
  window._lastParams = { idea, brand, category, mood };

  try {
    const res = await fetch('/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ idea, brand, category, mood })
    });
    const data = await res.json();

    if (data.status === 'success') {
      populateDNA(data);
      goto(5);
    } else {
      goto(3);
      errMsg.textContent = data.message || 'Generation failed. Please try again.';
      errMsg.style.display = 'block';
    }
  } catch (err) {
    goto(3);
    errMsg.textContent = 'Network error. Is the server running?';
    errMsg.style.display = 'block';
  }
});

// ── Animate loading steps ────────────────────
function animateLoadSteps() {
  const steps = document.querySelectorAll('.load-steps li');
  steps.forEach(s => { s.classList.remove('visible', 'done'); });
  steps.forEach((li, i) => {
    const delay = parseInt(li.dataset.delay || 0);
    setTimeout(() => li.classList.add('visible'), delay);
    if (i > 0) {
      setTimeout(() => steps[i - 1].classList.add('done'), delay);
    }
  });
}

// ── Populate Brand DNA ───────────────────────
function populateDNA(data) {
  const ai = data.ai;

  // Header
  document.getElementById('dnaName').textContent   = ai.final_brand_name;
  document.getElementById('dnaSlogan').textContent = `"${ai.slogan_english}"`;

  // Logo image
  const img    = document.getElementById('logoImg');
  const loader = document.getElementById('logoLoader');
  if (data.image_b64) {
    img.src = data.image_b64;
    img.style.display = 'block';
    loader.style.display = 'none';
  } else {
    loader.textContent = 'Logo unavailable';
  }

  // Colors
  const pc = data.predicted_color;
  document.getElementById('chipPrimary').style.backgroundColor = pc;
  document.getElementById('chipPrimaryName').textContent       = pc;
  document.getElementById('chipPrimaryHex').textContent        = pc;

  document.getElementById('chipAlt').style.backgroundColor = ai.alternate_color_hex;
  document.getElementById('chipAltName').textContent        = ai.alternate_color_name;
  document.getElementById('chipAltHex').textContent         = ai.alternate_color_hex;

  document.getElementById('psychoText').textContent     = ai.primary_color_psychology;

  // Typography
  document.getElementById('typoDisplay').textContent = ai.typography_pairing;

  // Right column
  document.getElementById('coreIdentity').textContent   = ai.meaning;
  document.getElementById('targetAudience').textContent  = ai.target_audience;

  // Tagline variations
  if (ai.tagline_1) document.getElementById('tl1Text').textContent = ai.tagline_1;
  if (ai.tagline_2) document.getElementById('tl2Text').textContent = ai.tagline_2;
  if (ai.tagline_3) document.getElementById('tl3Text').textContent = ai.tagline_3;

  // Values (animated tags)
  const valContainer = document.getElementById('brandValues');
  valContainer.innerHTML = '';
  (ai.brand_values || []).forEach((v, i) => {
    const span = document.createElement('span');
    span.className = 'val-tag';
    span.textContent = v;
    span.style.animationDelay = `${i * 120}ms`;
    valContainer.appendChild(span);
  });

  // Slogans
  document.getElementById('sloganEng').textContent = ai.slogan_english;
  document.getElementById('sloganTam').textContent = ai.slogan_tamil;
  document.getElementById('sloganHin').textContent = ai.slogan_hindi;

  // Ad Headlines
  if (ai.ad_headline_1) document.getElementById('adH1').textContent = ai.ad_headline_1;
  if (ai.ad_headline_2) document.getElementById('adH2').textContent = ai.ad_headline_2;
  if (ai.ad_headline_3) document.getElementById('adH3').textContent = ai.ad_headline_3;

  // Social Media Bios
  if (ai.social_bio_instagram) document.getElementById('bioInsta').textContent   = ai.social_bio_instagram;
  if (ai.social_bio_linkedin)  document.getElementById('bioLinkedin').textContent = ai.social_bio_linkedin;

  // Show regen logo button
  document.getElementById('logoActions').style.display = 'flex';
}

// ── Copy to clipboard ────────────────────────
function copyText(elemId) {
  const text = document.getElementById(elemId).textContent;
  navigator.clipboard.writeText(text).then(() => {
    const btn = document.querySelector(`[onclick="copyText('${elemId}')"]`);
    if (btn) { btn.textContent = '✓ Copied!'; btn.classList.add('copied'); setTimeout(() => { btn.textContent = 'Copy'; btn.classList.remove('copied'); }, 2000); }
  });
}

// ── Regenerate Logo Only ─────────────────────
async function regenLogo() {
  const img    = document.getElementById('logoImg');
  const loader = document.getElementById('logoLoader');
  const btn    = document.getElementById('regenLogoBtn');
  const dlBtn  = document.querySelector('.dl-btn');

  img.style.display    = 'none';
  loader.style.display = 'block';
  loader.textContent   = 'Regenerating logo…';
  btn.disabled = true;
  if (dlBtn) dlBtn.disabled = true;

  try {
    const res  = await fetch('/regen-logo', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(window._lastParams)
    });
    const data = await res.json();
    if (data.image_b64) {
      img.src              = data.image_b64;
      img.style.display    = 'block';
      loader.style.display = 'none';
    } else {
      loader.textContent = 'Try regenerating again.';
    }
  } catch (e) {
    loader.textContent = 'Error. Try again.';
  } finally {
    btn.disabled = false;
    if (dlBtn) dlBtn.disabled = false;
  }
}

// ── Download Logo ─────────────────────────────
function downloadLogo() {
  const img = document.getElementById('logoImg');
  if (!img.src) return;
  const a = document.createElement('a');
  a.href = img.src;
  a.download = (document.getElementById('dnaName').textContent || 'logo') + '_logo.png';
  a.click();
}

// ── Select Tagline ────────────────────────────
function selectTagline(id) {
  document.querySelectorAll('.tagline-item').forEach(t => t.classList.remove('selected'));
  document.getElementById(id).classList.add('selected');
  const text = document.getElementById(id + 'Text').textContent;
  document.getElementById('dnaSlogan').textContent = '"' + text + '"';
}
