/* ============================================================
   ميدان الكرة — script.js
   يعمل على الصفحتين: index.html و article.html
   جميع الأخبار تُقرأ ديناميكياً من ملف news.json
   ============================================================ */

/* ===== إعدادات قابلة للتخصيص ===== */
const SITE_NAME = 'ميدان الكرة';   // اسم الموقع (يظهر في عنوان الصفحة)
const NEWS_FILE  = 'news.json';    // مسار ملف البيانات
const SITE_URL  = 'https://mylifesdream9.github.io/Football-news/';  // رابط الموقع الأساسي (للـSEO)

/* ===== أشهر السنة بالعربية ===== */
const MONTHS_AR = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
                   'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'];

/* ===== خريطة التصنيفات إلى ألوان CSS ===== */
const CATEGORY_CLASSES = {
  'أخبار عاجلة': 'cat-urgent',
  'سوق الانتقالات': 'cat-transfers',
  'الدوريات الأوروبية': 'cat-leagues',
  'أخبار اللاعبين': 'cat-players'
};

/* ===== أيقونات SVG صغيرة ===== */
const ICONS = {
  calendar: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>',
  star: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01z"/></svg>',
  back: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 18 6-6-6-6"/></svg>',
  warn: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><path d="M12 9v4M12 17h.01"/></svg>',
  searchOff: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35M8.5 8.5l5 5M13.5 8.5l-5 5"/></svg>',
  fb: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/></svg>',
  x: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z"/></svg>',
  tg: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.03.01-.14-.065-.198s-.174-.037-.249-.022c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z"/></svg>',
  wa: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 0 1 2.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 0 0-3.48-8.413Z"/></svg>',
  link: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>',
  check: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6L9 17l-5-5"/></svg>'
};

/* ============================================================
   أدوات مساعدة عامة
   ============================================================ */

/* تنسيق التاريخ بالعربية: 9 ديسمبر 2026 */
function formatDate(iso) {
  const d = new Date(iso + 'T00:00:00');
  if (isNaN(d.getTime())) return String(iso || '');
  return d.getDate() + ' ' + MONTHS_AR[d.getMonth()] + ' ' + d.getFullYear();
}

/* حماية من إدخال HTML داخل المحتوى */
function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"']/g, c => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[c]));
}

/* لون التصنيف حسب اسمه */
function categoryClass(cat) {
  return CATEGORY_CLASSES[cat] || 'cat-default';
}

/* صياغة عدد الأخبار بالعربية */
function pluralNews(n) {
  if (n === 0) return 'لا أخبار';
  if (n === 1) return 'خبر واحد';
  if (n === 2) return 'خبران';
  if (n <= 10) return n + ' أخبار';
  return n + ' خبراً';
}

/* جلب ملف الأخبار وترتيبه تنازلياً حسب التاريخ */
async function fetchNews() {
  const res = await fetch(NEWS_FILE + '?t=' + Date.now(), { cache: 'no-store' });
  if (!res.ok) throw new Error('HTTP ' + res.status);
  const data = await res.json();
  const list = Array.isArray(data) ? data : (data.news || []);
  list.sort((a, b) => new Date(b.date) - new Date(a.date));
  return list;
}

/* رسالة خطأ مفهومة للمستخدم */
function errorMessage(err) {
  if (location.protocol === 'file:') {
    return 'أنت تفتح الموقع مباشرة من ملفات الجهاز، ومنع الأمان (CORS) يمنع قراءة ملف الأخبار. للمعاينة المحلية شغّل خادماً بسيطاً داخل مجلد المشروع بالأمر <code>python3 -m http.server</code> ثم افتح <code>http://localhost:8000</code> — وعند الرفع إلى GitHub Pages سيعمل الموقع بشكل طبيعي.';
  }
  return 'تعذر قراءة ملف الأخبار (' + escapeHtml(err.message) + '). تأكد من وجود الملف <code>news.json</code> بجانب صفحات الموقع ومن صحة صيغة JSON فيه، ثم أعد المحاولة.';
}

/* عرض حالة تحميل */
function showLoading(container, text) {
  container.innerHTML =
    '<div class="state-box"><div class="spinner" role="status" aria-label="جارٍ التحميل"></div><p>' + text + '</p></div>';
}

/* عرض حالة خطأ */
function showError(container, err) {
  container.innerHTML =
    '<div class="state-box">' + ICONS.warn.replace('<svg ', '<svg class="state-svg" ') +
    '<h3>حدث خطأ ما</h3><p>' + errorMessage(err) + '</p>' +
    '<button class="btn-reset" onclick="location.reload()">إعادة المحاولة</button></div>';
}

/* ============================================================
   قوالب العرض
   ============================================================ */

/* قالب بطاقة خبر في الشبكة */
function cardHTML(item) {
  return (
    '<a class="card" href="' + (item.url ? item.url : 'article.html?id=' + encodeURIComponent(item.id)) + '">' +
      '<div class="card-media">' +
        '<img src="' + escapeHtml(item.image) + '" alt="' + escapeHtml(item.title) + '" loading="lazy">' +
        '<span class="badge ' + categoryClass(item.category) + '">' + escapeHtml(item.category) + '</span>' +
      '</div>' +
      '<div class="card-body">' +
        '<h3 class="card-title">' + escapeHtml(item.title) + '</h3>' +
        '<p class="card-excerpt">' + escapeHtml(item.excerpt || '') + '</p>' +
        '<div class="card-meta">' + ICONS.calendar + '<time datetime="' + escapeHtml(item.date) + '">' + formatDate(item.date) + '</time></div>' +
      '</div>' +
    '</a>'
  );
}

/* قالب الخبر المميز */
function featuredHTML(item) {
  return (
    '<a class="featured" href="' + (item.url ? item.url : 'article.html?id=' + encodeURIComponent(item.id)) + '">' +
      '<div class="featured-media">' +
        '<img src="' + escapeHtml(item.image) + '" alt="' + escapeHtml(item.title) + '">' +
        '<span class="badge ' + categoryClass(item.category) + '">' + escapeHtml(item.category) + '</span>' +
        '<span class="featured-tag">' + ICONS.star + 'الخبر الرئيسي</span>' +
      '</div>' +
      '<div class="featured-body">' +
        '<h2>' + escapeHtml(item.title) + '</h2>' +
        '<p>' + escapeHtml(item.excerpt || '') + '</p>' +
        '<div class="card-meta">' + ICONS.calendar + '<time datetime="' + escapeHtml(item.date) + '">' + formatDate(item.date) + '</time></div>' +
      '</div>' +
    '</a>'
  );
}

/* ============================================================
   منطق الصفحة الرئيسية (index.html)
   ============================================================ */
async function initIndex() {
  const grid           = document.getElementById('newsGrid');
  const gridState      = document.getElementById('gridState');
  const emptyState     = document.getElementById('emptyState');
  const featuredBox    = document.getElementById('featuredBox');
  const featuredSection = document.getElementById('featuredSection');
  const gridTitle      = document.getElementById('gridTitle');
  const countPill      = document.getElementById('countPill');
  const searchInput    = document.getElementById('searchInput');
  const resetBtn       = document.getElementById('resetBtn');
  const navLinks       = document.querySelectorAll('#mainNav a[data-cat]');

  let all = [];
  try {
    showLoading(gridState, 'جارٍ تحميل الأخبار…');
    all = await fetchNews();
  } catch (err) {
    showError(gridState, err);
    return;
  }

  const featuredItem = all.find(n => n.featured) || null;
  let activeCat = 'all';
  let query = '';

  /* قراءة التصنيف من رابط الصفحة عند القدوم من صفحة الخبر */
  const urlCat = new URLSearchParams(location.search).get('cat');
  if (urlCat && (urlCat === 'all' || all.some(n => n.category === urlCat))) {
    activeCat = urlCat;
  }
  /* قراءة كلمة البحث من الرابط (تدعم SearchAction في البيانات المنظمة) */
  const urlQuery = new URLSearchParams(location.search).get('q');
  if (urlQuery) {
    query = urlQuery;
    searchInput.value = urlQuery;
  }
  syncNav();

  function syncNav() {
    navLinks.forEach(a => a.classList.toggle('active', a.dataset.cat === activeCat));
  }

  function matches(item) {
    const okCat = activeCat === 'all' || item.category === activeCat;
    const q = query.trim();
    const okSearch = !q || ((item.title + ' ' + (item.excerpt || '') + ' ' + item.category).includes(q));
    return okCat && okSearch;
  }

  function render() {
    const defaultView = activeCat === 'all' && query.trim() === '';
    const filtered = all.filter(matches);

    /* الخبر المميز يظهر فقط في العرض الافتراضي (الكل + بدون بحث) */
    featuredSection.hidden = !defaultView || !featuredItem;
    let items = filtered;
    if (defaultView && featuredItem) {
      items = items.filter(n => n.id !== featuredItem.id);
    }

    /* الشبكة والحالة الفارغة */
    if (items.length > 0) {
      grid.innerHTML = items.map(cardHTML).join('');
      grid.hidden = false;
      emptyState.hidden = true;
    } else {
      grid.innerHTML = '';
      grid.hidden = true;
      emptyState.hidden = false;
      const emptyTitle = emptyState.querySelector('h3');
      const emptyText  = emptyState.querySelector('p');
      if (all.length === 0) {
        emptyTitle.textContent = 'لا توجد أخبار بعد';
        emptyText.textContent = 'أضف أول خبر لك عبر تعديل الملف news.json ثم أعد تحميل الصفحة.';
      } else {
        emptyTitle.textContent = 'لا توجد نتائج مطابقة';
        emptyText.textContent = 'جرّب كلمات بحث مختلفة أو اختر تصنيفاً آخر من القائمة العلوية.';
      }
    }

    /* عنوان القسم وعدّاد الأخبار */
    if (activeCat !== 'all') {
      gridTitle.textContent = activeCat;
    } else if (query.trim() !== '') {
      gridTitle.textContent = 'نتائج البحث';
    } else {
      gridTitle.textContent = 'أحدث الأخبار';
    }
    countPill.textContent = pluralNews(filtered.length);
  }

  /* الرسم الأول */
  if (featuredItem) featuredBox.innerHTML = featuredHTML(featuredItem);
  else featuredSection.hidden = true;
  gridState.hidden = true;
  render();

  /* تصفية الأقسام من الشريط العلوي */
  navLinks.forEach(link => {
    link.addEventListener('click', e => {
      e.preventDefault();
      activeCat = link.dataset.cat || 'all';
      syncNav();
      render();
      /* حفظ التصنيف في الرابط لتسهيل المشاركة */
      try {
        history.replaceState(null, '', activeCat === 'all'
          ? location.pathname
          : '?cat=' + encodeURIComponent(activeCat));
      } catch (_) { /* لا شيء */ }
    });
  });

  /* البحث الفوري مع مهلة قصيرة لتفادي الإفراط في الرسم */
  let debounceTimer = null;
  searchInput.addEventListener('input', () => {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
      query = searchInput.value;
      render();
    }, 220);
  });

  /* زر إلغاء الفلترة في حالة عدم وجود نتائج */
  resetBtn.addEventListener('click', () => {
    query = '';
    searchInput.value = '';
    activeCat = 'all';
    syncNav();
    render();
    searchInput.focus();
  });
}

/* ============================================================
   أدوات SEO الديناميكية لصفحة الخبر (وسوم المشاركة + JSON-LD)
   ============================================================ */
function setMetaSeo(attrName, attrValue, content) {
  let el = document.querySelector('meta[' + attrName + '="' + attrValue + '"]');
  if (!el) {
    el = document.createElement('meta');
    el.setAttribute(attrName, attrValue);
    document.head.appendChild(el);
  }
  el.setAttribute('content', content);
}

function setCanonicalSeo(href) {
  let el = document.querySelector('link[rel="canonical"]');
  if (!el) {
    el = document.createElement('link');
    el.setAttribute('rel', 'canonical');
    document.head.appendChild(el);
  }
  el.setAttribute('href', href);
}

function injectNewsJsonLd(item, url, imageUrl) {
  const existing = document.getElementById('ldNewsArticle');
  if (existing) existing.remove();
  const data = {
    '@context': 'https://schema.org',
    '@type': 'NewsArticle',
    headline: item.title,
    image: [imageUrl],
    datePublished: item.date,
    dateModified: item.date,
    articleSection: item.category,
    description: item.excerpt || '',
    author: [{ '@type': 'Person', 'name': 'فريق تحرير ميدان الكرة' }],
    publisher: { '@type': 'Organization', 'name': SITE_NAME },
    mainEntityOfPage: { '@type': 'WebPage', '@id': url }
  };
  const script = document.createElement('script');
  script.type = 'application/ld+json';
  script.id = 'ldNewsArticle';
  script.textContent = JSON.stringify(data);
  document.head.appendChild(script);
}

function updateSeoTags(item) {
  const url = location.href.split('#')[0];
  const imageUrl = new URL(item.image, SITE_URL).href;
  const fullTitle = item.title + ' — ' + SITE_NAME;
  setCanonicalSeo(item.url ? new URL(item.url, SITE_URL).href : url);
  setMetaSeo('property', 'og:title', fullTitle);
  setMetaSeo('property', 'og:description', item.excerpt || '');
  setMetaSeo('property', 'og:image', imageUrl);
  setMetaSeo('property', 'og:url', url);
  setMetaSeo('property', 'og:type', 'article');
  setMetaSeo('property', 'article:published_time', item.date);
  setMetaSeo('name', 'twitter:card', 'summary_large_image');
  setMetaSeo('name', 'twitter:title', fullTitle);
  setMetaSeo('name', 'twitter:description', item.excerpt || '');
  setMetaSeo('name', 'twitter:image', imageUrl);
  injectNewsJsonLd(item, url, imageUrl);
}

/* ============================================================
   منطق صفحة الخبر (article.html)
   ============================================================ */
async function initArticle() {
  const box           = document.getElementById('articleContent');
  const articleEl     = document.getElementById('articleBox');
  const notFound      = document.getElementById('notFound');
  const relatedSection = document.getElementById('relatedSection');
  const relatedGrid   = document.getElementById('relatedGrid');

  let all = [];
  try {
    all = await fetchNews();
  } catch (err) {
    showError(box, err);
    return;
  }

  const paramId = new URLSearchParams(location.search).get('id');
  const item = all.find(n => String(n.id) === String(paramId));

  if (!item) {
    articleEl.hidden = true;
    notFound.hidden = false;
    return;
  }

  /* تحويل تلقائي إلى الصفحة الثابتة للخبر إن وُجدت (توحيد الروابط) */
  if (item.url) {
    location.replace(item.url);
    return;
  }

  /* تحديث عنوان الصفحة ووصفها ووسوم المشاركة والبيانات المنظمة */
  document.title = item.title + ' — ' + SITE_NAME;
  const metaDesc = document.querySelector('meta[name="description"]');
  if (metaDesc && item.excerpt) metaDesc.setAttribute('content', item.excerpt);
  updateSeoTags(item);

  const shareUrl = location.href.split('#')[0];
  const shareText = item.title;
  const paragraphs = Array.isArray(item.content)
    ? item.content
    : String(item.content || '').split(/\n\s*\n/);

  box.innerHTML =
    '<a class="breadcrumb" href="index.html">' + ICONS.back + 'العودة إلى الرئيسية</a>' +
    '<h1 class="article-title">' + escapeHtml(item.title) + '</h1>' +
    '<div class="article-meta">' +
      '<span class="badge ' + categoryClass(item.category) + '">' + escapeHtml(item.category) + '</span>' +
      '<span class="item">' + ICONS.calendar + '<time datetime="' + escapeHtml(item.date) + '">نُشر بتاريخ ' + formatDate(item.date) + '</time></span>' +
    '</div>' +
    '<div class="article-image"><img src="' + escapeHtml(item.image) + '" alt="' + escapeHtml(item.title) + '"></div>' +
    '<div class="article-text">' +
      paragraphs.map(p => '<p>' + escapeHtml(p) + '</p>').join('') +
    '</div>' +
    '<div class="share-row">' +
      '<span class="share-label">شارك الخبر:</span>' +
      '<a class="share-btn share-fb" target="_blank" rel="noopener" aria-label="مشاركة على فيسبوك" title="مشاركة على فيسبوك" href="https://www.facebook.com/sharer/sharer.php?u=' + encodeURIComponent(shareUrl) + '">' + ICONS.fb + '</a>' +
      '<a class="share-btn share-x" target="_blank" rel="noopener" aria-label="مشاركة على إكس (تويتر)" title="مشاركة على إكس (تويتر)" href="https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText) + '&url=' + encodeURIComponent(shareUrl) + '">' + ICONS.x + '</a>' +
      '<a class="share-btn share-tg" target="_blank" rel="noopener" aria-label="مشاركة على تيليجرام" title="مشاركة على تيليجرام" href="https://t.me/share/url?url=' + encodeURIComponent(shareUrl) + '&text=' + encodeURIComponent(shareText) + '">' + ICONS.tg + '</a>' +
      '<a class="share-btn share-wa" target="_blank" rel="noopener" aria-label="مشاركة على واتساب" title="مشاركة على واتساب" href="https://api.whatsapp.com/send?text=' + encodeURIComponent(shareText + ' — ' + shareUrl) + '">' + ICONS.wa + '</a>' +
      '<button class="share-btn share-copy" id="copyLink" aria-label="نسخ رابط الخبر" title="نسخ رابط الخبر">' + ICONS.link + '</button>' +
    '</div>';

  /* زر نسخ الرابط */
  const copyBtn = document.getElementById('copyLink');
  copyBtn.addEventListener('click', async () => {
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(shareUrl);
      } else {
        const tmp = document.createElement('textarea');
        tmp.value = shareUrl;
        document.body.appendChild(tmp);
        tmp.select();
        document.execCommand('copy');
        tmp.remove();
      }
      copyBtn.classList.add('copied');
      copyBtn.innerHTML = ICONS.check;
      copyBtn.setAttribute('title', 'تم نسخ الرابط');
      setTimeout(() => {
        copyBtn.classList.remove('copied');
        copyBtn.innerHTML = ICONS.link;
        copyBtn.setAttribute('title', 'نسخ رابط الخبر');
      }, 1800);
    } catch (_) {
      window.prompt('انسخ رابط الخبر يدوياً:', shareUrl);
    }
  });

  /* أخبار ذات صلة: نفس التصنيف أولاً ثم الأحدث */
  const related = all
    .filter(n => n.id !== item.id)
    .sort((a, b) => {
      const sa = a.category === item.category ? 0 : 1;
      const sb = b.category === item.category ? 0 : 1;
      return sa - sb || (new Date(b.date) - new Date(a.date));
    })
    .slice(0, 3);

  if (related.length > 0) {
    relatedGrid.innerHTML = related.map(cardHTML).join('');
    relatedSection.hidden = false;
  }
}

/* ============================================================
   تهيئة العناصر المشتركة (القائمة، السنة، أيقونة البحث)
   ============================================================ */
function initCommon() {
  /* قائمة الجوال */
  const toggle = document.getElementById('navToggle');
  const nav = document.getElementById('mainNav');
  if (toggle && nav) {
    toggle.addEventListener('click', () => {
      const open = nav.classList.toggle('open');
      toggle.classList.toggle('open', open);
      toggle.setAttribute('aria-expanded', String(open));
    });
    nav.querySelectorAll('a').forEach(a => a.addEventListener('click', () => {
      nav.classList.remove('open');
      toggle.classList.remove('open');
      toggle.setAttribute('aria-expanded', 'false');
    }));
  }

  /* سنة الحقوق في التذييل */
  const year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();
}

/* نقطة البداية */
document.addEventListener('DOMContentLoaded', () => {
  initCommon();
  if (document.getElementById('newsGrid')) {
    initIndex();
  } else if (document.getElementById('articleContent')) {
    initArticle();
  }
});
