# Reproduction guide

## Manuscript

`Manuscript.tex` is the complete standalone LaTeX source of the PDF. The bibliography is expanded into the LaTeX file and the bibliographic data are independently supplied in `References.bib`. Compile with a Unicode LaTeX engine, for example `tectonic Manuscript.tex` or a recent XeLaTeX installation. The two source editions are designed to show the same mathematical text. Pandoc can regenerate the LaTeX edition from `Manuscript.md` using Markdown with `tex_math_single_backslash`, standalone LaTeX output, numbered sections, and the supplied bibliography.

## Finite checks

From the archive's root directory use Python with assertions enabled. The atlas LP diagnostic and some graph examples require NetworkX and Z3 (`requirements.txt`). The small Boolean-lattice, rank-two, fractional-terminal, and arithmetic table checks use the standard library. Output counts refer only to the exact finite domains in the manuscripts and supplement.

| Command under `Computational_Certificates/` | Mathematical check |
|---|---|
| `python -B interface_profiles.py` | Boolean-lattice deletion profiles through width three, and all unordered pairs. |
| `python -B matching_profiles.py` | Near-tight auxiliary matching profiles. |
| `python -B half_integral_terminal.py` | Small half-integral terminal support patterns. |
| `python -B rank_two_supports.py` | All six-label supports, the five rank-two classes, and four fractional witnesses of value at least three. |
| `python -B boundary_examples.py` | Physical wheel and Clebsch obstructions, and the parity gadget for cuts. |
| `python -B unique_primal_examples.py` | Exact arithmetic, face incidences, and small path formula regressions for the large succinct constructions. |
| `python -B actual_budget_examples.py --corpus` | Exact small negative witnesses and the edited-clique diagnostic. |
| `python -B atlas_diagnostic.py --units --extension` | Atlas graph search through seven vertices, using rational LP objectives. |
| `python -B Clique_Systems/source/gap_one_core.py --independent` | 110 canonical four-clique systems with direct and independent enumerations. |
| `python -B Clique_Systems/source/gap_two_core.py --independent` | Four- and six-clique core extension classifications. This is a longer check. |
| `python -B Clique_Systems/source/fixed_instances.py` | Exact fixed graph witnesses including the finite torus. |
| `python -B Clique_Systems/source/verify_combined_cone.py` | The 70-vertex cone and the strict violation of the auxiliary combined inequality. |
| `python -B Clique_Systems/source/wke_certificates.py` | The 11,532 padded link witnesses. |
| `python -B Three_Page_Systems/source/verify_enumeration.py` | Four closing-edge shapes and independent exact cover/packing checks. |
| `python -B Finite_Augmentation/check.py` | Verification of stored augmentation core and tree rows. These rows alone do not prove the entire low-packing induction. |
| `python -B Block_Extension/check.py` | Finite instances accompanying the block extension method. |
| `python -B Packing_Roots/source/check_components.py --shape two --independent` | Exact two-root state domain, packing rejection, and cover comparison. |
| `python -B Packing_Roots/source/independent_two.py` | Independent two-root search and canonical accepted-key digest. |
| `python -B Packing_Roots/source/check_components.py --shape cycle` | Three-root cyclic state domain. |
| `python -B Packing_Roots/source/check_components.py --shape path` | Three-root path state domain. |
| `python -B Packing_Roots/source/check_components.py --shape hub --symmetry` | Symmetry-reduced three-root hub state domain. |
| `python -B Packing_Roots/source/check_components.py --shape path --symmetry --star-port` | Distinguished port requests in three-root paths. |
| `python -B Packing_Roots/source/check_extension_profiles.py` | Tight triple face grouping and special port witness checks. |
| `python -B ramsey_cone.py` | Exact independence and matching on the 105-vertex circulant underlying the Ramsey cone. |

An exact search eliminates only what its domain definition includes. In particular the atlas and edited-clique runs have no global completeness implication, and compressed large graphs are certified by structured witnesses rather than enumerating billions of displayed edges. The independent finite-domain proofs and largest admissible orders are specified in the accompanying chapters. From the archive root, `python -B Reproducibility/verify_integrity.py` checks the inventory and SHA-256 digests in `Archive_Manifest.json`.
