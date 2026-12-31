"""S19 CN skill values and provisional Renata timing, four ticks per second."""
def apply(root):
    def edit(name, old, new):
        path = root / 'src' / name
        source = path.read_text()
        if source.count(old) != 1:
            raise ValueError(f'Unexpected source in {name}')
        path.write_text(source.replace(old, new))

    edit('study/calibrated.rs', '[550, 825, 1160, 1975]', '[470, 675, 1035, 1975]')
    edit('combat/channels.rs', 'accent([20, 30, 45, 75])', 'accent([18, 27, 40, 75])')
    edit('combat/spells.rs', 'u.mana = std::mem::take(&mut u.overflow);', '''
        let notes = self.model == Model::Calibrated && key == 28;
        u.mana = if notes { 0 } else { std::mem::take(&mut u.overflow) };'''.strip())
    anchor = 'u.action_lock = t + s.action_lock;'
    edit('combat/spells.rs', anchor, anchor + '''
        if notes {
            // Estimated from the first visible mana after cast.
            u.lock = t + 6;
            u.action_lock = u.lock;
            u.charge = -u.tempo;
        }''')
    anchor = 'if self.regen != 0 && !(self.cadence() && self.stats().role == Caster) {'
    edit('unit.rs', anchor, '''if model == Model::Calibrated && self.key == 28 {
            if self.lock > 0 && t == self.lock {
                self.mana += std::mem::take(&mut self.overflow);
            }
            if t > self.lock && (t - self.lock) % 2 == 0 && self.mana < self.cap {
                self.gain(self.regen * 50, t);
            }
        } else ''' + anchor)
    edit('unit.rs', 'self.gain(self.regen * 50, t);', '''self.gain(self.regen * 50, t);
                if self.mana == self.cap {
                    self.action_lock = self.action_lock.max(t + 1);
                }''')
    # poison_notes uses a two-stack budget and halves it for secondary targets.
    edit('study/calibrated.rs', '31 => Amount::points(self.ranked([470', '''28 if !self.four_star => Amount::points(self.ranked([350, 520, 1200, 1970])).ratio(p, 100),
            31 => Amount::points(self.ranked([470''')
    # Include passive and item effects without changing damage resolution.
    edit('combat/hits.rs', '''if h.trigger != Trigger::Effect {
                log.contacts.push(contact);
            }''', 'log.contacts.push(contact);')
    edit('combat/hits.rs', 'launched: h.launch,', '''launched: if h.trigger == Trigger::Effect && h.launch == 0 { t } else { h.launch },''')
