// Полноэкранная страница «Блог» (#blogPageView) с интерактивной витриной оружия и живым тестом озвучки (SRP)
import { actions } from '../core/events.js';
import { escapeHtml } from '../core/utils.js';
import { ALL_LANG_CODES } from '../config/constants.js';
import { WEAPONS } from '../config/weapons.js';
import { BLOG_CATEGORIES, BLOG_CONTENT, BLOG_VOICE_DEMOS } from '../data/blog-content.js';
import { sound } from '../services/sound-engine.js';
import { ttsManager } from '../services/tts-service.js';
import { isWeaponUnlocked, learnedWordsSet, state } from '../state/store.js';
import { equipWeapon } from '../engine/weapon-vfx.js';
import { arcadeTitleScreen, blogPageView, centerOverlay } from './dom.js';

let _blogBound = false;

function getBlogContent() {
  return BLOG_CONTENT[state.nativeLang] || BLOG_CONTENT.ru;
}

function renderWeaponsShowcase(content) {
  const learnedCount = learnedWordsSet.size;
  const lang = state.nativeLang || 'ru';

  const cardsHtml = WEAPONS.map((w) => {
    const unlocked = isWeaponUnlocked(w);
    const active = state.weaponId === w.id;
    const rem = Math.max(0, w.unlockWords - learnedCount);
    const wName = (w.names && (w.names[lang] || w.names.en)) || w.id;
    const wDesc = (w.descs && (w.descs[lang] || w.descs.en)) || '';
    const statusText = unlocked
      ? content.weaponUnlockedBadge
      : (typeof content.weaponLockedBadge === 'function' ? content.weaponLockedBadge(rem) : `${rem}`);

    const equipBtnHtml = unlocked
      ? `<button type="button" class="blog-weapon-btn${active ? ' is-equipped' : ''}" data-blog-equip-weapon="${escapeHtml(w.id)}">${escapeHtml(active ? content.weaponEquippedBtn : content.weaponEquipBtn)}</button>`
      : '';

    return `
      <div class="blog-weapon-card${unlocked ? ' is-unlocked' : ' is-locked'}${active ? ' is-active' : ''}" style="--weapon-accent: ${escapeHtml(w.color)};">
        <div class="blog-weapon-top">
          <span class="blog-weapon-icon" aria-hidden="true">${escapeHtml(w.icon)}</span>
          <div class="blog-weapon-head-copy">
            <div class="blog-weapon-name-row">
              <strong class="blog-weapon-name">${escapeHtml(wName)}</strong>
              <span class="blog-weapon-key" dir="ltr">${escapeHtml(w.key)}</span>
            </div>
            <span class="blog-weapon-status${unlocked ? ' unlocked' : ''}">${escapeHtml(statusText)}</span>
          </div>
        </div>
        <p class="blog-weapon-desc">${escapeHtml(wDesc)}</p>
        <div class="blog-weapon-actions">
          <button type="button" class="blog-weapon-sound-btn" data-blog-test-weapon="${escapeHtml(w.id)}">${escapeHtml(content.weaponTestSoundBtn)}</button>
          ${equipBtnHtml}
        </div>
      </div>
    `;
  }).join('');

  return `<div class="blog-weapons-grid">${cardsHtml}</div>`;
}

function renderVoiceDemoStrip(content) {
  const pillsHtml = BLOG_VOICE_DEMOS.map((sample) => `
    <button
      type="button"
      class="blog-voice-pill"
      data-blog-voice-word="${escapeHtml(sample.word)}"
      data-blog-voice-lang="${escapeHtml(sample.lang)}"
    >
      <span class="blog-voice-flag" aria-hidden="true">${escapeHtml(sample.flag)}</span>
      <span class="blog-voice-word" dir="${sample.lang === 'he' || sample.lang === 'ar' ? 'rtl' : 'ltr'}">${escapeHtml(sample.word)}</span>
      <span class="blog-voice-play" aria-hidden="true">🔊</span>
    </button>
  `).join('');

  return `
    <div class="blog-voice-demo-box">
      <div class="blog-voice-demo-label">🎙️ ${escapeHtml(content.voiceDemoHeading)}</div>
      <div class="blog-voice-demo-row">${pillsHtml}</div>
    </div>
  `;
}

function renderBlogPostCard(post, content) {
  const paragraphsHtml = (post.paragraphs || [])
    .map(p => `<p class="blog-post-para">${escapeHtml(p)}</p>`)
    .join('');

  const highlightsHtml = Array.isArray(post.highlights) && post.highlights.length > 0
    ? `
      <ul class="blog-post-highlights">
        ${post.highlights.map(item => `<li>${escapeHtml(item)}</li>`).join('')}
      </ul>
    `
    : '';

  const interactiveBlock = post.showWeaponsShowcase
    ? renderWeaponsShowcase(content)
    : (post.showVoiceDemo ? renderVoiceDemoStrip(content) : '');

  return `
    <article class="bento-card blog-post-card tone-${escapeHtml(post.tone || 'cyan')}" data-post-id="${escapeHtml(post.id)}">
      <header class="blog-post-header">
        <div class="blog-post-meta-row">
          <span class="blog-post-badge tone-${escapeHtml(post.tone || 'cyan')}">${escapeHtml(post.icon)} ${escapeHtml(post.badge)}</span>
          <span class="blog-post-date">${escapeHtml(post.date)} · ⏱ ${escapeHtml(post.readTime)}</span>
        </div>
        <h2 class="blog-post-title">${escapeHtml(post.title)}</h2>
        <p class="blog-post-excerpt">${escapeHtml(post.excerpt)}</p>
      </header>

      <div class="blog-post-body">
        ${paragraphsHtml}
      </div>

      ${interactiveBlock}
      ${highlightsHtml}

      <footer class="blog-post-footer">
        <button type="button" class="about-btn-primary" data-blog-action="play">
          <span>${escapeHtml(content.tryBattleCta)}</span>
        </button>
      </footer>
    </article>
  `;
}

export function openBlogPage(category = '') {
  if (category && BLOG_CATEGORIES.includes(category)) {
    state.blogActiveCategory = category;
  }

  if (state.screenMode === 'play') {
    state.paused = true;
    state.decksOpenedFromPlay = true;
    state.screenMode = 'title';
    if (centerOverlay) centerOverlay.classList.add('hidden');
    if (arcadeTitleScreen) arcadeTitleScreen.hidden = false;
    document.body.classList.remove('mode-play');
    document.body.classList.add('mode-title');
  }

  actions.switchHomeSubView('blog');
}

export function renderBlogPage() {
  if (!blogPageView) return;

  const content = getBlogContent();
  const activeCat = BLOG_CATEGORIES.includes(state.blogActiveCategory) ? state.blogActiveCategory : 'all';
  if (state.blogActiveCategory !== activeCat) {
    state.blogActiveCategory = activeCat;
  }

  const filteredPosts = activeCat === 'all'
    ? content.posts
    : content.posts.filter(p => p.category === activeCat);

  const filterHtml = BLOG_CATEGORIES.map((catId) => {
    const isSelected = catId === activeCat;
    const label = (content.categories && content.categories[catId]) || catId;
    return `
      <button
        type="button"
        class="blog-cat-pill${isSelected ? ' active' : ''}"
        data-blog-cat="${escapeHtml(catId)}"
        aria-pressed="${isSelected ? 'true' : 'false'}"
      >
        ${escapeHtml(label)}
      </button>
    `;
  }).join('');

  const postsHtml = filteredPosts.map(post => renderBlogPostCard(post, content)).join('');

  blogPageView.innerHTML = `
    <header class="about-hero-card blog-hero-card">
      <div class="about-planet-fx blog-planet-fx" aria-hidden="true"></div>
      <div class="about-hero-copy">
        <span class="about-hero-kicker">${escapeHtml(content.kicker)}</span>
        <h1 class="about-hero-title">${escapeHtml(content.heroTitle)}</h1>
        <p class="about-hero-sub">${escapeHtml(content.heroSubtitle)}</p>
      </div>

      <div class="about-hero-metrics">
        <div class="about-metric-pill">
          <strong class="about-metric-val">${content.posts.length}</strong>
          <span class="about-metric-lbl">${escapeHtml(content.metricsLabels.posts)}</span>
        </div>
        <div class="about-metric-pill">
          <strong class="about-metric-val">${WEAPONS.length}</strong>
          <span class="about-metric-lbl">${escapeHtml(content.metricsLabels.weapons)}</span>
        </div>
        <div class="about-metric-pill">
          <strong class="about-metric-val">${ALL_LANG_CODES.length}</strong>
          <span class="about-metric-lbl">${escapeHtml(content.metricsLabels.languages)}</span>
        </div>
      </div>
    </header>

    <div class="blog-filter-bar" role="group" aria-label="${escapeHtml(content.heroTitle)}">
      ${filterHtml}
    </div>

    <div class="blog-posts-stack">
      ${postsHtml}
    </div>

    <section class="bento-card blog-survey-callout">
      <div class="blog-survey-copy">
        <span class="blog-survey-kicker">${escapeHtml(content.surveyBannerKicker)}</span>
        <h2 class="blog-survey-title">${escapeHtml(content.surveyBannerTitle)}</h2>
        <p class="blog-survey-text">${escapeHtml(content.surveyBannerText)}</p>
      </div>
      <button type="button" class="blog-survey-cta-btn" data-blog-action="open-survey">
        <span>${escapeHtml(content.surveyBannerBtn)}</span>
        <span class="dir-arrow" aria-hidden="true">→</span>
      </button>
    </section>
  `;
}

export function bindBlogPageEvents() {
  if (_blogBound || !blogPageView) return;
  _blogBound = true;

  blogPageView.addEventListener('click', (e) => {
    const target = e.target;
    if (!target || !target.closest) return;

    const catBtn = target.closest('[data-blog-cat]');
    if (catBtn) {
      sound.init();
      const cat = catBtn.getAttribute('data-blog-cat') || 'all';
      if (BLOG_CATEGORIES.includes(cat)) {
        state.blogActiveCategory = cat;
        renderBlogPage();
      }
      return;
    }

    const testWeaponBtn = target.closest('[data-blog-test-weapon]');
    if (testWeaponBtn) {
      sound.init();
      const wId = testWeaponBtn.getAttribute('data-blog-test-weapon') || 'plasma';
      sound.playWeaponShot(wId, 2, 4, 0, true);
      testWeaponBtn.classList.add('is-pulsing');
      setTimeout(() => testWeaponBtn.classList.remove('is-pulsing'), 260);
      return;
    }

    const equipBtn = target.closest('[data-blog-equip-weapon]');
    if (equipBtn) {
      sound.init();
      const wId = equipBtn.getAttribute('data-blog-equip-weapon') || 'plasma';
      equipWeapon(wId, true);
      renderBlogPage();
      return;
    }

    const voiceBtn = target.closest('[data-blog-voice-word]');
    if (voiceBtn) {
      sound.init();
      const word = voiceBtn.getAttribute('data-blog-voice-word') || '';
      const lang = voiceBtn.getAttribute('data-blog-voice-lang') || 'de';
      if (word) {
        voiceBtn.classList.add('is-speaking');
        ttsManager.speak(word, lang, true).finally(() => {
          setTimeout(() => voiceBtn.classList.remove('is-speaking'), 500);
        });
      }
      return;
    }

    const actionBtn = target.closest('[data-blog-action]');
    if (actionBtn) {
      sound.init();
      const act = actionBtn.getAttribute('data-blog-action');
      if (act === 'play') {
        actions.launchFromTitleScreen();
      } else if (act === 'open-survey') {
        actions.openSurveyPage();
      }
    }
  });
}
