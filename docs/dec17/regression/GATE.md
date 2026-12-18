# SOURCE GATE (permanent, Dec 17 21:43-21:44 CST)
Never fix what source says isn't broken. Source is gate each time.
1. SOURCE-ERROR: guide joints vs source FK (J_Root _root + _hipsLocal
   hierarchy) median error >0.05 m = FAIL, not shown.
2. FACING: start facing both bodies >15° from source face0 = FAIL.
   Facing-each-other preserved where source says so; facing-away only
   where source faces away.
3. REGRESSION: any change worsening joint error or facing vs previous
   shown formulation = FAIL, revert. No blanket transforms.
4. ORBIT: orbit/path vs source (prior gate) remains.
All prior quality-gate checks remain in force.
