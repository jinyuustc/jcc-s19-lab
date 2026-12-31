"""Patch only the pinned engine. Apply Frontman to the first transformation."""
def apply(root):
    def edit(path, old, new):
        file=root/'src'/path
        s=file.read_text()
        if s.count(old)!=1: raise ValueError(path)
        file.write_text(s.replace(old,new))
    edit('unit.rs','    pub growth: i32,','    pub growth: i32,\n    pub frontman_after: i32,')
    edit('unit.rs','                growth,','                growth,\n                frontman_after: after - mix,')
    edit('combat/spells.rs','                u.max += extra;\n                u.hp += extra;\n                heal = 0','''                // Elise's first transformation gains the post-cast Frontman bonus.
                let extra = if key == 0 {
                    extra + mul_div(extra, u.frontman_after, 100)
                } else { extra };
                u.max += extra;
                u.hp += extra;
                heal = 0''')
    edit('combat.rs','true, model, inputs, Some(Ledger::default())','true, model, inputs, Some(Ledger { maxima: Some(vec![]), ..Default::default() })')
    edit('evaluate.rs','&log.casts, hits),','&log.casts, hits, &log.maxima),')
    edit('study/timed.rs','Gear::Visage | Gear::Morello','Gear::Bloodthirster | Gear::Stoneplate | Gear::Visage | Gear::Morello')
