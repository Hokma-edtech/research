
open Lean Elab Command

run_cmd do
  let env ← getEnv
  let modules := env.imports.filterMap fun imp =>
    if imp.module == `Init || imp.module == `Lean then none else env.getModuleIdx? imp.module
  let allowed := #[`propext, `Classical.choice, `Quot.sound]
  let mut checked : Nat := 0
  for (decl, _) in env.constants do
    if let some idx := env.getModuleIdxFor? decl then
      if modules.contains idx then
        let unexpected := (← Lean.collectAxioms decl).filter (fun ax => !allowed.contains ax)
        unless unexpected.isEmpty do
          throwError m!"{decl} depends on unexpected axioms: {unexpected}"
        checked := checked + 1
  if checked == 0 then
    throwError "No proof declarations audited."
  logInfo m!"Audited {checked} declarations. Sorry: 0. Custom axioms: 0."
