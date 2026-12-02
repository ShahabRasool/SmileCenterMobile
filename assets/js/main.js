(function () {
  'use strict';
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Sticky header + back-to-top */
  var header = $('.header'), toTop = $('.to-top');
  function onScroll() {
    var y = window.scrollY;
    if (header) header.classList.toggle('scrolled', y > 10);
    if (toTop) toTop.classList.toggle('show', y > 700);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
  if (toTop) toTop.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });

  /* Mobile menu */
  var menu = $('.mobile-menu'), burger = $('.burger');
  function setMenu(open) {
    if (!menu) return;
    menu.classList.toggle('open', open);
    burger.setAttribute('aria-expanded', open);
    document.body.style.overflow = open ? 'hidden' : '';
  }
  if (burger) burger.addEventListener('click', function () { setMenu(true); });
  if (menu) menu.addEventListener('click', function (e) {
    if (e.target === menu || e.target.closest('.close')) setMenu(false);
  });

  /* Reveal on scroll */
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
      });
    }, { threshold: 0.1, rootMargin: '0px 0px -30px 0px' });
    $$('.reveal').forEach(function (el) { io.observe(el); });

    /* Counters */
    var cio = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target, end = +el.dataset.count, start = +(el.dataset.from || 0), t0 = null, dur = 1800;
        function fmt(n) { return n >= 1000 ? n.toLocaleString('en-US') : n; }
        function step(t) {
          if (!t0) t0 = t;
          var p = Math.min((t - t0) / dur, 1), k = 1 - Math.pow(1 - p, 3);
          el.textContent = fmt(Math.round(start + (end - start) * k));
          if (p < 1) requestAnimationFrame(step);
        }
        reduce ? (el.textContent = fmt(end)) : requestAnimationFrame(step);
        cio.unobserve(el);
      });
    }, { threshold: 0.5 });
    $$('[data-count]').forEach(function (el) { cio.observe(el); });
  } else {
    $$('.reveal').forEach(function (el) { el.classList.add('in'); });
  }

  /* Rotating hero words */
  var rot = $('.rotator');
  if (rot && !reduce) {
    var words = rot.dataset.words.split('|'), wi = 0, w = $('.rot-word', rot);
    setInterval(function () {
      w.classList.remove('swap'); w.classList.add('out');
      setTimeout(function () {
        wi = (wi + 1) % words.length;
        w.textContent = words[wi];
        w.classList.remove('out'); void w.offsetWidth; w.classList.add('swap');
      }, 400);
    }, 3200);
  }

  /* Open / closed status — office time is US Central (America/Chicago) */
  var HOURS = { 0: null, 1: [8, 17], 2: [9, 19], 3: [8, 17], 4: [9, 19], 5: [8, 17], 6: null };
  var LABEL = { 1: '8:00 am – 5:00 pm', 2: '9:00 am – 7:00 pm', 3: '8:00 am – 5:00 pm', 4: '9:00 am – 7:00 pm', 5: '8:00 am – 5:00 pm' };
  function officeNow() {
    try {
      var parts = new Intl.DateTimeFormat('en-US', { timeZone: 'America/Chicago', weekday: 'short', hour: 'numeric', minute: 'numeric', hour12: false }).formatToParts(new Date());
      var o = {}; parts.forEach(function (p) { o[p.type] = p.value; });
      var day = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(o.weekday);
      return { day: day, h: (+o.hour % 24) + (+o.minute) / 60 };
    } catch (e) { var d = new Date(); return { day: d.getDay(), h: d.getHours() + d.getMinutes() / 60 }; }
  }
  var now = officeNow(), today = HOURS[now.day], isOpen = !!(today && now.h >= today[0] && now.h < today[1]);
  var card = $('[data-open-card]');
  if (card) {
    card.classList.toggle('closed', !isOpen);
    $('[data-open-label]', card).textContent = isOpen ? 'Open now' : 'Closed now';
    $('[data-open-hours]', card).textContent = today ? 'Today ' + LABEL[now.day] : 'Opens Monday 8:00 am';
  }
  var ts = $('[data-open-status]');
  if (ts) ts.insertAdjacentHTML('afterbegin', '<i class="live' + (isOpen ? '' : ' off') + '"></i><b style="color:#fff">' + (isOpen ? 'Open now' : 'Closed now') + '</b> · ');
  $$('.hours tr[data-day="' + now.day + '"]').forEach(function (r) { r.classList.add('today'); });

  /* Lightbox for any gallery */
  var lb = $('.lightbox');
  if (lb) {
    var lbImg = $('img', lb), items = $$('.g-item'), cur = 0;
    var show = function (i) {
      cur = (i + items.length) % items.length;
      var img = $('img', items[cur]);
      lbImg.src = img.currentSrc || img.src; lbImg.alt = img.alt;
    };
    items.forEach(function (it, i) {
      it.addEventListener('click', function () { show(i); lb.classList.add('open'); document.body.style.overflow = 'hidden'; });
    });
    var closeLb = function () { lb.classList.remove('open'); document.body.style.overflow = ''; };
    $('.lb-close').addEventListener('click', closeLb);
    $('.lb-prev').addEventListener('click', function () { show(cur - 1); });
    $('.lb-next').addEventListener('click', function () { show(cur + 1); });
    lb.addEventListener('click', function (e) { if (e.target === lb) closeLb(); });
    document.addEventListener('keydown', function (e) {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'ArrowLeft') show(cur - 1);
      if (e.key === 'ArrowRight') show(cur + 1);
      if (e.key === 'Escape') closeLb();
    });
  }

  /* Video modal */
  var vm = $('.video-modal');
  if (vm) {
    var frame = $('.vm-frame', vm);
    var closeVm = function () { vm.classList.remove('open'); frame.innerHTML = ''; document.body.style.overflow = ''; };
    $$('[data-video]').forEach(function (b) {
      b.addEventListener('click', function () {
        frame.innerHTML = '<video controls autoplay playsinline src="' + b.dataset.video + '"></video>';
        vm.classList.add('open'); document.body.style.overflow = 'hidden';
        $('.vm-close', vm).focus();
      });
    });
    $$('[data-youtube]').forEach(function (b) {
      b.addEventListener('click', function (e) {
        if (location.protocol === 'file:') return; // YouTube embeds need a web server; open on YouTube instead
        e.preventDefault();
        frame.innerHTML = '<iframe src="https://www.youtube.com/embed/' + b.dataset.youtube + '?autoplay=1&rel=0" title="Video" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin" style="width:100%;height:100%;border:0"></iframe>';
        vm.classList.add('open'); document.body.style.overflow = 'hidden';
      });
    });
    $('.vm-close', vm).addEventListener('click', closeVm);
    vm.addEventListener('click', function (e) { if (e.target === vm) closeVm(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && vm.classList.contains('open')) closeVm(); });
  }
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setMenu(false); });

  /* Forms: prefill from quick-booking bar, validate, submit */
  var form = $('.sc-form');
  if (form) {
    var q = new URLSearchParams(location.search);
    [['name', 'name'], ['phone', 'phone'], ['date', 'preferred_date'], ['time', 'preferred_time']].forEach(function (m) {
      var v = q.get(m[0]), f = form.elements[m[1]];
      if (v && f) f.value = v;
    });
    if (q.get('name')) { var msg = form.elements.message; if (msg && !msg.value) msg.focus(); }

    var setErr = function (field, text) {
      var wrap = field.closest('.field');
      wrap.classList.toggle('invalid', !!text);
      var e = $('.err', wrap);
      if (text && !e) { e = document.createElement('span'); e.className = 'err'; wrap.appendChild(e); }
      if (e) e.textContent = text || '';
    };
    var validate = function () {
      var ok = true;
      $$('[required]', form).forEach(function (f) {
        var v = f.value.trim(), t = '';
        if (!v) t = 'This field is required.';
        else if (f.type === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) t = 'Please enter a valid email.';
        else if (f.type === 'tel' && v.replace(/\D/g, '').length < 10) t = 'Please enter a 10-digit phone number.';
        setErr(f, t); if (t) ok = false;
      });
      return ok;
    };
    form.addEventListener('input', function (e) { if (e.target.closest('.invalid')) validate(); });

    var status = $('.form-status', form);
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      status.className = 'form-status'; status.textContent = '';
      if (!validate()) { var first = $('.invalid input, .invalid textarea', form); if (first) first.focus(); return; }
      if (form.elements.website && form.elements.website.value) return; // bot
      var data = new FormData(form), btn = $('button[type=submit]', form);
      btn.disabled = true;
      var done = function (ok) {
        btn.disabled = false;
        status.className = 'form-status ' + (ok ? 'ok' : 'bad');
        status.textContent = ok
          ? 'Thank you! Your request was sent. A member of our staff will call you to confirm.'
          : 'Your email app has opened with your request. If it did not, please call us at (251) 494-6187.';
        if (ok) form.reset();
      };
      var mailFallback = function () {
        var lines = [];
        data.forEach(function (v, k) { if (k !== 'website' && k !== 'form' && v) lines.push(k.replace(/_/g, ' ') + ': ' + v); });
        var subject = form.dataset.form === 'appointment' ? 'Appointment Request' : 'Website Message';
        location.href = 'mailto:info@smilecentermobile.com?subject=' + encodeURIComponent(subject + ' – ' + data.get('name')) + '&body=' + encodeURIComponent(lines.join('\n'));
        done(false);
      };
      if (location.protocol === 'file:') return mailFallback();
      fetch(form.action, { method: 'POST', body: data, headers: { 'Accept': 'application/json' } })
        .then(function (r) { return r.ok ? r.json() : Promise.reject(); })
        .then(function (j) { j && j.ok ? done(true) : mailFallback(); })
        .catch(mailFallback);
    });
  }

  /* Blog: search + load more */
  var grid = $('[data-blog-grid]');
  if (grid) {
    var cards = $$('.post-card', grid), shown = 12, more = $('[data-load-more]'), search = $('[data-blog-search]'), none = $('.no-results');
    var render = function () {
      var term = (search.value || '').trim().toLowerCase(), n = 0, match = 0;
      cards.forEach(function (c) {
        var ok = !term || c.dataset.title.indexOf(term) > -1;
        if (ok) match++;
        var vis = ok && (term ? true : n < shown);
        if (ok) n++;
        c.classList.toggle('hidden', !vis);
        if (vis) c.classList.add('in');
      });
      more.hidden = !!term || shown >= cards.length;
      none.hidden = match > 0;
    };
    more.addEventListener('click', function () { shown += 12; render(); });
    search.addEventListener('input', render);
    render();
  }

  /* Year */
  $$('.year').forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();
