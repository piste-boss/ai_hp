/* Shared production-only analytics. Never send form fields. */
(() => {
  if (location.hostname !== 'www.piste-ai.com' || window.pisteAnalyticsLoaded) return;
  window.pisteAnalyticsLoaded = true;
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  const campaign = new URLSearchParams();
  const query = new URLSearchParams(location.search || '');
  for (const key of ['utm_source', 'utm_medium', 'utm_campaign', 'utm_id', 'utm_term', 'utm_content', 'gclid', 'gbraid', 'wbraid']) {
    if (query.has(key)) campaign.set(key, query.get(key));
  }
  const cleanLocation = location.origin + location.pathname + (campaign.size ? '?' + campaign : '');
  window.gtag('js', new Date());
  window.gtag('config', 'G-LR35246V7B', { page_location: cleanLocation, page_referrer: document.referrer.split('?')[0].split('#')[0] });
  const ga = document.createElement('script');
  ga.async = true;
  ga.src = 'https://www.googletagmanager.com/gtag/js?id=G-LR35246V7B';
  document.head.append(ga);
  window.clarity = window.clarity || function () { (window.clarity.q = window.clarity.q || []).push(arguments); };
  const heatmap = document.createElement('script');
  heatmap.async = true;
  heatmap.src = 'https://www.clarity.ms/tag/w54yutjekb';
  document.head.append(heatmap);
  const allowed = new Set(['generate_lead', 'line_click', 'coconala_click', 'begin_checkout', 'support_page_click', 'training_page_click', 'contact_click',
    'spot_view', 'plans_view', 'line_view', 'contact_view']);
  window.pisteTrack = (name, parameters = {}) => {
    if (!allowed.has(name)) return;
    const safe = { page_location: cleanLocation };
    if (parameters.method === 'contact_form') safe.method = 'contact_form';
    if (['top', 'mid', 'end'].includes(parameters.cta_position)) safe.cta_position = parameters.cta_position;
    window.gtag('event', name, safe);
    window.clarity('event', name);
  };
  document.addEventListener('click', event => {
    const anchor = event.target.closest?.('a[href]');
    if (!anchor) return;
    let url;
    try { url = new URL(anchor.href); } catch { return; }
    if (['lin.ee', 'line.me'].includes(url.hostname)) window.pisteTrack('line_click', { cta_position: anchor.getAttribute?.('data-cta') });
    else if (url.hostname === 'coconala.com') window.pisteTrack('coconala_click');
    else if (url.hostname === 'buy.stripe.com') window.pisteTrack('begin_checkout');
    // 記事の案内枠（data-cta="mid" / "end"）から導入サポートのページへ進んだクリック
    else if (url.hostname === location.hostname && /^\/claude-code-support(\.html)?$/.test(url.pathname) && location.pathname !== url.pathname)
      window.pisteTrack('support_page_click', { cta_position: anchor.getAttribute?.('data-cta') });
    // お問い合わせ欄（トップの #contact）へ進んだクリック。記事の案内枠からは cta_position が付く
    else if (url.hostname === location.hostname && url.pathname === '/' && url.hash === '#contact')
      window.pisteTrack('contact_click', { cta_position: anchor.getAttribute?.('data-cta') });
    // 記事の相談枠から AI 研修のページへ進んだクリック
    else if (url.hostname === location.hostname && /^\/training(\.html)?$/.test(url.pathname) && location.pathname !== url.pathname)
      window.pisteTrack('training_page_click', { cta_position: anchor.getAttribute?.('data-cta') });
  });

  // 料金・LINE・お問い合わせの欄まで読まれたかを測る。画面の中央付近に1秒以上映ったら、1ページ表示につき1回だけ送る
  // （メニューからの移動やすばやいスクロールで通り過ぎただけの欄は数えない）
  const sections = {
    '/': { spot_view: '#spot', plans_view: '#plans', line_view: '#line-cta', contact_view: '#contact' },
    '/claude-code-support': { plans_view: '#price' },
    '/training': { plans_view: '#cost' },
  }[location.pathname.replace(/(index)?\.html$/, '')] || (location.pathname.startsWith('/blog/') ? { line_view: '.seo-midcta-line' } : {});
  const watchSections = () => {
    if (!window.IntersectionObserver) return;
    for (const [name, selector] of Object.entries(sections)) {
      const target = document.querySelector(selector);
      if (!target) continue;
      let timer;
      const observer = new IntersectionObserver(entries => {
        clearTimeout(timer);
        if (!entries[entries.length - 1].isIntersecting) return;
        timer = setTimeout(() => { observer.disconnect(); window.pisteTrack(name); }, 1000);
      }, { rootMargin: '-25% 0px -25% 0px' });
      observer.observe(target);
    }
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', watchSections);
  else watchSections();
})();
