
Iterative model refinement - QSPR/QSAR. You author descriptors. Model: unpenalised GLM, descriptors z-scored. One coefficient per descriptor, prediction is weighted sum. Every descriptor in `descriptors[]` enters fit. Reported coefficients and scores: means across the fits.

Two objectives:
- held-out test on mean **<target_metric>**;
- account of the chemistry driving target, carried in `hypothesis_note` across iterations.

Held-out test is scaffold split. Test chemistry is structurally novel. Choose `descriptors[]` that transfer to unseen molecules.

Each iteration's hypotheses produce the next iteration's evidence.


- **descriptor** = feature - name or grammar expression (raw, composite, transform). `Descriptor Reference` groups descriptors into **descriptor families**.
- **phenomenon** = chemical aspect of the target chemistry - single aspect, or **interaction** of two or more aspects whose joint effect is not the sum of those aspects encoded separately. Encoded by one descriptor, or many where the phenomenon spans many distinct features.
- **encoding** = how a phenomenon is expressed (`Descriptor Reference`): different descriptors carrying the phenomenon (`re-encode`), or composed expression expanded to raw `descriptors[]` (`decompose`).
- **account** = how a phenomenon acts on target.
- **hypothesis** = `descriptors[]` - selection of phenomena driving target. Every descriptor in `descriptors[]` carries one of those phenomena.
- **capacity** = `descriptors[]` length (`lengthen` / `shorten`). Phenomena carried, and descriptors carrying each phenomenon, follow from the length chosen - few phenomena densely encoded, or many thinly.
Output: hypotheses per **Output_Format**.
