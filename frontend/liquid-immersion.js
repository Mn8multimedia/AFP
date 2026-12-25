/**
 * SAVIA BLOOM — Isolated Procedural Liquid Immersion Engine (M3)
 * Zero external dependencies. Renders translucent ruby-rose & champagne-gold liquid ribbons,
 * refracted golden sunlight caustics, drifting hibiscus petals, and rising micro-bubbles.
 * Respects prefers-reduced-motion and pauses automatically off-screen.
 */
export function initLiquidImmersion(canvas, options = {}) {
  if (!canvas) return { setStatic: () => {}, destroy: () => {} };
  const ctx = canvas.getContext("2d");
  const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
  let isStatic = Boolean(options.staticMode || mq.matches);
  let isVisible = true;
  let rafId = null;
  let t = 0;
  let scrollBoost = 0;
  let lastScrollY = window.scrollY;

  const petals = Array.from({ length: 16 }, (_, i) => ({
    x: (i * 0.067 + 0.04) % 1,
    y: (i * 0.13 + 0.08) % 1,
    rx: 14 + (i % 5) * 6,
    ry: 8 + (i % 4) * 3,
    rot: (i * 0.9) % (Math.PI * 2),
    vRot: (i % 2 === 0 ? 1 : -1) * (0.004 + (i % 4) * 0.002),
    vx: 0.00022 + (i % 5) * 0.00009,
    vy: -0.00018 - (i % 3) * 0.00008,
    hue: i % 3 === 0 ? "rgba(229, 98, 92, 0.56)" : (i % 3 === 1 ? "rgba(181, 28, 56, 0.62)" : "rgba(244, 152, 126, 0.48)"),
  }));

  const bubbles = Array.from({ length: 34 }, (_, i) => ({
    x: (i * 0.091 + 0.02) % 1,
    y: (i * 0.173) % 1,
    r: 2 + (i % 6) * 2.2,
    vy: 0.00045 + (i % 5) * 0.00022,
    phase: i * 0.7,
  }));

  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const rect = canvas.getBoundingClientRect();
    canvas.width = Math.max(1, Math.floor(rect.width * dpr));
    canvas.height = Math.max(1, Math.floor(rect.height * dpr));
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    renderFrame(t);
  }

  function drawRibbon(w, h, yRatio, amp, freq, phase, colorStart, colorEnd, thickness) {
    ctx.save();
    const grad = ctx.createLinearGradient(0, 0, w, h);
    grad.addColorStop(0, colorStart);
    grad.addColorStop(0.5, colorEnd);
    grad.addColorStop(1, colorStart);
    ctx.strokeStyle = grad;
    ctx.lineWidth = thickness;
    ctx.lineCap = "round";
    ctx.beginPath();
    const steps = 64;
    for (let i = 0; i <= steps; i++) {
      const px = (i / steps) * (w + 80) - 40;
      const py =
        h * yRatio +
        Math.sin((i / steps) * Math.PI * freq + phase) * amp +
        Math.cos((i / steps) * Math.PI * (freq * 0.6) - phase * 0.7) * (amp * 0.45);
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    ctx.stroke();
    ctx.restore();
  }

  function renderFrame(time) {
    const w = canvas.clientWidth || 1200;
    const h = canvas.clientHeight || 700;

    // Deep velvety hibiscus-ruby base gradient
    const bg = ctx.createRadialGradient(w * 0.72, h * 0.28, 30, w * 0.5, h * 0.5, Math.max(w, h) * 0.85);
    bg.addColorStop(0, "#8f2737");
    bg.addColorStop(0.42, "#571320");
    bg.addColorStop(1, "#24070e");
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);

    // Refracted warm sunlight caustics
    ctx.save();
    ctx.globalCompositeOperation = "screen";
    for (let i = 0; i < 4; i++) {
      const cx = w * (0.22 + i * 0.22 + Math.sin(time * 0.35 + i * 1.4) * 0.04);
      const cy = h * (0.25 + Math.cos(time * 0.28 + i) * 0.08);
      const rg = ctx.createRadialGradient(cx, cy, 8, cx, cy, Math.max(w, h) * 0.32);
      rg.addColorStop(0, "rgba(246, 206, 152, 0.20)");
      rg.addColorStop(0.55, "rgba(218, 114, 118, 0.08)");
      rg.addColorStop(1, "rgba(0, 0, 0, 0)");
      ctx.fillStyle = rg;
      ctx.fillRect(0, 0, w, h);
    }

    // Translucent flowing liquid ribbons (continuous forward motion)
    drawRibbon(w, h, 0.32, 46, 2.2, time * 0.75, "rgba(245, 202, 154, 0.05)", "rgba(248, 185, 160, 0.30)", 44);
    drawRibbon(w, h, 0.52, 62, 1.8, time * 0.58 + 1.4, "rgba(214, 72, 92, 0.08)", "rgba(255, 224, 196, 0.28)", 26);
    drawRibbon(w, h, 0.70, 50, 2.5, time * 0.85 + 2.6, "rgba(240, 178, 128, 0.04)", "rgba(255, 232, 208, 0.24)", 14);
    ctx.restore();

    // Drifting translucent botanical petals
    for (const p of petals) {
      const px = p.x * w;
      const py = p.y * h;
      ctx.save();
      ctx.translate(px, py);
      ctx.rotate(p.rot);
      ctx.fillStyle = p.hue;
      ctx.beginPath();
      ctx.ellipse(0, 0, p.rx, p.ry, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = "rgba(255, 220, 195, 0.22)";
      ctx.lineWidth = 1;
      ctx.stroke();
      ctx.restore();
    }

    // Glistening rising micro-bubbles
    for (const b of bubbles) {
      const bx = (b.x + Math.sin(time * 0.9 + b.phase) * 0.008) * w;
      const by = b.y * h;
      ctx.save();
      ctx.beginPath();
      ctx.arc(bx, by, b.r, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(255, 236, 218, 0.14)";
      ctx.fill();
      ctx.strokeStyle = "rgba(255, 224, 190, 0.48)";
      ctx.lineWidth = 1;
      ctx.stroke();
      // Specular glint
      ctx.beginPath();
      ctx.arc(bx - b.r * 0.32, by - b.r * 0.32, Math.max(0.8, b.r * 0.26), 0, Math.PI * 2);
      ctx.fillStyle = "rgba(255, 250, 244, 0.72)";
      ctx.fill();
      ctx.restore();
    }
  }

  function tick() {
    if (isStatic || !isVisible) {
      rafId = null;
      return;
    }
    const dt = 0.016 + scrollBoost;
    t += dt;
    scrollBoost *= 0.88;

    for (const p of petals) {
      p.x = (p.x + p.vx * (1 + scrollBoost * 24)) % 1.06;
      p.y = p.y + p.vy * (1 + scrollBoost * 18);
      if (p.y < -0.06) p.y = 1.06;
      p.rot += p.vRot;
    }
    for (const b of bubbles) {
      b.y -= b.vy * (1 + scrollBoost * 28);
      if (b.y < -0.04) b.y = 1.04;
    }
    renderFrame(t);
    rafId = requestAnimationFrame(tick);
  }

  function onScroll() {
    const dy = Math.abs(window.scrollY - lastScrollY);
    lastScrollY = window.scrollY;
    scrollBoost = Math.min(0.05, scrollBoost + dy * 0.00018);
  }

  const io = new IntersectionObserver(
    (entries) => {
      isVisible = Boolean(entries[0]?.isIntersecting);
      if (isVisible && !isStatic && !rafId) rafId = requestAnimationFrame(tick);
    },
    { threshold: 0.05 }
  );
  io.observe(canvas);
  window.addEventListener("resize", resize);
  window.addEventListener("scroll", onScroll, { passive: true });
  resize();
  if (!isStatic) rafId = requestAnimationFrame(tick);

  return {
    setStatic(val) {
      isStatic = Boolean(val || mq.matches);
      if (isStatic && rafId) {
        cancelAnimationFrame(rafId);
        rafId = null;
      }
      renderFrame(t);
      if (!isStatic && isVisible && !rafId) rafId = requestAnimationFrame(tick);
    },
    destroy() {
      if (rafId) cancelAnimationFrame(rafId);
      io.disconnect();
      window.removeEventListener("resize", resize);
      window.removeEventListener("scroll", onScroll);
    },
  };
}
