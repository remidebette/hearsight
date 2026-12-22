import Lean
import MusicSpec

/-!
# statements: what the spec states and what it rests on, for scripts/spec_test.py

    lake env lean Statements.lean

Prints one tab-separated line for every theorem and every definition written in the MusicSpec
modules, in the order of the files:

  theorem  name  axioms  statement
  def      name  axioms  type  a hash of its body
  type     name  axioms  its constructors, each with its type

A proof is checked by `lake build`, but only against the statement it is given: weakening a
statement, or a definition the statement uses, leaves the build green. scripts/spec_test.py
compares these lines with the committed spec/lean/statements.tsv, so such a change shows, and it
refuses any axiom other than Lean's standard three (`sorryAx` is a missing proof, which the build
only warns about; `native_decide` adds an axiom named after the theorem, and trusts the compiler in
place of the kernel).

A definition's body is given as a hash: enough to see that it changed. The text printed is Lean's
own, so a new Lean version may print a statement differently; that shows as a difference to accept.
-/

open Lean Meta

/-- A declaration on one line. -/
def oneLine (e : Expr) : MetaM String := do
  return ((← ppExpr e).pretty (width := 1000000)).replace "\n" " "

/-- Made by Lean for a type or by `deriving`, not written in a file: left out of the list. -/
def generated (env : Environment) (name : Name) : Bool :=
  isAuxRecursor env name || isNoConfusion env name || env.isProjectionFn name ||
  match name with
  | .str _ s => ["casesOn", "recOn", "noConfusion", "ctorElim", "elim", "repr"].contains s ||
      s.startsWith "instDecidableEq" || s.startsWith "instRepr"
  | _ => false

#eval show MetaM Unit from do
  let env ← getEnv
  let mut rows : Array (Nat × Nat × String) := #[]
  -- module by module (Lean 4.37's table of imported constants has no list)
  for idx in [0:env.header.moduleNames.size] do
    unless env.header.moduleNames[idx]!.getRoot == `MusicSpec do continue
    let data := env.header.moduleData[idx]!
    for name in data.constNames, info in data.constants do
      -- written in a file (not generated for a structure, a match or an instance)
      let some ranges ← findDeclarationRanges? name | continue
      if name.isInternal || generated env name then continue
      let axioms := ", ".intercalate ((← collectAxioms name).qsort Name.lt |>.toList.map toString)
      let line := ranges.range.pos.line
      match info with
      | .thmInfo t => rows := rows.push (idx, line, s!"theorem\t{name}\t{axioms}\t{← oneLine t.type}")
      | .defnInfo d =>
        rows := rows.push (idx, line, s!"def\t{name}\t{axioms}\t{← oneLine d.type}\t{hash (← oneLine d.value)}")
      | .inductInfo i =>
        let ctors ← i.ctors.mapM fun c => do return s!"{c} : {← oneLine (← getConstInfo c).type}"
        rows := rows.push (idx, line, s!"type\t{name}\t{axioms}\t{" | ".intercalate ctors}")
      | _ => pure ()
  for (_, _, row) in rows.qsort (fun a b => a.1 < b.1 || (a.1 == b.1 && a.2.1 < b.2.1)) do
    IO.println row
