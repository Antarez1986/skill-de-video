/* Sakura · perspectivas — cambia las animaciones de Sakura por las de las 6 hojas nuevas (assets/characters/sakura_persp/).
   Se activa con  ?persp=1  (queda guardado en este navegador) y se apaga con  ?persp=0.  Sin el parámetro no hace nada.
   Cambia window.SAKURA_EVE_MANIFEST (juego principal, nivel 1 y nivel 2) y window.NIVEL3_SAKURA_ESPALDA (nivel 3).
   Lo que no tiene animación nueva (pared, planeo completo) conserva los cuadros anteriores. */
(function (root) {
  'use strict';
  function activo() {
    var m = /[?&]persp=(\d)/.exec((root.location && root.location.search) || '');
    try { if (m) root.localStorage.setItem('sakura_persp', m[1]); } catch (e) { }
    if (m) return m[1] === '1';
    try { return root.localStorage.getItem('sakura_persp') === '1'; } catch (e) { return false; }
  }
  root.SakuraPersp = { activo: activo };
  var P = root.SAKURA_PERSP_MANIFEST;
  if (!P || !activo()) return;
  var IDX = {}; // nombre de cuadro (sin extensión) → datos
  Object.keys(P.animations).forEach(function (a) { P.animations[a].frames.forEach(function (f) { IDX[f.file.replace(/\.png$/, '')] = f; }); });
  Object.keys(P.views).forEach(function (v) { var f = P.views[v]; IDX[f.file.replace(/\.png$/, '')] = f; });
  var web = function (f) { return f.replace(/\.png$/, '.webp'); };
  function F(nombre, i) { var f = IDX[nombre]; if (!f) throw new Error('Sakura persp: falta ' + nombre); return { file: web(f.file), w: f.w, h: f.h, ax: f.ax, ay: f.ay, index: i == null ? 1 : i }; }
  function seq(lista) { return lista.map(function (n, i) { return F(n, i + 1); }); }
  function A(lista, fps, loop) { return { fps: fps, loop: !!loop, frames: seq(lista) }; }
  var run = []; for (var i = 1; i <= 8; i++) run.push('run_lado_0' + i);
  var S = ['salto_01_agacha', 'salto_02_despegue', 'salto_03_subida', 'salto_04_recogida', 'salto_05_cima', 'salto_06_inicio_caida', 'salto_07_caida', 'salto_08_aterriza'];
  var K = ['kunai_01_guardia', 'kunai_02_carga', 'kunai_03_lanza_der', 'kunai_04_lanza_izq', 'kunai_05_lanza_doble', 'kunai_06_lanza_corriendo', 'kunai_07_lanza_aire', 'kunai_08_recupera'];

  /* ── Juego principal, nivel 1 y nivel 2 ── */
  var M0 = root.SAKURA_EVE_MANIFEST;
  if (M0 && M0.animations && !M0.__persp) {
    var old = M0.animations, an = {};
    // lo que no se reemplaza se conserva, con la ruta relativa a la carpeta nueva
    Object.keys(old).forEach(function (n) {
      an[n] = { fps: old[n].fps, loop: old[n].loop, frames: old[n].frames.map(function (f) { return Object.assign({}, f, { file: '../sakura_assets/sakura/' + f.file }); }) };
    });
    Object.assign(an, {
      idle: A(['accion_idle', 'vista_lado_der'], 1.6, true),
      walk: A(run, 10, true), run: A(run, 14, true), sprint: A(run, 18, true),
      jump: A([S[0], S[1], S[2], S[2], S[3], S[4], S[5], S[5], S[6], S[7]], 12, false),
      jump_rise: A([S[2], S[3], S[4]], 12, false),
      jump_fall: A([S[5], S[6]], 10, true),
      land: A([S[6], S[7]], 14, false),
      glide_start: A(['accion_doble_salto'], 10, false), glide: A(['accion_doble_salto'], 8, true),
      fall: A([S[5], S[6]], 8, true),
      crouch_enter: A(['accion_agachar'], 12, false), crouch: A(['accion_agachar'], 6, true), crawl: A(['accion_agachar'], 8, true),
      slide: A(['accion_deslizar'], 14, false), dash: A(['run_lado_04'], 12, false),
      melee: A([K[0], K[1], K[2], K[2], K[3], K[4], K[4], K[5], K[6], K[7]], 14, false),
      kunai: A([K[0], K[1], K[2], K[4]], 12, false),
      special: A([K[1], K[3], K[4], K[5], K[6], K[7]], 10, false),
      special_full: A([K[0], K[1], K[2], K[3], K[4], K[4], K[5], K[6], K[6], K[7]], 11, false),
      hurt: A(['accion_golpe', 'accion_golpe', 'accion_caida', 'accion_caida'], 12, false),
      death: A(['accion_golpe', 'accion_caida', 'accion_caida', 'accion_caida'], 8, false),
      win: A(['accion_victoria', 'accion_victoria_frente'], 8, false)
    });
    var M = Object.assign({}, M0, { __persp: true, sinReescalaKunai: true, base: 'assets/characters/sakura_persp/', animations: an });
    M.idle = an.idle.frames; M.walk = an.walk.frames; M.run = an.run.frames; M.sprint = an.sprint.frames; M.jump = an.jump.frames;
    M.crouch = an.crouch.frames; M.atk = an.melee.frames; M.hurt = an.hurt.frames; M.death = an.death.frames;
    root.SAKURA_EVE_MANIFEST = M;
  }

  /* ── Nivel 3 (corredor de carriles): Sakura de espalda con las hojas nuevas ── */
  var B0 = root.NIVEL3_SAKURA_ESPALDA;
  if (B0 && B0.animations && !B0.__persp) {
    var refH = IDX['espalda_correr_a'].h, k = refH / B0.refH, an3 = {};
    Object.keys(B0.animations).forEach(function (n) {   // lo no reemplazado: cuadros anteriores, ampliados para que se vean del mismo tamaño
      var o = B0.animations[n];
      an3[n] = { fps: o.fps, loop: o.loop, frames: o.frames.map(function (f) { return { file: '../../nivel3/heroe/sakura/' + f.file, w: Math.round(f.w * k), h: Math.round(f.h * k), ax: Math.round(f.ax * k), ay: Math.round(f.ay * k) }; }) };
    });
    var q = function (l) { return l.map(function (n) { var f = F(n); return { file: f.file, w: f.w, h: f.h, ax: f.ax, ay: f.ay }; }); };
    var viejo = function (n, i) { var f = an3[n].frames[i]; return f; };
    var celebraViejo = an3.celebra ? [viejo('celebra', 6), viejo('celebra', 7)] : [];   // 6 y 7 = espera en la plaza (se conservan)
    Object.assign(an3, {
      run: { fps: 10, loop: true, frames: q(['espalda_correr_a', 'espalda_correr_b']) },
      run_b: { fps: 12, loop: true, frames: q(['espalda_correr_a', 'espalda_correr_b']) },
      jump: { fps: 12, loop: false, frames: q(['espalda_salto']) },
      roll: { fps: 11, loop: false, frames: q(['espalda_deslizar']) },
      carril: { fps: 12, loop: false, frames: q(['espalda_correr_a', 'espalda_inclina_a', 'espalda_inclina_b', 'espalda_correr_b']) },
      hurt: { fps: 14, loop: false, frames: q(['accion_golpe', 'accion_golpe', 'accion_caida', 'accion_caida']) },
      celebra: { fps: 8, loop: false, frames: q(['accion_victoria_frente', 'accion_victoria', 'accion_victoria_frente', 'accion_victoria', 'accion_victoria_frente', 'accion_victoria']).concat(celebraViejo) }
    });
    root.NIVEL3_SAKURA_ESPALDA = { __persp: true, base: 'assets/characters/sakura_persp/', refH: refH, animations: an3 };
  }
})(typeof window !== 'undefined' ? window : globalThis);
