// Геометрия арены, авто-замедление длинных слов и анти-коллизии капсул (SRP)
import { shuffleArray } from '../core/utils.js';
import { CANVAS_WORD_FONT, REAL_ARTICLES } from '../config/constants.js';
import { getActiveDifficultyPreset, getWordTranslation, isEntryPinned, state } from '../state/store.js';
import {
  battleArenaFrame,
  canvas,
  ctx,
  titleBottomDock,
  titleHeaderCard,
  titleSpaceWindow,
  riftKeyboard
} from '../ui/dom.js';

export function getPlayBounds() {
  if (state.screenMode === 'title') {
    if (titleSpaceWindow) {
      const rect = titleSpaceWindow.getBoundingClientRect();
      if (rect.width > 80 && rect.height > 70) {
        const left = rect.left + 10;
        const right = Math.max(left + 120, rect.right - 10);
        const top = rect.top + (window.innerWidth > 768 ? 94 : 56);
        const bottom = Math.max(top + 66, rect.bottom - (window.innerWidth > 768 ? 16 : 12));
        return {
          left,
          right,
          top,
          bottom,
          centerX: (left + right) / 2,
          clipRect: {
            x: rect.left + 2,
            y: rect.top + 2,
            w: Math.max(40, rect.width - 4),
            h: Math.max(40, rect.height - 4)
          }
        };
      }
    }

    const headerRect = titleHeaderCard ? titleHeaderCard.getBoundingClientRect() : null;
    const dockRect = titleBottomDock ? titleBottomDock.getBoundingClientRect() : null;
    const headerBottom = headerRect && headerRect.height > 0 ? headerRect.bottom : 140;
    const dockTop = dockRect && dockRect.height > 0 ? dockRect.top : (canvas.height - 280);
    const safeTop = Math.max(14, headerBottom + 8);
    const safeBottom = Math.max(safeTop + 60, dockTop - 8);
    return {
      left: 16,
      right: Math.max(280, canvas.width - 16),
      top: safeTop,
      bottom: safeBottom,
      centerX: canvas.width / 2,
      clipRect: null
    };
  }

  const kbdRect = riftKeyboard ? riftKeyboard.getBoundingClientRect() : { height: 0, top: canvas.height };
  const kbdVisible = kbdRect.height > 20;

  if (battleArenaFrame) {
    const aRect = battleArenaFrame.getBoundingClientRect();
    if (aRect.width > 120 && aRect.height > 120) {
      const left = aRect.left + 12;
      const right = Math.max(left + 180, aRect.right - 12);
      const top = window.innerWidth <= 768 ? (aRect.top + 20) : (aRect.top + 46);
      const rawBottom = kbdVisible
        ? Math.min(aRect.bottom - 10, kbdRect.top - 8)
        : (aRect.bottom - 54);
      const bottom = Math.max(top + 120, rawBottom);
      return {
        left,
        right,
        top,
        bottom,
        centerX: (left + right) / 2,
        clipRect: {
          x: aRect.left + 2,
          y: aRect.top + 2,
          w: Math.max(60, aRect.width - 4),
          h: Math.max(60, aRect.height - 4)
        }
      };
    }
  }

  const isDesktopWide = window.innerWidth > 960;
  const leftPad = isDesktopWide ? 280 : 8;
  const rightPad = isDesktopWide ? 308 : 8;
  const left = leftPad;
  const right = Math.max(left + 220, canvas.width - rightPad);
  const top = isDesktopWide ? 96 : 64;
  const bottom = Math.max(top + 160, kbdVisible ? kbdRect.top - 8 : canvas.height - 64);

  return {
    left,
    right,
    top,
    bottom,
    centerX: (left + right) / 2,
    clipRect: null
  };
}

export function resizeCanvas() {
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
  const bounds = getPlayBounds();
  state.ship.x = bounds.centerX;
  state.ship.targetY = state.screenMode === 'title'
    ? Math.max(bounds.top + 42, bounds.bottom - 24)
    : bounds.bottom - 24;
  if (!state.ship.y) state.ship.y = state.ship.targetY;
  if (state.screenMode === 'play' && state.activeWords.length > 0) {
    state.activeWords.forEach(w => {
      const m = measureWordCapsule(w.text, w.entry, bounds);
      w.boxW = m.boxW;
      w.boxH = m.boxH;
      w.topExtent = m.topExtent;
      w.capsuleH = m.capsuleH;
    });
  }
  initStars();
  initNebulae();
}

export function initStars() {
  const count = Math.floor((canvas.width * canvas.height) / 9500);
  state.stars = [];
  for (let i = 0; i < count; i++) {
    state.stars.push({
      x: Math.random() * canvas.width,
      y: Math.random() * canvas.height,
      size: Math.random() * 1.9 + 0.4,
      speed: Math.random() * 24 + 7,
      alpha: Math.random() * 0.7 + 0.2,
      twinklePhase: Math.random() * Math.PI * 2
    });
  }
}

export function initNebulae() {
  const palette = [
    'rgba(34, 211, 238, 0.08)',
    'rgba(139, 92, 246, 0.085)',
    'rgba(16, 185, 129, 0.07)'
  ];
  state.nebulae = palette.map((color, idx) => ({
    x: canvas.width * (0.22 + idx * 0.28),
    y: canvas.height * (0.28 + (idx % 2) * 0.22),
    radius: Math.max(canvas.width, canvas.height) * (0.28 + idx * 0.05),
    vx: (idx % 2 === 0 ? 1 : -1) * (4 + idx * 1.5),
    vy: (idx === 1 ? -1 : 1) * 2.5,
    color
  }));
}

export function getTargetString(wordEntry) {
  if (!wordEntry) return '';
  return state.typeWithArticle ? (wordEntry.withArticle || wordEntry.word) : wordEntry.word;
}

function normalizeSingleChar(ch) {
  if (!ch) return '';
  return String(ch).toLowerCase().replace(/\u0307/g, '');
}

export function mapTargetCharToBaseKey(ch) {
  if (!ch) return '';
  const low = normalizeSingleChar(ch);
  if (low === 'ñ') {
    return state.targetLang === 'es' ? 'ñ' : 'n';
  }
  if (low === 'ä' || low === 'á' || low === 'à' || low === 'â') return 'a';
  if (low === 'é' || low === 'è' || low === 'ê' || low === 'ë') return 'e';
  if (low === 'í' || low === 'ì' || low === 'î' || low === 'ï' || low === 'ı') return 'i';
  if (low === 'ö' || low === 'ó' || low === 'ò' || low === 'ô') return 'o';
  if (low === 'ü' || low === 'ú' || low === 'ù' || low === 'û') return 'u';
  if (low === 'ß' || low === 'ş') return 's';
  if (low === 'ç') return 'c';
  if (low === 'ğ') return 'g';
  if (low === 'ё') return 'е';
  if (low === 'ъ') return 'ь';
  if (low === 'ґ') return 'г';
  if (low === 'ї') return 'і';
  if (low === 'أ' || low === 'إ' || low === 'آ') return 'ا';
  if (low === 'ؤ') return 'و';
  if (low === 'ئ') return 'ي';
  return low;
}

export function charsMatchTargetLang(inputChar, targetChar) {
  if (!inputChar || !targetChar) return { matched: false, umlautSub: false, eszettSub: false };
  const inp = normalizeSingleChar(inputChar);
  const tgt = normalizeSingleChar(targetChar);
  if (inp === tgt) return { matched: true, umlautSub: false, eszettSub: false };

  // Немецкие умлауты и эсцет
  if (tgt === 'ä' && inp === 'a') return { matched: true, umlautSub: true, eszettSub: false };
  if (tgt === 'ö' && inp === 'o') return { matched: true, umlautSub: true, eszettSub: false };
  if (tgt === 'ü' && inp === 'u') return { matched: true, umlautSub: true, eszettSub: false };
  if (tgt === 'ß' && inp === 's') return { matched: true, umlautSub: false, eszettSub: true };

  // Испанские диакритики и ñ
  if ((tgt === 'á' || tgt === 'à') && (inp === 'a' || inp === 'á')) return { matched: true, umlautSub: false, eszettSub: false };
  if ((tgt === 'é' || tgt === 'è') && (inp === 'e' || inp === 'é')) return { matched: true, umlautSub: false, eszettSub: false };
  if ((tgt === 'í' || tgt === 'ì') && (inp === 'i' || inp === 'í')) return { matched: true, umlautSub: false, eszettSub: false };
  if ((tgt === 'ó' || tgt === 'ò') && (inp === 'o' || inp === 'ó')) return { matched: true, umlautSub: false, eszettSub: false };
  if ((tgt === 'ú' || tgt === 'ù') && (inp === 'u' || inp === 'ú')) return { matched: true, umlautSub: false, eszettSub: false };
  if (tgt === 'ñ' && (inp === 'ñ' || inp === 'n')) return { matched: true, umlautSub: false, eszettSub: false };

  // Турецкий (ç, ğ, ı, ö, ş, ü) — удобный ввод и с обычной латиницы, и с турецкой раскладки
  if (tgt === 'ç' && inp === 'c') return { matched: true, umlautSub: false, eszettSub: false };
  if (tgt === 'ğ' && inp === 'g') return { matched: true, umlautSub: false, eszettSub: false };
  if (tgt === 'ı' && inp === 'i') return { matched: true, umlautSub: false, eszettSub: false };
  if (tgt === 'i' && inp === 'ı') return { matched: true, umlautSub: false, eszettSub: false };
  if (tgt === 'ş' && inp === 's') return { matched: true, umlautSub: false, eszettSub: false };

  // Русский (е ↔ ё, ь ↔ ъ с экранной клавиатуры)
  if ((tgt === 'ё' && inp === 'е') || (tgt === 'е' && inp === 'ё')) return { matched: true, umlautSub: false, eszettSub: false };
  if ((tgt === 'ъ' && inp === 'ь') || (tgt === 'ь' && inp === 'ъ')) return { matched: true, umlautSub: false, eszettSub: false };

  // Украинский (ґ ↔ г, ї ↔ і, а также типографский апостроф)
  if (tgt === 'ґ' && inp === 'г') return { matched: true, umlautSub: false, eszettSub: false };
  if (tgt === 'ї' && inp === 'і') return { matched: true, umlautSub: false, eszettSub: false };
  if ((tgt === "'" || tgt === 'ʼ') && (inp === "'" || inp === 'ʼ')) return { matched: true, umlautSub: false, eszettSub: false };

  // Иврит (допуск обычной и конечной формы софит)
  if ((tgt === 'ך' && inp === 'כ') || (tgt === 'כ' && inp === 'ך')) return { matched: true, umlautSub: false, eszettSub: false };
  if ((tgt === 'ם' && inp === 'מ') || (tgt === 'מ' && inp === 'ם')) return { matched: true, umlautSub: false, eszettSub: false };
  if ((tgt === 'ן' && inp === 'נ') || (tgt === 'נ' && inp === 'ן')) return { matched: true, umlautSub: false, eszettSub: false };
  if ((tgt === 'ף' && inp === 'פ') || (tgt === 'פ' && inp === 'ף')) return { matched: true, umlautSub: false, eszettSub: false };
  if ((tgt === 'ץ' && inp === 'צ') || (tgt === 'צ' && inp === 'ץ')) return { matched: true, umlautSub: false, eszettSub: false };

  // Арабский (варианты алиф/хамза, та марбута ↔ ха, алиф максура ↔ йа)
  if (['أ', 'إ', 'آ', 'ا'].includes(tgt) && ['أ', 'إ', 'آ', 'ا'].includes(inp)) return { matched: true, umlautSub: false, eszettSub: false };
  if ((tgt === 'ة' && inp === 'ه') || (tgt === 'ه' && inp === 'ة')) return { matched: true, umlautSub: false, eszettSub: false };
  if ((tgt === 'ى' && inp === 'ي') || (tgt === 'ي' && inp === 'ى')) return { matched: true, umlautSub: false, eszettSub: false };
  if (tgt === 'ؤ' && (inp === 'و' || inp === 'ء')) return { matched: true, umlautSub: false, eszettSub: false };
  if (tgt === 'ئ' && (inp === 'ي' || inp === 'ء')) return { matched: true, umlautSub: false, eszettSub: false };

  return { matched: false, umlautSub: false, eszettSub: false };
}

export function getHorizontalPan(x) {
  const bounds = getPlayBounds();
  const halfSpan = Math.max(120, (bounds.right - bounds.left) / 2);
  return Math.max(-0.65, Math.min(0.65, (x - bounds.centerX) / halfSpan));
}


export function computeWordLengthSpeedFactor(charCount) {
  const len = Math.max(1, charCount);
  if (len <= 7) {
    return 1.04;
  }
  if (len <= 14) {
    // Плавное снижение с 1.00 (8 букв) до 0.74 (14 букв)
    return 1.04 - (len - 7) * 0.043;
  }
  // Для длинных и составных слов (> 14 символов) включается прогрессивное защитное замедление:
  // 18 букв -> 0.52x, 22 буквы -> 0.39x, 27 букв -> 0.30x
  return Math.max(0.27, 0.74 * Math.pow(14 / len, 1.38));
}

export function getWordDifficultyScale() {
  if (state.screenMode !== 'play') return 1.0;
  const preset = getActiveDifficultyPreset();
  return (preset && typeof preset.wordScale === 'number') ? preset.wordScale : 1.0;
}

export function getWordFontPx(textLength, bounds = null) {
  const isMobile = canvas.width < 600;
  if (state.screenMode === 'title') {
    if (isMobile) {
      return textLength >= 15 ? 14 : 16;
    }
    if (textLength >= 16) return 14;
    if (textLength >= 12) return 15.5;
    return 17;
  }

  const b = bounds || getPlayBounds();
  const arenaW = Math.max(240, b.right - b.left);
  const arenaH = Math.max(200, b.bottom - b.top);
  // Плавный базовый размер шрифта (для уровня «Средний», 1.0x) от габаритов арены:
  // телефон (~350px) -> ~21.5px, ноутбук (~700-830px) -> ~26-28px, большой экран (1200px+) -> ~33-34px
  const arenaSpan = Math.min(arenaW, arenaH * 1.35);
  const screenFactor = Math.max(0, Math.min(1, (arenaSpan - 320) / 960));
  const basePlayPx = 21 + screenFactor * 13;

  const wordScale = getWordDifficultyScale();
  // Короткие слова на просторных уровнях (Новичок/Ученик) получают небольшой акцент; длинные плавно уменьшаются
  let lenFactor = textLength <= 10 ? 1.0 : Math.max(0.56, 1.0 - (textLength - 10) * 0.026);
  if (wordScale >= 1.25 && textLength <= 6) {
    lenFactor *= 1.05;
  }

  const rawPx = basePlayPx * wordScale * lenFactor;
  return Math.round(Math.max(13.5, Math.min(66, rawPx)) * 2) / 2;
}

export function getTopBadgeTextForWord(entry) {
  if (!entry) return '';
  const showArt = !state.typeWithArticle && Boolean(entry.article);
  const showTransHint = state.screenMode === 'play' && state.studyMode === 'translate';
  if (!showArt && !showTransHint) return '';
  if (showTransHint) {
    let shortTr = getWordTranslation(entry) || '';
    if (shortTr.length > 22) shortTr = shortTr.slice(0, 21) + '…';
    return showArt ? `${entry.article} · ${shortTr}` : shortTr;
  }
  return entry.article || '';
}

export function measureWordCapsule(text, entry, bounds = null) {
  const b = bounds || getPlayBounds();
  let fontPx = getWordFontPx(text.length, b);
  if (state.screenMode === 'title' && canvas.width > 768) {
    const artRaw = (entry && entry.article) || '';
    const hasRealArt = Boolean(artRaw) && REAL_ARTICLES.has(artRaw) && !state.typeWithArticle;
    const artPrefix = hasRealArt ? `${artRaw} ` : '';
    const displayTop = `${artPrefix}${text}`;
    ctx.font = `700 ${fontPx}px ${CANVAS_WORD_FONT}`;
    const topW = ctx.measureText(displayTop).width;
    let transStr = entry ? getWordTranslation(entry) : '';
    if (transStr.length > 18) transStr = transStr.slice(0, 17) + '…';
    ctx.font = `500 11px ${CANVAS_WORD_FONT}`;
    const subW = transStr ? ctx.measureText(transStr).width : 0;
    const boxW = Math.max(96, Math.max(topW, subW) + 28);
    const boxH = fontPx + 30;
    return { boxW, boxH, capsuleW: boxW, capsuleH: boxH, topExtent: boxH / 2, fontPx };
  }

  const arenaW = Math.max(220, b.right - b.left);
  const pinned = Boolean(entry && isEntryPinned(entry));
  const buildChrome = (px) => {
    const chromeScale = Math.max(0.78, Math.min(1.45, px / 28));
    const padX = Math.round(Math.max(9, Math.min(28, px * 0.52)));
    const starFontPx = Math.round(Math.max(12, Math.min(26, px * 0.47)));
    const starPrefixW = pinned ? Math.round(starFontPx * 1.38) : 0;
    const indicatorExtraW = Math.round(16 * chromeScale);
    return { chromeScale, padX, starFontPx, starPrefixW, indicatorExtraW };
  };

  let chrome = buildChrome(fontPx);
  ctx.font = `700 ${fontPx}px ${CANVAS_WORD_FONT}`;
  let textW = ctx.measureText(text).width;

  if (state.screenMode === 'play') {
    const preset = getActiveDifficultyPreset();
    const maxDesk = (preset && preset.maxWordsDesk) || 3;
    const isNarrow = arenaW < 520;
    const maxRatio = maxDesk <= 1
      ? 0.88
      : (maxDesk <= 2
          ? (isNarrow ? 0.84 : 0.78)
          : (maxDesk <= 3 ? (isNarrow ? 0.82 : 0.72) : (isNarrow ? 0.78 : 0.64)));
    const maxAllowedOuterW = Math.max(150, Math.min(arenaW - 16, arenaW * maxRatio));
    const minPx = isNarrow ? 11.5 : 13.5;

    for (let pass = 0; pass < 2; pass++) {
      const rawOuterW = textW + chrome.padX * 2 + chrome.starPrefixW + chrome.indicatorExtraW;
      if (rawOuterW <= maxAllowedOuterW || fontPx <= minPx) break;
      const fitRatio = maxAllowedOuterW / rawOuterW;
      fontPx = Math.round(Math.max(minPx, fontPx * fitRatio * 0.98) * 2) / 2;
      chrome = buildChrome(fontPx);
      ctx.font = `700 ${fontPx}px ${CANVAS_WORD_FONT}`;
      textW = ctx.measureText(text).width;
    }
  }

  const padY = Math.round(Math.max(12, Math.min(34, fontPx * 0.56)));
  const capsuleH = fontPx + padY;
  const cornerRadius = Math.round(Math.max(7, Math.min(18, fontPx * 0.32)));
  const badgeStr = getTopBadgeTextForWord(entry);
  const hasTopBadge = Boolean(badgeStr);
  const badgeFontPx = Math.round(Math.max(11, Math.min(20, fontPx * 0.42)) * 2) / 2;
  const badgeH = Math.round(badgeFontPx + 6);
  const badgeGap = Math.round(Math.max(1, Math.min(4, fontPx * 0.06)));
  const badgeRadius = Math.round(Math.max(5, Math.min(10, badgeH * 0.34)));
  const badgePadX = Math.round(Math.max(14, badgeFontPx * 1.45));

  let badgeBoxW = 0;
  if (hasTopBadge) {
    ctx.font = `700 ${badgeFontPx}px ${CANVAS_WORD_FONT}`;
    const maxBadgeW = Math.max(96, arenaW - 24);
    badgeBoxW = Math.min(maxBadgeW, ctx.measureText(badgeStr).width + badgePadX);
  }

  const capsuleW = textW + chrome.starPrefixW + chrome.padX * 2;
  const boxW = Math.max(capsuleW + chrome.indicatorExtraW, badgeBoxW + 8);
  const topExtent = capsuleH / 2 + (hasTopBadge ? (badgeH + badgeGap + 2) : 0);
  const boxH = topExtent + capsuleH / 2;

  return {
    boxW,
    boxH,
    capsuleW,
    capsuleH,
    topExtent,
    fontPx,
    padX: chrome.padX,
    cornerRadius,
    chromeScale: chrome.chromeScale,
    starFontPx: chrome.starFontPx,
    starPrefixW: chrome.starPrefixW,
    indicatorExtraW: chrome.indicatorExtraW,
    badgeStr,
    hasTopBadge,
    badgeFontPx,
    badgeH,
    badgeGap,
    badgeRadius,
    badgeBoxW
  };
}

// ==========================================================================
// 4) АНТИ-НАЛОЖЕНИЕ ПЛАШЕК СЛОВ В ПОЛЁТЕ И ПРИ СПАВНЕ
//    Проверяет габариты по X и Y; если верхнее быстрое слово догоняет нижнее,
//    временно выравнивает его скорость и мягко разводит плашки по горизонтали!
// ==========================================================================
export function findSafeSpawnX(boxW, boxH, spawnY, wordList, bounds) {
  const halfW = Math.min((bounds.right - bounds.left) * 0.48, boxW / 2 + 6);
  const minX = bounds.left + halfW;
  const maxX = Math.max(minX + 2, bounds.right - halfW);

  // Для одиночного режима («Новичок») держим крупное слово ближе к комфортной центральной зоне экрана
  if (state.screenMode === 'play' && wordList.length === 0) {
    const preset = getActiveDifficultyPreset();
    if (preset && (preset.maxWordsDesk || 1) <= 1) {
      const span = maxX - minX;
      const comfortMin = minX + span * 0.22;
      const comfortMax = maxX - span * 0.22;
      if (comfortMax > comfortMin + 12) {
        const cx = comfortMin + Math.random() * (comfortMax - comfortMin);
        return { x: cx, clear: true };
      }
      return { x: (minX + maxX) / 2, clear: true };
    }
  }

  // Генерируем равномерную сетку дорожек + случайное смещение
  const candidates = [];
  const laneCount = 9;
  for (let i = 0; i < laneCount; i++) {
    const frac = laneCount === 1 ? 0.5 : i / (laneCount - 1);
    const jitter = (Math.random() - 0.5) * 28;
    const cx = Math.max(minX, Math.min(maxX, minX + frac * (maxX - minX) + jitter));
    candidates.push(cx);
  }
  const shuffled = shuffleArray(candidates);

  let bestX = shuffled[0] || bounds.centerX;
  let bestClearance = -Infinity;

  for (const candX of shuffled) {
    let minScore = Infinity;
    let hardOverlap = false;

    for (const other of wordList) {
      const otherW = other.boxW || 130;
      const otherH = other.boxH || 48;
      const reqX = (boxW + otherW) * 0.5 + 16;
      const reqY = (boxH + otherH) * 0.5 + 22;
      const dx = Math.abs(other.x - candX);
      const dy = Math.abs(other.y - spawnY);

      if (dy < reqY && dx < reqX) {
        hardOverlap = true;
        minScore = Math.min(minScore, (dx - reqX) + (dy - reqY));
      } else if (dy < reqY + 65) {
        minScore = Math.min(minScore, dx - reqX * 0.65);
      }
    }

    if (!hardOverlap) {
      return { x: candX, clear: true };
    }
    if (minScore > bestClearance) {
      bestClearance = minScore;
      bestX = candX;
    }
  }

  return { x: bestX, clear: wordList.length === 0 };
}

export function resolveWordCollisions(wordList, bounds, dt, minTopY) {
  if (!wordList || wordList.length < 2) return;

  // Обновляем габариты и сбрасываем временное торможение кадра
  for (const w of wordList) {
    if (!w.boxW || !w.boxH) {
      const m = measureWordCapsule(w.text, w.entry, bounds);
      w.boxW = m.boxW;
      w.boxH = m.boxH;
      w.topExtent = m.topExtent;
      w.capsuleH = m.capsuleH;
    }
    w.frameVy = w.vy;
  }

  // Сортируем снизу вверх (сначала нижние слова, чтобы верхние подстраивались под нижние)
  const byBottomFirst = wordList.slice().sort((a, b) => b.y - a.y);

  for (let i = 0; i < byBottomFirst.length; i++) {
    const lower = byBottomFirst[i];
    for (let j = i + 1; j < byBottomFirst.length; j++) {
      const upper = byBottomFirst[j]; // upper.y <= lower.y

      const minSepX = (upper.boxW + lower.boxW) * 0.5 + 14;
      const minSepY = (upper.boxH + lower.boxH) * 0.5 + 16;
      const dx = upper.x - lower.x;
      const absDx = Math.abs(dx);
      const dy = lower.y - upper.y;

      // Если верхнее слово догоняет нижнее в одной вертикальной полосе:
      if (absDx < minSepX && dy < minSepY + 30) {
        // 1. Временно выравниваем вертикальную скорость верхнего слова по нижнему!
        if (upper.frameVy > lower.frameVy * 0.92) {
          upper.frameVy = lower.frameVy * 0.92;
        }

        // 2. Мягко разводим слова по горизонтали туда, где больше места до края арены
        let dir = dx === 0 ? ((upper.id % 2 === 0) ? 1 : -1) : Math.sign(dx);
        const upperHalf = upper.boxW * 0.5 + 8;
        if (upper.x + dir * 24 > bounds.right - upperHalf) dir = -1;
        if (upper.x + dir * 24 < bounds.left + upperHalf) dir = 1;

        const overlapRatioX = 1 - absDx / Math.max(1, minSepX);
        const steerSpeed = (38 + 52 * overlapRatioX) * dt;
        upper.x += dir * steerSpeed;
        lower.x -= dir * steerSpeed * 0.35;

        // 3. Если плашки уже зашли в зону пересечения (например, после спавна или грави-волны) — мягко раздвигаем и по Y
        if (dy < minSepY) {
          const pushUp = Math.min((minSepY - dy) * 0.55, 90 * dt + 1.5);
          const upperMinY = Math.max(minTopY, bounds.top + (upper.topExtent || (upper.boxH ? upper.boxH * 0.5 : 24)) + 4);
          if (upper.y - pushUp >= upperMinY) {
            upper.y -= pushUp;
          } else {
            lower.y += pushUp * 0.5;
          }
        }
      }
    }
  }

  // Применяем горизонтальные границы арены после разведения
  for (const w of wordList) {
    const half = Math.min((bounds.right - bounds.left) * 0.48, (w.boxW || 110) * 0.5 + 4);
    w.x = Math.max(bounds.left + half, Math.min(bounds.right - half, w.x));
  }
}

export function measureFloatingTranslationCard(entry, rawDe, bounds = null) {
  const b = bounds || getPlayBounds();
  const isMobile = canvas.width < 600;
  const isPromoBox = state.screenMode === 'title';
  const cleanWord = (entry && (entry.withArticle || entry.word)) || rawDe || '';
  let deFontPx;
  let ruFontPx;
  if (isPromoBox) {
    deFontPx = isMobile ? 16 : 15;
    ruFontPx = isMobile ? 18.5 : 16.5;
  } else {
    const arenaW = Math.max(240, b.right - b.left);
    const arenaH = Math.max(200, b.bottom - b.top);
    const arenaSpan = Math.min(arenaW, arenaH * 1.35);
    const screenFactor = Math.max(0, Math.min(1, (arenaSpan - 320) / 960));
    const transScale = 1 + (getWordDifficultyScale() - 1) * 0.55;
    deFontPx = Math.round(Math.max(13, Math.min(36, (15.5 + screenFactor * 8) * transScale)) * 2) / 2;
    ruFontPx = Math.round(Math.max(15, Math.min(40, (18 + screenFactor * 8.5) * transScale)) * 2) / 2;
  }

  ctx.font = `700 ${deFontPx}px ${CANVAS_WORD_FONT}`;
  let deW = ctx.measureText(cleanWord).width;

  const translatedStr = getWordTranslation(entry);
  const transText = `💥 ${translatedStr}`;
  ctx.font = `700 ${ruFontPx}px ${CANVAS_WORD_FONT}`;
  let transW = ctx.measureText(transText).width;

  const cardPadX = isPromoBox ? 32 : Math.round(Math.max(26, ruFontPx * 1.3));
  const maxAllowedW = Math.max(120, (b.right - b.left) - 16);
  if (deW + cardPadX > maxAllowedW && deFontPx > 12) {
    deFontPx = Math.max(12, Math.floor(deFontPx * (maxAllowedW - cardPadX) / deW));
    ctx.font = `700 ${deFontPx}px ${CANVAS_WORD_FONT}`;
    deW = ctx.measureText(cleanWord).width;
  }
  if (transW + cardPadX > maxAllowedW && ruFontPx > 12.5) {
    ruFontPx = Math.max(12.5, Math.floor(ruFontPx * (maxAllowedW - cardPadX) / transW));
    ctx.font = `700 ${ruFontPx}px ${CANVAS_WORD_FONT}`;
    transW = ctx.measureText(transText).width;
  }

  const cardW = Math.min(maxAllowedW, Math.max(deW, transW) + cardPadX);
  const cardH = isPromoBox
    ? (isMobile ? 58 : 52)
    : Math.round(deFontPx + ruFontPx + Math.max(20, ruFontPx * 0.8));
  const yTopOffset = isPromoBox ? (isMobile ? -12 : -10.5) : -Math.round(cardH * 0.20);
  const yBotOffset = isPromoBox ? (isMobile ? 13 : 11.5) : Math.round(cardH * 0.21);
  const cardRadius = isPromoBox ? 11 : Math.round(Math.max(10, Math.min(18, cardH * 0.16)));

  return {
    cleanWord,
    transText,
    deFontPx,
    ruFontPx,
    cardW,
    cardH,
    yTopOffset,
    yBotOffset,
    cardRadius,
    isPromoBox
  };
}

export function computeTranslationWordOverlap(cx, cy, cardW, cardH, activeWords, pad = 12, lookAheadSec = 0) {
  if (!activeWords || activeWords.length === 0) return 0;
  const cLeft = cx - cardW * 0.5 - pad;
  const cRight = cx + cardW * 0.5 + pad;
  const cTop = cy - cardH * 0.5 - pad;
  const cBottom = cy + cardH * 0.5 + pad;

  let totalOverlap = 0;
  for (const w of activeWords) {
    const wHalfW = (w.boxW || 130) * 0.5;
    const wTop = w.y - (w.topExtent || (w.boxH ? w.boxH * 0.5 : 26));
    const wBottomBase = w.y + (w.capsuleH ? w.capsuleH * 0.5 : (w.boxH ? w.boxH * 0.5 : 24));
    const wBottom = lookAheadSec > 0
      ? wBottomBase + Math.max(0, (w.frameVy ?? w.vy ?? 24)) * lookAheadSec
      : wBottomBase;

    const ox = Math.min(cRight, w.x + wHalfW) - Math.max(cLeft, w.x - wHalfW);
    if (ox <= 0) continue;
    const oy = Math.min(cBottom, wBottom) - Math.max(cTop, wTop);
    if (oy <= 0) continue;
    totalOverlap += ox * oy;
  }
  return totalOverlap;
}

export function findSafeTranslationPos(originX, originY, cardW, cardH, activeWords, existingTranslations, bounds) {
  const minX = bounds.left + cardW * 0.5 + 8;
  const maxX = Math.max(minX, bounds.right - cardW * 0.5 - 8);
  const minY = bounds.top + cardH * 0.5 + 8;
  const maxY = Math.max(minY, bounds.bottom - cardH * 0.5 - 52);

  const clampX = (x) => Math.max(minX, Math.min(maxX, x));
  const clampY = (y) => Math.max(minY, Math.min(maxY, y));
  const baseX = clampX(originX);
  const baseY = clampY(originY);

  const scorePos = (cx, cy) => {
    const wordOv = computeTranslationWordOverlap(cx, cy, cardW, cardH, activeWords, 12, 0.55);
    let transOv = 0;
    if (existingTranslations && existingTranslations.length > 0) {
      for (const ft of existingTranslations) {
        const fw = ft.cardW || 200;
        const fh = ft.cardH || 64;
        const ox = (cardW + fw) * 0.5 + 8 - Math.abs(cx - ft.x);
        const oy = (cardH + fh) * 0.5 + 8 - Math.abs(cy - ft.y);
        if (ox > 0 && oy > 0) transOv += ox * oy;
      }
    }
    const dist = Math.hypot(cx - baseX, cy - baseY);
    return wordOv * 100 + transOv * 20 + dist * 0.08;
  };

  // Если исходная точка взрыва полностью свободна — ставим карточку прямо там
  if (scorePos(baseX, baseY) < 0.01) {
    return { x: baseX, y: baseY };
  }

  const candidates = [
    { x: baseX, y: baseY },
    { x: baseX, y: clampY(baseY - cardH - 18) },
    { x: baseX, y: clampY(baseY + cardH + 18) },
    { x: clampX(baseX - cardW * 0.65), y: baseY },
    { x: clampX(baseX + cardW * 0.65), y: baseY },
    { x: clampX(baseX - cardW * 0.55), y: clampY(baseY - cardH - 12) },
    { x: clampX(baseX + cardW * 0.55), y: clampY(baseY - cardH - 12) },
    { x: clampX(baseX - cardW * 0.55), y: clampY(baseY + cardH + 12) },
    { x: clampX(baseX + cardW * 0.55), y: clampY(baseY + cardH + 12) }
  ];

  // Проверяем также чистые карманы по сетке арены (верх, середина, низ над кораблём)
  const xFracs = [0.0, 0.5, 1.0];
  const yFracs = [0.0, 0.45, 1.0];
  for (const xf of xFracs) {
    for (const yf of yFracs) {
      candidates.push({
        x: minX + (maxX - minX) * xf,
        y: minY + (maxY - minY) * yf
      });
    }
  }

  let best = { x: baseX, y: baseY };
  let bestScore = Infinity;
  for (const c of candidates) {
    const sc = scorePos(c.x, c.y);
    if (sc < bestScore) {
      bestScore = sc;
      best = c;
    }
  }
  return best;
}

export function separateFloatingTranslations(bounds) {
  const list = state.floatingTranslations;
  if (list.length < 2) return;
  for (let i = 0; i < list.length; i++) {
    for (let j = i + 1; j < list.length; j++) {
      const a = list[i];
      const b = list[j];
      const minGapY = Math.max(66, ((a.cardH || 66) + (b.cardH || 66)) * 0.5 + 8);
      const minGapX = Math.max(210, ((a.cardW || 210) + (b.cardW || 210)) * 0.5 + 8);
      const dy = Math.abs(a.y - b.y);
      const dx = Math.abs(a.x - b.x);
      if (dy < minGapY && dx < minGapX) {
        const minTop = bounds.top + Math.max(38, (a.cardH || 66) * 0.5 + 6);
        if (a.y <= b.y) {
          a.y = Math.max(minTop, b.y - minGapY - 2);
        } else {
          b.y = Math.max(minTop, a.y - minGapY - 2);
        }
      }
    }
  }
}

export function spawnParticles(x, y, color, count, maxSpeed) {
  for (let i = 0; i < count; i++) {
    const angle = Math.random() * Math.PI * 2;
    const speed = 25 + Math.random() * maxSpeed;
    state.particles.push({
      x,
      y,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed,
      size: Math.random() * 2.8 + 1.4,
      color,
      alpha: 1.0,
      decay: 0.9 + Math.random() * 0.9
    });
  }
}

export function scatterWordsToTop(wordList, bounds, strength = 1.0, minTopOffset = 34) {
  state.repulsorWaves.push({
    x: state.ship.x,
    y: state.ship.y - 12,
    radius: 24,
    maxRadius: Math.max(240, (bounds.bottom - bounds.top) * (0.58 + 0.45 * strength)),
    alpha: 0.95,
    color: '#2dd4bf',
    coreColor: '#e0f2fe',
    lineWidth: strength >= 0.85 ? 4.5 : 3.0
  });

  if (!wordList || wordList.length === 0) return;

  const sorted = wordList.slice().sort((a, b) => a.x - b.x);
  const count = sorted.length;
  const padX = Math.min(72, Math.max(44, (bounds.right - bounds.left) * 0.1));
  const spanW = Math.max(100, (bounds.right - bounds.left) - padX * 2);
  const startX = bounds.left + padX;

  sorted.forEach((w, idx) => {
    const slotFrac = count === 1 ? 0.5 : idx / (count - 1);
    const targetX = startX + slotFrac * spanW + (Math.random() - 0.5) * 28;
    let desiredDx = (targetX - w.x) * (0.5 + 0.5 * strength);
    if (Math.abs(desiredDx) < 26) {
      desiredDx = (idx % 2 === 0 ? -1 : 1) * (30 + Math.random() * 28) * strength;
    }
    w.pushVx = desiredDx * 3.0;

    const rowOffset = (idx % 3) * 32;
    const safeTopOffset = Math.max(minTopOffset, (w.topExtent || 24) + 6);
    const startLineY = bounds.top + safeTopOffset + rowOffset + Math.random() * 10;
    const currentDist = Math.max(42, w.y - startLineY);
    const liftDist = strength >= 0.85 ? currentDist : Math.max(58, currentDist * 0.62);

    w.pushVy = Math.min(w.pushVy || 0, -(liftDist * 2.95 + (w.vy || 16) * 0.8));
    w.hitFlash = Math.max(w.hitFlash || 0, 0.85);

    spawnParticles(w.x, w.y + 8, '#2dd4bf', strength >= 0.85 ? 6 : 3, 95);
  });
}
