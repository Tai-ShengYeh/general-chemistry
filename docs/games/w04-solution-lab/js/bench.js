/*
 * 動手做（bench）：三種實驗桌流程
 *   prepare：秤量 → 移入容量瓶 → 加少量水溶解 → 加水到刻度 → 倒轉混勻 → 濃度計驗收
 *   dilute ：移液管取原液 → 放入容量瓶 → 加水到刻度 → 倒轉混勻 → 濃度計驗收
 *   acid   ：容量瓶先放部分水 → 移液管取濃酸 → 酸慢慢加入水中 → 等回到室溫 → 加水到刻度 → 倒轉 → 驗收
 * 濃度計依學生實際秤的量、取的體積算出濃度，±1% 內才通過。
 */
(function () {
  'use strict';
  var Lab = window.Lab;
  var SX = 460, SW = 800;

  var FLOW = {
    prepare: ['stepWeigh', 'stepTransfer', 'stepDissolve', 'stepFill', 'stepInvert', 'stepMeter'],
    dilute: ['stepPipette', 'stepDeliver', 'stepFill', 'stepInvert', 'stepMeter'],
    acid: ['stepWaterFirst', 'stepPipette', 'stepAcid', 'stepCool', 'stepFill', 'stepInvert', 'stepMeter']
  };
  var FLAG = {
    stepWeigh: 'weighed', stepTransfer: 'transferred', stepDissolve: 'dissolved', stepFill: 'filled', stepInvert: 'inverted', stepMeter: 'metered',
    stepPipette: 'drawn', stepDeliver: 'delivered', stepWaterFirst: 'water', stepAcid: 'delivered', stepCool: 'cooled'
  };

  Lab.steps.bench = function (step, done) {
    var self = this, kind = step.kind, errors = 0, f = {};
    var dnd = this.dnd = new Lab.DnD(this);
    this.t(SX + 10, 88, Lab.t('benchTitle'), { size: 22, bold: true, color: Lab.CSS.accent });
    var instr = this.t(SX + 10, 120, '', { size: 23, bold: true, width: 470 });
    this.t(SX + 10, 196, Lab.t('benchHelp'), { size: 16, color: Lab.CSS.text2, width: 470 });
    // 濃度計面板（右上）
    var mg = this.add.graphics(); this.stage.add(mg);
    mg.fillStyle(0x34495e, 1); mg.fillRoundedRect(SX + 500, 84, 290, 140, 12);
    this.t(SX + 516, 92, Lab.t('meter'), { size: 17, bold: true, color: '#d5f5e3' });
    var unitC = 'M';
    this.t(SX + 516, 122, Lab.t('meterTarget') + '　' + Lab.Check.fmt(step.target.conc, 3) + ' ' + unitC, { size: 18, color: '#ffffff' });
    var meterRead = this.t(SX + 516, 152, Lab.t('meterGot') + '　—', { size: 22, bold: true, color: '#a3e4d7' });
    var meterMsg = this.t(SX + 516, 186, '', { size: 15, color: '#fdebd0', width: 260 });

    // 有第 6 件器材（量筒或溫度計）時，全部往左挪一點，標籤才不會擠在一起
    var six = !!(step.distractorCylinder || kind === 'acid');
    var LX = six ? 500 : 530, MX = six ? 640 : (kind === 'prepare' ? 700 : 680), EX = 1090;
    var label = function (x, y, s) { return self.t(x, y, s, { size: 15, color: Lab.CSS.text, origin: [0.5, 0], align: 'center', width: six ? 124 : 150 }); };
    var img = function (key, x, y, name) { var o = self.add.image(x, y, key); o.name = name; self.stage.add(o); return o; };
    var flow = FLOW[kind];
    var nextLabel = function () {
      for (var i = 0; i < flow.length; i++) if (!f[FLAG[flow[i]]]) return flow[i];
      return null;
    };
    var refresh = function () { var n = nextLabel(); instr.setText(n ? '▶ ' + Lab.t(n) : ''); drawFlask(); };
    var tooEarly = function () { Lab.sfx('bad'); Lab.toast(self, Lab.t('tooEarly', { s: Lab.t(nextLabel() || 'stepMeter') })); };
    var trap = function (text, tag) { Lab.sfx('bad'); errors++; if (tag) self.addTag(tag); Lab.sticky(self, { text: text, tag: tag, showTagMsg: false }); };

    /* 容量瓶：外框圖＋程式畫的液體 */
    var FX = six ? 810 : 880, FY = 450;
    var liquid = this.add.graphics(); this.stage.add(liquid);
    var mask = this.make.graphics({ add: false });
    mask.fillStyle(0xffffff); mask.fillCircle(FX, FY + 60, 72); mask.fillRect(FX - 14, FY - 120, 28, 140);
    liquid.setMask(mask.createGeometryMask());
    var solids = this.add.graphics(); this.stage.add(solids);
    var flask = img('flask', FX, FY, 'bench-flask');
    flask.setInteractive({ useHandCursor: true });
    label(FX, FY + 146, Lab.t('flask', { v: step.flask }));
    var warm = false;
    var drawFlask = function () {
      liquid.clear(); solids.clear();
      var top = null;
      if (f.filled) top = FY - 70;
      else if (f.dissolved || f.water || f.delivered) top = FY + (f.delivered && kind !== 'prepare' ? 20 : 40);
      if (top !== null) {
        liquid.fillStyle(warm ? 0xf5b7b1 : Lab.C.liquid, 0.85);
        liquid.fillRect(FX - 80, top, 160, FY + 140 - top);
      }
      if (f.transferred && !f.dissolved) {
        solids.fillStyle(0xfdfefe, 1); solids.lineStyle(1, 0xaab7b8, 1);
        for (var i = 0; i < 12; i++) { var x = FX - 30 + (i * 17) % 60, y = FY + 122 - (i % 3) * 6; solids.fillCircle(x, y, 5); solids.strokeCircle(x, y, 5); }
      }
    };

    /* 其他器材 */
    var items = {};
    var washX = six ? 965 : 1030, meterX = six ? 1215 : 1210;
    items.wash = img('wash', washX, 500, 'bench-wash'); label(washX, 576, Lab.t('wash'));
    items.meter = img('meter', meterX, 500, 'bench-meter'); label(meterX, 576, Lab.t('meter'));
    dnd.item(items.wash); dnd.item(items.meter);
    dnd.target(flask);
    var balance, paper = null, stock, pipette, cylinder, thermo, thermoText;
    if (kind === 'prepare') {
      items.reagent = img('reagent', LX, 480, 'bench-reagent'); label(LX, 552, Lab.t('reagent') + '\n' + Lab.L(step.reagent));
      balance = img('balance', MX, 500, 'bench-balance'); label(MX, 580, Lab.t('balance'));
      dnd.item(items.reagent); dnd.target(balance);
      if (step.distractorCylinder) {
        cylinder = img('cylinder', EX, 470, 'bench-cylinder'); label(EX, 586, Lab.t('cylinder', { v: step.distractorCylinder.toFixed(1) }));
        dnd.target(cylinder);
      }
    } else {
      stock = img('stock', LX, 480, 'bench-stock'); label(LX, 556, Lab.t('stock') + '\n' + Lab.L(step.stock));
      items.pipette = img('pipette', MX, 470, 'bench-pipette'); label(MX, 576, Lab.t('pipette', { v: step.pipette }));
      dnd.item(items.pipette); dnd.target(stock);
      if (step.distractorCylinder) {
        cylinder = img('cylinder', EX, 470, 'bench-cylinder'); label(EX, 586, Lab.t('cylinder', { v: step.distractorCylinder.toFixed(1) }));
        dnd.target(cylinder);
      }
      if (kind === 'acid') {
        // 原液瓶已經是目標：洗瓶拖到濃酸瓶 = 把水倒進濃酸（安全陷阱）
        thermo = img('thermo', EX, 470, 'bench-thermo'); thermo.setInteractive({ useHandCursor: true });
        thermoText = label(EX, 576, Lab.t('thermo') + ' 25 °C');
        dnd.target(thermo);
      }
    }
    var pipetteLiquid = this.add.graphics(); this.stage.add(pipetteLiquid);
    var drawPipette = function () {
      pipetteLiquid.clear();
      if (!items.pipette || !f.drawn || f.delivered) return;
      pipetteLiquid.fillStyle(kind === 'acid' ? 0xf9e79f : Lab.C.liquid, 1);
      var p = items.pipette;
      pipetteLiquid.fillRect(p.x - 5, p.y - 60, 10, 130);
    };
    this.events.on('update', drawPipette);
    this.stage.once('destroy', function () { self.events.off('update', drawPipette); });

    /* 濃度計 */
    var concNow = function () {
      if (kind === 'prepare') return f.mass / step.mw / (step.target.vol / 1000);
      return step.stock.conc * f.vol / step.target.vol;
    };
    var resetBench = function () {
      f = {}; warm = false;
      if (paper) { paper.destroy(); paper = null; }
      if (thermoText) thermoText.setText(Lab.t('thermo') + ' 25 °C');
      meterRead.setText(Lab.t('meterGot') + '　—'); meterMsg.setText('');
      refresh();
    };
    var measure = function () {
      var c = concNow(), tgt = step.target.conc;
      var dev = (c - tgt) / tgt;
      meterRead.setText(Lab.t('meterGot') + '　' + Lab.Check.fmt(c, 4) + ' ' + unitC);
      if (Math.abs(dev) <= 0.01) {
        f.metered = true; Lab.sfx('ok');
        meterMsg.setText(Lab.t('meterOk'));
        refresh();
        instr.setText('✔ ' + Lab.t('meterOk'));
        instr.setColor(Lab.CSS.ok);
        self.nextBtn(function () { done(Lab.Check.starsForErrors(errors)); });
        return;
      }
      var p = Math.abs(dev * 100).toFixed(1);
      var text = dev < 0 ? Lab.t('meterLow', { p: p }) : Lab.t('meterHigh', { p: p });
      meterMsg.setText(text);
      var tag = null, extra = '';
      (step.doseTraps || []).forEach(function (t) {
        if (f.mass !== undefined && Lab.Check.within(f.mass, t.value, 0.01)) { tag = t.tag; extra = Lab.L(t.msg); }
      });
      Lab.sfx('bad'); errors++;
      if (tag) self.addTag(tag);
      Lab.sticky(self, {
        text: (extra ? extra + '\n' : '') + text, tag: tag, slide: tag ? null : step.slide, showTagMsg: false,
        buttons: [{ label: Lab.t('redo'), style: 'primary', fn: resetBench }]
      });
    };

    /* 互動規則 */
    var washDialog = function () {
      var smallLabel = kind === 'acid' ? Lab.t('addSomeWater') : Lab.t('dissolveSmall');
      Lab.choiceDialog(self, {
        title: Lab.t('wash'),
        options: [
          { label: smallLabel, name: 'dlg-small', fn: function () {
            if (kind === 'prepare') {
              if (!f.transferred) return tooEarly();
              if (f.dissolved) { Lab.toast(self, Lab.t('nothingHere')); return; }
              f.dissolved = true; Lab.sfx('pour');
            } else if (kind === 'acid') {
              if (f.water) { Lab.toast(self, Lab.t('nothingHere')); return; }
              f.water = true; Lab.sfx('pour');
            } else {
              Lab.toast(self, Lab.t('tooEarly', { s: Lab.t(nextLabel()) }));
              return;
            }
            refresh();
          } },
          { label: Lab.t('fillMark'), name: 'dlg-fill', fn: function () {
            if (f.filled) { Lab.toast(self, Lab.t('nothingHere')); return; }
            if (kind === 'prepare') {
              if (!f.transferred) {
                if (step.trapFillFirst) {
                  f.filled = true; drawFlask();
                  self.time.delayedCall(250, function () { f.filled = false; drawFlask(); trap(Lab.t('overMark'), 'fillFirst'); });
                  return;
                }
                return tooEarly();
              }
              if (!f.dissolved) { trap(Lab.L(window.LAB_LEVELS.tags.fillFirst.msg), 'fillFirst'); return; }
            } else if (kind === 'dilute') {
              if (!f.delivered) return tooEarly();
            } else {
              if (!f.delivered) return tooEarly();
              if (!f.cooled) { trap(Lab.t('hotFill'), 'waterIntoAcid'); return; }
            }
            f.filled = true; Lab.sfx('pour'); refresh();
            Lab.toast(self, Lab.t('meniscus'));
          } }
        ]
      });
    };
    var invert = function () {
      if (!f.filled) return tooEarly();
      if (f.inverted) { Lab.toast(self, Lab.t('nothingHere')); return; }
      f.inverted = true; Lab.sfx('pick');
      liquid.setVisible(false);
      self.tweens.add({ targets: flask, angle: 180, duration: 300, yoyo: true, repeat: 1, onComplete: function () { flask.angle = 0; liquid.setVisible(true); refresh(); } });
    };
    var cool = function () {
      if (!f.delivered) return tooEarly();
      if (f.cooled) { Lab.toast(self, Lab.t('nothingHere')); return; }
      var obj = { t: 45 };
      self.tweens.add({ targets: obj, t: 25, duration: 1200, onUpdate: function () { thermoText.setText(Lab.t('thermo') + ' ' + Math.round(obj.t) + ' °C'); },
        onComplete: function () { f.cooled = true; warm = false; refresh(); } });
    };

    dnd.onTapTarget = function (tgt) {
      if (tgt === flask) invert();
      else if (tgt === thermo) cool();
    };
    dnd.onDrop = function (item, tgt) {
      var n = item.name, t = tgt.name;
      if (n === 'bench-wash') {
        if (t === 'bench-flask') { washDialog(); return false; }
        if (t === 'bench-stock' && kind === 'acid') { trap(Lab.t('acidSafety'), 'waterIntoAcid'); return false; }
      }
      if (n === 'bench-meter' && t === 'bench-flask') {
        if (!f.inverted) { tooEarly(); return false; }
        if (f.metered) return false;
        measure(); return false;
      }
      if (n === 'bench-reagent' && t === 'bench-balance') {
        if (f.weighed) { Lab.toast(self, Lab.t('nothingHere')); return false; }
        Lab.doseDialog(self, {
          title: Lab.t('doseTitleG'), sub: Lab.L(step.reagent), unit: 'g',
          onOk: function (v) {
            f.weighed = true; f.mass = v; Lab.sfx('pick');
            paper = self.add.image(MX, 450, 'paper'); paper.name = 'bench-paper'; self.stage.add(paper);
            var pl = self.t(MX, 400, Lab.Check.fmt(v, 4) + ' g', { size: 18, bold: true, origin: [0.5, 0.5] });
            paper.once('destroy', function () { pl.destroy(); });
            dnd.item(paper);
            refresh();
          }
        });
        return false;
      }
      if (n === 'bench-paper') {
        if (t === 'bench-flask') {
          f.transferred = true; Lab.sfx('pour');
          dnd.items.splice(dnd.items.indexOf(item), 1); self.focus.remove(item);
          item.destroy(); paper = null; refresh();
          return true;
        }
        if (t === 'bench-cylinder') { trap(Lab.t('cylinderTrap'), 'solventAsSolution'); return false; }
      }
      if (n === 'bench-pipette') {
        if (t === 'bench-stock') {
          if (f.drawn) { Lab.toast(self, Lab.t('nothingHere')); return false; }
          Lab.doseDialog(self, {
            title: Lab.t('doseTitleMl'), sub: Lab.L(step.stock), unit: 'mL', max: step.pipette,
            maxMsg: Lab.t('pipette', { v: step.pipette }) + ' ≤ ' + step.pipette + ' mL',
            onOk: function (v) { f.drawn = true; f.vol = v; Lab.sfx('pick'); refresh(); }
          });
          return false;
        }
        if (t === 'bench-flask') {
          if (!f.drawn) { tooEarly(); return false; }
          if (f.delivered) { Lab.toast(self, Lab.t('nothingHere')); return false; }
          if (kind === 'acid' && !f.water) { trap(Lab.t('emptyFlaskAcid'), 'waterIntoAcid'); return false; }
          f.delivered = true; Lab.sfx('pour');
          if (kind === 'acid') { warm = true; thermoText.setText(Lab.t('thermo') + ' 45 °C'); }
          refresh();
          return false;
        }
        if (t === 'bench-cylinder' && f.drawn) {
          var w = step.distractorCylinder;
          trap(Lab.t('addWaterTrap', { a: Lab.Check.fmt(f.vol, 3), w: w.toFixed(1), t: (f.vol + w).toFixed(1) }) + '\n' +
            Lab.t('meterGot') + ' ' + Lab.Check.fmt(step.stock.conc * f.vol / (f.vol + w), 3) + ' M', 'solventAsSolution');
          return false;
        }
      }
      Lab.toast(self, Lab.t('nothingHere'));
      return false;
    };
    this.hintFn = function () { Lab.toast(self, Lab.t('tooEarly', { s: Lab.t(nextLabel() || 'stepMeter') }).replace(/^[^：:]*[：:]\s*/, ''), { ms: 3000 }); };
    refresh();
  };
})();
