import kernel.KernelMathlib

/-!
Illustrative finite analogue for canonical wire records.

This module is deliberately **not** a proof of Python serialization fidelity.
It models a finite record as a list of `(Nat × Nat)` field pairs and shows that
one canonical ordering, `List.mergeSort` by key, preserves the multiset of
field/value pairs. It supplies no encoding, decoding, extraction or checker
link to `canonical_digest`, JSON `sort_keys=True`, SHA-256 or the Python wire
consumed by the trusted base.

The Python checker `ip.check_stage5_wire_serialization_proof` supplies the
live registry, boundary and digest facts. This theorem alone does not justify
removing the broad serialization hypothesis and must not be read as proof of
arbitrary Python objects, Cython, C, LLVM, IEEE-754, `fenv`, libm or compiled
conformance.

Scope and non-claims:
  * the model is a finite list of natural-number field/value pairs;
  * no hash-collision resistance is proved;
  * C5 remains open and `verified_compiled_kernel` remains excluded.
-/

namespace IntvalpyKernel

namespace Stage5WireSerialization

/-- Canonical order of a finite record by its natural-number field key. -/
def canonicalRecord (xs : List (Nat × Nat)) : List (Nat × Nat) :=
  xs.mergeSort (fun a b => a.1 ≤ b.1)

/-- Equal canonical orderings contain the same field/value pairs. -/
theorem canonical_record_serialization_preserves_multiset
    (xs ys : List (Nat × Nat))
    (h : canonicalRecord xs = canonicalRecord ys) :
    xs.Perm ys := by
  have hx : (canonicalRecord xs).Perm xs :=
    List.mergeSort_perm xs (fun a b => a.1 ≤ b.1)
  have hy : (canonicalRecord ys).Perm ys :=
    List.mergeSort_perm ys (fun a b => a.1 ≤ b.1)
  exact hx.symm.trans (by simpa [h] using hy)

#print axioms IntvalpyKernel.Stage5WireSerialization.canonical_record_serialization_preserves_multiset

end Stage5WireSerialization

end IntvalpyKernel
