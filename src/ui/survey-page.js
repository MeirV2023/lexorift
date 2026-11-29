// Полноэкранная страница «Опрос» (#surveyPageView) в космическом стиле LEXORIFT (SRP)
import { actions } from '../core/events.js';
import { escapeHtml, pushAnalyticsEvent } from '../core/utils.js';
import { SURVEY_CONTENT } from '../data/survey-content.js';
import { sound } from '../services/sound-engine.js';
import { learnedWordsSet, state } from '../state/store.js';
import { arcadeTitleScreen, centerOverlay, surveyPageView } from './dom.js';

let _surveyBound = false;

const _draft = {
  rating: 0,
  likedTags: new Set(),
  likedText: '',
  dislikedTags: new Set(),
  dislikedText: '',
  wishTags: new Set(),
  wishText: '',
  contact: '',
  submitting: false,
  errorMsg: '',
  submitted: false
};

function getSurveyContent() {
  return SURVEY_CONTENT[state.nativeLang] || SURVEY_CONTENT.ru;
}

function resetSurveyDraft() {
  _draft.rating = 0;
  _draft.likedTags.clear();
  _draft.likedText = '';
  _draft.dislikedTags.clear();
  _draft.dislikedText = '';
  _draft.wishTags.clear();
  _draft.wishText = '';
  _draft.errorMsg = '';
  _draft.submitted = false;
  _draft.submitting = false;
}

function renderChipGroup(options, selectedSet, groupName, tone) {
  return options.map((opt) => {
    const active = selectedSet.has(opt.id);
    return `
      <button
        type="button"
        class="survey-chip tone-${escapeHtml(tone)}${active ? ' active' : ''}"
        data-survey-chip-group="${escapeHtml(groupName)}"
        data-survey-chip-id="${escapeHtml(opt.id)}"
        aria-pressed="${active ? 'true' : 'false'}"
      >
        <span class="survey-chip-icon" aria-hidden="true">${escapeHtml(opt.icon)}</span>
        <span>${escapeHtml(opt.label)}</span>
      </button>
    `;
  }).join('');
}

function renderSuccessCard(content) {
  return `
    <article class="bento-card survey-success-card">
      <div class="survey-success-orb" aria-hidden="true">✨</div>
      <span class="survey-success-badge">${escapeHtml(content.successBadge)}</span>
      <h2 class="survey-success-title">${escapeHtml(content.successTitle)}</h2>
      <p class="survey-success-text">${escapeHtml(content.successText)}</p>
      <div class="survey-success-actions">
        <button type="button" class="about-btn-primary" data-survey-action="play">
          <span>${escapeHtml(content.successPlayBtn)}</span>
        </button>
        <button type="button" class="about-btn-secondary" data-survey-action="blog">
          <span>${escapeHtml(content.successBlogBtn)}</span>
        </button>
        <button type="button" class="about-btn-ghost" data-survey-action="again">
          <span>${escapeHtml(content.successAgainBtn)}</span>
        </button>
      </div>
    </article>
  `;
}

export function openSurveyPage() {
  if (state.screenMode === 'play') {
    state.paused = true;
    state.decksOpenedFromPlay = true;
    state.screenMode = 'title';
    if (centerOverlay) centerOverlay.classList.add('hidden');
    if (arcadeTitleScreen) arcadeTitleScreen.hidden = false;
    document.body.classList.remove('mode-play');
    document.body.classList.add('mode-title');
  }

  actions.switchHomeSubView('survey');
}

export function renderSurveyPage() {
  if (!surveyPageView) return;

  const content = getSurveyContent();
  if (!_draft.contact && state.authUser && (state.authUser.email || state.authUser.name)) {
    _draft.contact = state.authUser.email || state.authUser.name;
  }

  const starsHtml = [1, 2, 3, 4, 5].map((num) => {
    const filled = _draft.rating >= num;
    const isExact = _draft.rating === num;
    const label = (content.ratingLabels && content.ratingLabels[num - 1]) || String(num);
    return `
      <button
        type="button"
        class="survey-star-btn${filled ? ' is-filled' : ''}${isExact ? ' is-selected' : ''}"
        data-survey-rating="${num}"
        aria-pressed="${isExact ? 'true' : 'false'}"
        title="${escapeHtml(label)}"
      >
        <span class="survey-star-glyph" aria-hidden="true">${filled ? '★' : '☆'}</span>
        <span class="survey-star-num">${num}</span>
      </button>
    `;
  }).join('');

  const ratingCaption = _draft.rating > 0 && content.ratingLabels
    ? content.ratingLabels[_draft.rating - 1]
    : content.sec1Sub;

  const bodyHtml = _draft.submitted
    ? renderSuccessCard(content)
    : `
      <form class="survey-form-stack" id="lexoriftSurveyForm" novalidate>
        <!-- 01. Общая оценка -->
        <section class="bento-card survey-section-card tone-amber">
          <div class="survey-sec-head">
            <span class="survey-sec-num" dir="ltr">${escapeHtml(content.sec1Num)}</span>
            <div>
              <h2 class="survey-sec-title">${escapeHtml(content.sec1Title)}</h2>
              <p class="survey-sec-sub survey-rating-caption">${escapeHtml(ratingCaption)}</p>
            </div>
          </div>
          <div class="survey-stars-row" role="group" aria-label="${escapeHtml(content.sec1Title)}">
            ${starsHtml}
          </div>
        </section>

        <!-- 02. Что нравится -->
        <section class="bento-card survey-section-card tone-emerald">
          <div class="survey-sec-head">
            <span class="survey-sec-num" dir="ltr">${escapeHtml(content.sec2Num)}</span>
            <div>
              <h2 class="survey-sec-title">${escapeHtml(content.sec2Title)}</h2>
              <p class="survey-sec-sub">${escapeHtml(content.sec2Sub)}</p>
            </div>
          </div>
          <div class="survey-chips-grid">
            ${renderChipGroup(content.likedOptions, _draft.likedTags, 'liked', 'emerald')}
          </div>
          <textarea
            class="survey-textarea"
            data-survey-field="likedText"
            rows="3"
            maxlength="1200"
            placeholder="${escapeHtml(content.likedPlaceholder)}"
          >${escapeHtml(_draft.likedText)}</textarea>
        </section>

        <!-- 03. Что не нравится / улучшить -->
        <section class="bento-card survey-section-card tone-rose">
          <div class="survey-sec-head">
            <span class="survey-sec-num" dir="ltr">${escapeHtml(content.sec3Num)}</span>
            <div>
              <h2 class="survey-sec-title">${escapeHtml(content.sec3Title)}</h2>
              <p class="survey-sec-sub">${escapeHtml(content.sec3Sub)}</p>
            </div>
          </div>
          <div class="survey-chips-grid">
            ${renderChipGroup(content.dislikedOptions, _draft.dislikedTags, 'disliked', 'rose')}
          </div>
          <textarea
            class="survey-textarea"
            data-survey-field="dislikedText"
            rows="3"
            maxlength="1200"
            placeholder="${escapeHtml(content.dislikedPlaceholder)}"
          >${escapeHtml(_draft.dislikedText)}</textarea>
        </section>

        <!-- 04. Что ещё добавить -->
        <section class="bento-card survey-section-card tone-violet">
          <div class="survey-sec-head">
            <span class="survey-sec-num" dir="ltr">${escapeHtml(content.sec4Num)}</span>
            <div>
              <h2 class="survey-sec-title">${escapeHtml(content.sec4Title)}</h2>
              <p class="survey-sec-sub">${escapeHtml(content.sec4Sub)}</p>
            </div>
          </div>
          <div class="survey-chips-grid">
            ${renderChipGroup(content.wishOptions, _draft.wishTags, 'wish', 'violet')}
          </div>
          <textarea
            class="survey-textarea"
            data-survey-field="wishText"
            rows="3"
            maxlength="1200"
            placeholder="${escapeHtml(content.wishPlaceholder)}"
          >${escapeHtml(_draft.wishText)}</textarea>
        </section>

        <!-- Контакт и кнопка отправки -->
        <section class="bento-card survey-submit-card">
          <label class="survey-contact-label">
            <span>${escapeHtml(content.contactLabel)}</span>
            <input
              type="text"
              class="survey-contact-input"
              data-survey-field="contact"
              maxlength="140"
              value="${escapeHtml(_draft.contact)}"
              placeholder="${escapeHtml(content.contactPlaceholder)}"
            />
          </label>

          ${_draft.errorMsg ? `<div class="survey-error-banner" role="alert">⚠️ ${escapeHtml(_draft.errorMsg)}</div>` : ''}

          <div class="survey-submit-row">
            <button
              type="submit"
              class="survey-submit-btn"
              ${_draft.submitting ? 'disabled' : ''}
            >
              ${escapeHtml(_draft.submitting ? content.submittingBtn : content.submitBtn)}
            </button>
            <button type="button" class="about-btn-ghost" data-survey-action="blog">
              <span>${escapeHtml(content.blogLinkBtn)}</span>
            </button>
          </div>
        </section>
      </form>
    `;

  surveyPageView.innerHTML = `
    <header class="about-hero-card survey-hero-card">
      <div class="about-planet-fx survey-planet-fx" aria-hidden="true"></div>
      <div class="about-hero-copy">
        <span class="about-hero-kicker">${escapeHtml(content.kicker)}</span>
        <h1 class="about-hero-title">${escapeHtml(content.heroTitle)}</h1>
        <p class="about-hero-sub">${escapeHtml(content.heroSubtitle)}</p>
      </div>
      <div class="survey-hero-badge-pill">
        <span aria-hidden="true">💌</span>
        <span>${escapeHtml(content.heroBadge)}</span>
      </div>
    </header>

    ${bodyHtml}
  `;
}

async function handleSurveySubmit() {
  if (_draft.submitting) return;
  const content = getSurveyContent();

  const hasContent = Boolean(
    _draft.rating > 0 ||
    _draft.likedTags.size > 0 || _draft.likedText.trim() ||
    _draft.dislikedTags.size > 0 || _draft.dislikedText.trim() ||
    _draft.wishTags.size > 0 || _draft.wishText.trim()
  );

  if (!hasContent) {
    _draft.errorMsg = content.validationErr;
    renderSurveyPage();
    return;
  }

  _draft.submitting = true;
  _draft.errorMsg = '';
  renderSurveyPage();

  const payload = {
    rating: _draft.rating || null,
    likedTags: Array.from(_draft.likedTags),
    likedText: _draft.likedText.trim(),
    dislikedTags: Array.from(_draft.dislikedTags),
    dislikedText: _draft.dislikedText.trim(),
    wishTags: Array.from(_draft.wishTags),
    wishText: _draft.wishText.trim(),
    contact: _draft.contact.trim(),
    uiLang: state.nativeLang || 'ru',
    targetLang: state.targetLang || 'de',
    deviceType: window.innerWidth <= 768 ? 'mobile' : 'desktop',
    learnedCount: learnedWordsSet.size
  };

  try {
    const isHttp = location.protocol === 'http:' || location.protocol === 'https:';
    if (isHttp) {
      const resp = await fetch('/api/survey', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (!resp.ok && resp.status !== 404) {
        throw new Error(`HTTP ${resp.status}`);
      }
    }

    pushAnalyticsEvent('lexorift_survey_submit', {
      rating: payload.rating || 0,
      liked_count: payload.likedTags.length,
      disliked_count: payload.dislikedTags.length,
      wish_count: payload.wishTags.length,
      ui_lang: payload.uiLang
    });

    _draft.submitting = false;
    _draft.submitted = true;
    renderSurveyPage();
    if (arcadeTitleScreen) {
      arcadeTitleScreen.scrollTo({ top: 0, behavior: 'smooth' });
    }
  } catch (_) {
    _draft.submitting = false;
    _draft.errorMsg = content.networkErr;
    renderSurveyPage();
  }
}

export function bindSurveyPageEvents() {
  if (_surveyBound || !surveyPageView) return;
  _surveyBound = true;

  surveyPageView.addEventListener('click', (e) => {
    const target = e.target;
    if (!target || !target.closest) return;

    const starBtn = target.closest('[data-survey-rating]');
    if (starBtn) {
      sound.init();
      const val = Number(starBtn.getAttribute('data-survey-rating')) || 0;
      _draft.rating = (_draft.rating === val) ? 0 : val;
      _draft.errorMsg = '';
      renderSurveyPage();
      return;
    }

    const chipBtn = target.closest('[data-survey-chip-group]');
    if (chipBtn) {
      sound.init();
      const group = chipBtn.getAttribute('data-survey-chip-group');
      const id = chipBtn.getAttribute('data-survey-chip-id');
      const setRef = group === 'liked'
        ? _draft.likedTags
        : (group === 'disliked' ? _draft.dislikedTags : _draft.wishTags);
      if (setRef && id) {
        if (setRef.has(id)) setRef.delete(id);
        else setRef.add(id);
        _draft.errorMsg = '';
        renderSurveyPage();
      }
      return;
    }

    const actBtn = target.closest('[data-survey-action]');
    if (actBtn) {
      sound.init();
      const act = actBtn.getAttribute('data-survey-action');
      if (act === 'play') {
        actions.launchFromTitleScreen();
      } else if (act === 'blog') {
        actions.openBlogPage();
      } else if (act === 'again') {
        resetSurveyDraft();
        renderSurveyPage();
      }
    }
  });

  surveyPageView.addEventListener('input', (e) => {
    const el = e.target;
    if (!el || !el.getAttribute) return;
    const field = el.getAttribute('data-survey-field');
    if (field && Object.prototype.hasOwnProperty.call(_draft, field)) {
      _draft[field] = el.value;
      if (_draft.errorMsg) {
        _draft.errorMsg = '';
        const errEl = surveyPageView.querySelector('.survey-error-banner');
        if (errEl) errEl.remove();
      }
    }
  });

  surveyPageView.addEventListener('submit', (e) => {
    if (e.target && e.target.id === 'lexoriftSurveyForm') {
      e.preventDefault();
      sound.init();
      handleSurveySubmit();
    }
  });
}
