// One vector animal walks, climbs and sleeps above the stationary wordmark.
(() => {
  const brand = document.querySelector(".brand");
  const climber = brand.querySelector(".climber");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const key = "eigenarts.capybara";
  let state = "plain";
  let waitForLeave = false;
  let instantHover = -Infinity;

  function remember(state) {
    try {
      if (state === "plain") sessionStorage.removeItem(key);
      else sessionStorage.setItem(key, state);
    } catch { /* Storage is optional. */ }
  }

  function settle() {
    state = "settled";
    brand.classList.add("settled");
    climber.classList.remove("climbing");
    remember("settled");
  }

  function reset() {
    state = "plain";
    waitForLeave = brand.matches(":hover");
    brand.classList.remove("settled");
    climber.classList.remove("climbing");
    remember(state);
  }

  // Interpolate poses in the artwork's coordinates. Repeated positions are holds.
  function ease(start, end, t) {
    const u = Math.max(0, Math.min(1, (t - start) / (end - start)));
    return u * u * (3 - 2 * u);
  }

  function pose(t, keys) {
    let i = 1;
    while (i < keys.length - 1 && t > keys[i][0]) i++;
    const a = keys[i - 1], b = keys[i];
    const u = ease(a[0], b[0], t);
    return a.slice(1).map((value, j) => value + (b[j + 1] - value) * u);
  }

  function move(part, x, y, angle = 0, width = 1, height = 1) {
    part.setAttribute("transform", `translate(${x} ${y}) rotate(${angle}) scale(${width} ${height})`);
  }

  // Draw each leg from the moving shoulder or hip to a paw fixed on the ground
  // or a letter. The last coordinate shows the sole as the hind foot lifts.
  function leg(id) {
    const group = climber.querySelector("#capy-" + id);
    const outline = group.querySelector(".limb"), fur = group.querySelector(".fur");
    const toes = group.querySelector(".toes"), pads = group.querySelector(".pads");
    return (x, y, bend, [px, py, sole = 0], rest = 0) => {
      const curve = `M${x} ${y} Q${(x + px) / 2 + bend} ${(y + py) / 2} ${px} ${py - 24}`;
      outline.setAttribute("d", curve);
      fur.setAttribute("d", curve);
      move(toes, px, py - 24, -bend * sole + rest, 1 + .14 * sole, 1 + .24 * sole);
      pads.style.opacity = sole;
    };
  }

  function animate(leaving = false, instant = false) {
    if (state !== (leaving ? "settled" : "plain")) return;
    state = leaving ? "leaving" : "climbing";

    const part = name => climber.querySelector("." + name);
    const body = climber.querySelector("#capy-body"), head = part("head");
    const back = part("upper-back"), rump = part("rump"), belly = part("belly");
    const haunch = part("haunch"), shadow = part("shadow"), arm = part("near-leg");
    const face = part("face"), awake = part("awake"), asleep = part("asleep");
    const orange = part("mandarin"), leftEar = part("ear-left"), rightEar = part("ear-right");
    const frontL = leg("front-left"), frontR = leg("front-right");
    const rearL = leg("rear-left"), rearR = leg("rear-right");
    const animal = part("animal"), loose = part("loose-fruit"), fruitShadow = part("fruit-shadow");
    animal.removeAttribute("transform");
    loose.style.opacity = fruitShadow.style.opacity = 0;
    orange.style.opacity = 1;

    function frame(t, walkDistance) {
      // Five strides, slowing into the turn. Only the swinging paw travels.
      const remaining = Math.max(0, 1.8 - t);
      const distance = walkDistance ?? 600 * (remaining < .4 ? remaining ** 2 / .8 : remaining - .2);
      const stride = 192, cycle = (960 - distance) / stride;
      const walking = ease(0, 65, Math.abs(distance));
      const bob = Math.sin(cycle * 4 * Math.PI) * walking;
      function step(offset, phase) {
        const u = (cycle + phase) % 1;
        const swing = ease(.5, 1, u);
        return [778 + distance + offset + stride * (u - .25 - swing),
          794 - 120 * swing * (1 - swing) * walking];
      }

      // Body and head turn separately. The head leads each change of direction.
      const side = 1 - ease(1.76, 2.24, t) + ease(3.96, 4.52, t);
      const profile = 1 - ease(1.62, 2.13, t) + ease(3.86, 4.38, t);
      // seconds, centre x/y, roll, vertical stretch
      const [cx, cy, tilt, stretch] = pose(t, [
        [1.73, 778, 661, 0, 1], [2.18, 730, 681, 0, 1.03],
        [2.32, 731, 696, 0, .94], [2.64, 719, 619, -6, 1.26],
        [2.81, 733, 611, 3, 1.28], [2.92, 733, 620, 5, 1.23],
        [3.15, 691, 576, -7, 1.18], [3.44, 731, 530, 8, 1.15],
        [3.72, 699, 468, -6, 1.07], [3.96, 730, 444, 0, 1],
        [4.23, 773, 411, 4, .99], [4.47, 789, 403, 0, 1],
        [4.78, 775, 457, -2, .92], [5, 775, 449, 0, .96],
      ]);
      const x = cx + distance, y = cy + 6 * bob;
      move(body, x, y, tilt + 2 * bob, .79 + .21 * side, stretch);
      move(haunch, x + 98 * side, y + 34, 3 * bob);
      shadow.setAttribute("cx", x - 58 * side);
      shadow.setAttribute("rx", 188);
      shadow.style.opacity = .14 * (1 - ease(2.85, 3.42, t));
      belly.style.opacity = side;
      rump.style.opacity = 1 - side;
      haunch.style.opacity = arm.style.opacity = ease(.78, 1, side);
      back.style.opacity = profile < .42 ? 1 : 0;

      const [hx, hy, nod, rock] = pose(t, [
        [1.47, 612, 646, 0, 0],
        [1.72, 613, 629, 12, 8], [2.15, 730, 594, 0, -6],
        [2.32, 729, 609, 0, 0], [2.62, 721, 498, -4, -8],
        [2.81, 733, 491, 3, 6], [2.92, 731, 509, 4, 10],
        [3.15, 691, 463, -4, -10], [3.44, 728, 414, 6, 9],
        [3.72, 706, 375, -5, -9], [3.9, 726, 368, 0, 4],
        [4.23, 638, 375, 3, 12], [4.47, 623, 388, 0, -6],
        [4.78, 621, 454, -3, -12], [4.9, 621, 444, 1, 6], [5.06, 621, 448, 0, 0],
      ]);
      move(head, hx + distance, hy + 8 * bob, nod + 3 * bob, .88 + .12 * profile);
      move(face, -222 * (1 - profile), 0, 0, .35 + .65 * profile);
      face.style.opacity = ease(.25, .48, profile);
      move(leftEar, -69 + 46 * profile, -56, -18 * (1 - profile));
      move(rightEar, 67 + 13 * profile, -57, 14 * (1 - profile));
      move(orange, 22 * profile, -87, rock + 6 * bob);
      const blink = ease(4.53, 4.63, t);
      move(awake, 0, -20 * blink, 0, 1, 1 - blink);
      asleep.style.opacity = blink;

      // Grab the crests of g and n. Push off the sweeping tail of g, then
      // the slanted stem of n. The last two steps spread the paws to rest.
      const fl = step(-92, 0), fr = step(-92, .5);
      const rl = step(89, .64), rr = step(89, .14);
      frontL(x - 72 - 8 * side - 80 * ease(3.96, 4.52, t), y - 39 + 64 * side, -20, pose(t, [
        [1.8, ...fl], [1.93, 601, 743], [2.11, 618, 763],
        [2.34, 618, 763], [2.57, 600, 501], [2.66, 616, 533],
        [4.38, 616, 533], [4.51, 581, 494], [4.71, 568, 542],
      ]), 18 * blink);
      frontR(x + 72 - 137 * side, y - 39 + 63 * side, 18 - 34 * side, pose(t, [
        [1.8, ...fr], [2, 806, 731], [2.2, 841, 761],
        [2.44, 841, 761], [2.71, 856, 501], [2.81, 829, 534],
        [4.02, 829, 534], [4.2, 773, 479], [4.38, 703, 541],
      ]), 24 * blink);
      rearL(x - 56 + 145 * side, y + 40, -21, pose(t, [
        [1.8, ...rl, 0], [1.98, 741, 753, .5], [2.15, 667, 794, 0],
        [2.89, 667, 794, 0], [3.08, 559, 646, 1], [3.16, 583, 683, 0],
        [3.42, 583, 683, 0], [3.65, 583, 505, 1], [3.77, 633, 528, 0],
        [3.99, 633, 528, 0], [4.19, 760, 482, .7], [4.36, 846, 523, 0],
      ]));
      rearR(x + 58 + 42 * side, y + 40, 20, pose(t, [
        [2.15, ...rr, 0], [2.26, 829, 755, .5], [2.37, 795, 794, 0],
        [3.16, 795, 794, 0], [3.34, 843, 600, 1], [3.44, 802, 639, 0],
        [3.6, 802, 639, 0], [3.85, 865, 499, 1], [3.97, 822, 533, 0],
        [4.38, 822, 533, 0], [4.5, 879, 477, .5], [4.68, 918, 535, 0],
      ]), -58 * blink);
    }

    // Fold the head and paws in before rolling over the shoulders. Keep the
    // lowest point of the head, back or feet on the ground through the turn.
    const ground = 794;
    function tumble(t) {
      const turn = ease(.08, .96, t);
      const tuck = ease(0, .34, t) - ease(.71, 1, t);
      const angle = -360 * turn;
      const rad = angle * Math.PI / 180;
      const bx = 60 - 32 * tuck, by = -20 * tuck;
      const hx = -106 + 51 * tuck, hy = -15 + 52 * tuck, nod = -62 * tuck;
      const width = 1 - .13 * tuck, height = 1 + .26 * tuck;
      let bottom = 0;
      function contact(x, y, rx, ry, tilt = 0) {
        const a = rad + tilt * Math.PI / 180;
        const edge = Math.hypot(rx * Math.sin(a), ry * Math.cos(a));
        bottom = Math.max(bottom, x * Math.sin(rad) + y * Math.cos(rad) + edge);
      }
      contact(bx, by, 144 * width, 79 * height);
      contact(hx, hy, 107, 73, nod);
      move(body, bx, by, 0, width, height);
      move(haunch, bx + 98 * width, by + 34, 0, width);
      move(head, hx, hy, nod);
      move(awake, 0, -20 * tuck, 0, 1, 1 - tuck);
      asleep.style.opacity = tuck;
      function fold(draw, joint, bend, startX, endX, foldedX, foldedY) {
        const x = t < .5 ? startX : endX;
        const px = x + (foldedX - x) * tuck, py = 133 + (foldedY - 133) * tuck;
        contact(px, py - 24, 27, 24);
        draw(bx + joint * width, by + 32, bend, [px, py]);
      }
      fold(frontL, -80, -20, 16, -80, -24, 99);
      fold(frontR, -65, -16, -80, 16, 10, 112);
      fold(rearL, 89, -21, 128, 187, 67, 94);
      fold(rearR, 100, 20, 187, 128, 84, 87);
      const x = 622 - 480 * turn;
      move(animal, x, ground - bottom, angle);
      shadow.setAttribute("cx", x);
      shadow.setAttribute("rx", 188 - 58 * tuck);
    }

    // The orange leaves the head at the start of the roll. Each bounce is
    // shorter and lower, with a little forward travel after the last one.
    const fruitX = 690, fruitY = ground - 25;
    function bounce(t) {
      const fall = Math.min(t / .88, 1);
      const arc = (start, duration, high) => {
        const u = (t - start) / duration;
        return u > 0 && u < 1 ? 4 * high * u * (1 - u) : 0;
      };
      const x = 538 + 125 * fall + (fruitX - 663) * ease(.88, 1.57, t);
      const y = 559 + (fruitY - 559) * fall * fall - arc(0, .88, 206)
        - arc(.88, .37, 61) - arc(1.25, .21, 19) - arc(1.46, .11, 5);
      const squash = .2 * Math.max(0, 1 - Math.abs(t - .88) / .055);
      orange.style.opacity = 0;
      loose.style.opacity = 1;
      const spin = 360 * fall + arc(.88, .37, 27) - arc(1.25, .21, 12) + arc(1.46, .11, 5);
      move(loose, x, y + 25 * squash, spin, 1 + squash, 1 - squash);
      fruitShadow.setAttribute("cx", x);
      fruitShadow.style.opacity = .2 * ease(560, fruitY, y);
    }

    // Face right for the sprint. Brake for one stride, lower the muzzle to
    // the fruit and run on with it attached to the mouth.
    function gallop(t) {
      const pickup = .86, release = 1.02;
      const caught = t >= pickup;
      const dip = ease(.61, pickup, t) - ease(release, 1.29, t);
      const mouthAngle = Math.PI / 12;
      const stopX = fruitX - 166 - (85 * Math.cos(mouthAngle) - 60 * Math.sin(mouthAngle));
      const stopY = fruitY - 85 * Math.sin(mouthAngle) - 60 * Math.cos(mouthAngle);
      const distance = Math.max(0, pickup - t, t - release);
      const travel = 1080 * (distance < .24 ? distance ** 2 / .48 : distance - .12);
      const x = stopX + (caught ? travel : -travel);
      const run = ease(0, .24, distance);
      const stride = 312, cycle = (x - stopX) / stride + 4;
      const beat = Math.sin(2 * Math.PI * cycle) * run;
      const flight = 26 * Math.max(0, -beat) ** 2;
      const y = 647 + 17 * beat + 31 * dip - flight;
      move(animal, x, y, 0, -1, 1);
      move(body, 0, 0, 6 * beat, 1 + .045 * beat, 1 - .055 * beat);
      move(haunch, 98, 34 + 9 * beat, 9 * beat);
      move(head, -166, -16 + (stopY - 678 + 16) * dip - 9 * beat, -15 * dip - 5 * beat);
      move(awake, 0, -20 * dip, 0, 1, 1 - dip);
      asleep.style.opacity = dip;
      shadow.setAttribute("cx", x + 58);
      shadow.setAttribute("rx", 188);
      shadow.style.opacity = .12 + .04 * beat;
      function paw(offset, phase) {
        const u = (cycle + phase) % 1;
        const swing = ease(.32, 1, u);
        return [offset + stride * (u - .16 - swing) * run,
          ground - y - flight - 54 * Math.sin(Math.PI * swing) * run];
      }
      frontL(-80, 25, -20, paw(-101, .06));
      frontR(-65, 24, -16, paw(-82, .18));
      rearL(89, 40, -21, paw(88, .49));
      rearR(100, 40, 20, paw(105, .61));
      if (caught) {
        loose.style.opacity = fruitShadow.style.opacity = 0;
        orange.style.opacity = 1;
        move(orange, -85, 60, 15 + 9 * beat, -1, 1);
      }
    }

    let walkingLeft = false;
    function depart(t) {
      // Retrace the paw contacts on the g and n, then take one step left.
      if (t < 2.5) {
        frame(5.08 - (5.08 - 1.8) * t / 2.5);
        return;
      }
      if (t < 3) {
        const step = ease(2.5, 3, t);
        frame(1.8 - .33 * step, -96 * step);
        return;
      }
      if (!walkingLeft) {
        frame(1.47, -96);
        walkingLeft = true;
      }
      bounce(t - 3);
      if (t < 4) tumble(t - 3);
      else if (t < 5.53) {
        animal.removeAttribute("transform");
        frame(1.47, -576 - 600 * (t - 4));
      } else gallop(t - 5.53);
    }

    function finish() {
      if (leaving) return reset();
      frame(5.08);
      settle();
    }
    if (instant || reduced.matches) return finish();
    if (leaving) {
      remember("plain");
      brand.classList.remove("settled");
    }
    const draw = leaving ? depart : frame;
    const duration = leaving ? 7.89 : 5.08;
    draw(0);
    climber.classList.add("climbing");
    const start = performance.now();
    function tick(now) {
      const t = Math.max(0, (now - start) / 1000);
      if (t >= duration || reduced.matches) return finish();
      draw(t);
      requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }

  // Keep the discovery while browsing this tab. A fresh visit or reload starts plain.
  try {
    const saved = sessionStorage.getItem(key);
    if (performance.getEntriesByType("navigation")[0]?.type === "reload" ||
        !document.referrer.startsWith(location.origin + "/")) {
      sessionStorage.removeItem(key);
    } else if (saved === "settled") animate(false, true);
    else if (saved === "arriving" && brand.hasAttribute("data-home")) animate();
  } catch { /* The interaction also works without session storage. */ }

  // A stationary pointer can fire pointerenter during a reload.
  brand.addEventListener("pointerleave", () => { waitForLeave = false; });
  brand.addEventListener("pointermove", event => {
    if (waitForLeave || event.pointerType === "touch" || state !== "plain") return;
    if (reduced.matches) instantHover = performance.now();
    animate();
  });
  brand.addEventListener("click", event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button) return;
    const home = brand.hasAttribute("data-home");
    // On inner pages the lettering still takes you home.
    const rect = brand.getBoundingClientRect();
    const x = (event.clientX - rect.left) / rect.width;
    const y = (event.clientY - rect.top) / rect.height;
    const onCapy = x >= .30 && x <= .65 && y >= .13 && y <= .56;
    if (state === "settled" && (home || onCapy)) {
      event.preventDefault();
      // Under reduced motion a single mouse click can also finish the arrival.
      if (event.detail && performance.now() - instantHover < 250) return;
      animate(true);
    } else if (home || (state === "leaving" && onCapy)) {
      event.preventDefault();
      animate();
    } else if (state !== "settled" && state !== "leaving") {
      // Preserve the Home link on inner pages, including taps and keyboard activation.
      remember("arriving");
    }
  });
})();
