/* The story of the reel. Everything on screen comes from here; index.html is the engine and its timing is fixed
   (120 BPM, a change every 8th note), so keep the counts: 4 origin lines, 4 work cards, 3 craft tiles, 3 process steps,
   4 service cards, 3 solo lines, up to 5 message words. Long text shrinks to fit, but short words read best on a phone.
   Icons: poster bag target trend tee bottle bulb gear check code pen play star chat camera */
window.REEL = {
  accent: '#007FFF',                       // the dot and every highlight; one bright colour works best

  // 0 to 2.5 s: big number + "+" and a selection box whose tag counts the years
  hook: { num: '5', line: 'years of building', from: 2021, to: 2026 },

  // 2.5 to 4.5 s
  name: { hi: 'Hi,', im: "I'm", first: 'Your', last: 'Name', role: 'Your role' },

  // 4.5 to 6.5 s: one line per beat; the last word flies up and becomes the next title
  origin: [
    { k: 'I started with', h: 'posters', icon: 'poster' },
    { k: 'then', h: 'websites', icon: 'code' },
    { k: 'then', h: 'ads', icon: 'target' },
    { k: 'now', h: 'growing brands', icon: 'trend' },
  ],

  // 6.5 to 9.5 s, light cards: ui = cart (Add to cart → Added) | orders (new-order toasts) | chart (bars go live) | launch (Launch → Live)
  // icon (cart and launch only): the product drawn on the card
  work: {
    title: ["Brands I've", 'helped', 'Fashion · Food · Wellness'],
    items: [
      { name: 'Brand One', years: '2 years', detail: 'Fashion', ui: 'cart', icon: 'tee' },
      { name: 'Brand Two', years: '1 year', detail: 'Food', ui: 'orders' },
      { name: 'Brand Three', years: '3 years', detail: '', ui: 'chart' },
      { name: 'Brand Four', years: '', detail: 'Wellness brand', ui: 'launch', icon: 'bottle' },
    ],
  },

  // 10.5 to 12.75 s, after the dark switch: three tiles, then a bar that counts 0 → count
  craft: { title: ['I design', 'brands', 'and grow them 0 → 100'], tiles: ['Logo', 'Colors', 'Type'], count: 100 },

  // 13 to 16.75 s: the counter ticks every 8th from `from`, lands on `to` in green at 16 s, then the badge pops
  growth: { title: ['I grew', 'revenue', 'Stores · Ads · Branding'], from: 10, to: 60, prefix: '$', suffix: 'K', badge: '6×', stat: '4 brands · 5 years' },

  // 16.75 to 18 s
  process: { title: ['My process', 'idea → result'], steps: [{ name: 'Idea', icon: 'bulb' }, { name: 'Build', icon: 'gear' }, { name: 'Result', icon: 'trend' }] },

  // 18 to 20 s, dark cards: ui = store (cart gets 1) | ad (Shop now lights up) | fan (cards fan out) | scale (budget slider, bars grow)
  services: {
    title: ['What I do', 'end to end', 'Stores · Ads · Creatives · Growth'],
    items: [
      { name: 'Online stores', detail: 'design & build', ui: 'store' },
      { name: 'Ads', detail: 'campaigns that sell', ui: 'ad' },
      { name: 'Creatives', detail: 'posters to ad creatives', ui: 'fan' },
      { name: 'Growth', detail: 'from 0 to 100', ui: 'scale' },
    ],
  },

  // 20 to 23 s: black screen, only the dot; then the dots multiply into the portrait (tone.js, from make_tone.py)
  solo: ['1 person', '4 brands', 'and growing'],

  // 24 to 28 s: one word per 8th
  message: { line: '5+ years of building.', words: ['The', 'next', 'one', 'is', 'yours'] },

  // 28 to 30.5 s
  signoff: { name: 'Your Name', role: 'Your role', handle: '@yourhandle' },
};
