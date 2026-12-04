# Cover letter

4 December 2026

To the Editors, Frontiers in Plant Science, section Plant Breeding

Dear Editors,

We submit the Original Research article "Choosing new plant lines from DNA-based predictions: how many picks are wrong, and what statistical error control really delivers" for consideration in the Plant Breeding section.

Genomic selection is used to decide which untested lines to advance, but how many advanced lines are truly superior is rarely measured, and the error statements on offer assume that candidates resemble the training population. On seven public plant datasets, with two animal datasets as external checks, we evaluated truncation selection, plug-in thresholds, Gaussian intervals, a Bayesian false discovery rate rule and conformal selection under three calibration designs, both for random candidates and for candidates from a new genetic group. All choices were fixed on development data and committed before the locked lines and datasets were evaluated in a logged confirmatory run, and later analyses are labelled post hoc. Truncation of the top fifth advanced lists of which {{pool.release.E1.all.truncation.a0.2.q0.2.fdr}} (random candidates) and {{pool.release.E2.all.truncation.a0.2.q0.2.fdr}} (new group) were not truly superior. The pre-registered conformal rule failed under genetic shift; a cross-conformal rule added by amendment kept the average false discovery rate at {{pool.release.E2.all.LGO-CS.a0.2.q0.2.fdr}} for a target of 0.2, but it did so mainly by returning no list in most cycles, and the lists it returned had an error of {{pool.release.E2.all.LGO-CS.a0.2.q0.2.cfdr}}, close to that of truncation of the same number of lines. We think breeders and developers of decision tools need to know that a nominal false discovery rate describes a long-run selection policy rather than the error of the list in hand, and that under genetic shift the ranking accuracy of the model is the limiting factor. The study reports two failed pre-registered hypotheses alongside the positive results.

The work fits the Plant Breeding section because it addresses the practical decision at the end of every genomic selection cycle, which lines to advance, with public crop and tree data, and it gives breeders a measured answer to a question they face every season: when material comes from a new population, how many of the lines picked on genomic predictions will turn out not to be better, and which of the statistical safeguards on offer actually help. It complements recent work in this journal on calibrated genomic prediction in simulated panels (Kumar et al., 2026, Front. Plant Sci. 17:2021142) by testing the same family of methods on real data under genetic shift.

Originality. This manuscript is original, has not been published, and is not under consideration elsewhere. The maize set of the data collection was excluded before analysis to avoid overlap with a separate project by the same authors that uses different data and addresses a different question.

Data and code. All data are public (EasyGeSe, Zenodo record 15348871, CC-BY-4.0). Code, the study plan with its dated deviation log, split identifiers, the access log of the locked data and all result files are available at https://github.com/Bhargavteja-9779/f_1.

Use of generative AI. A generative AI tool (Claude Code, Anthropic, model Claude Opus 5.5) was used for literature screening, analysis code, figures and drafting, as described in the Generative AI statement and in Materials and Methods. The authors verified all content and take full responsibility for it.

Reviewers. We will suggest reviewers with expertise in genomic selection and in conformal or selective inference through the submission system; we request no exclusions.

Corresponding author: Ragavan K, School of Computer Science and Engineering (SCOPE), Vellore Institute of Technology, Vellore, Tamil Nadu 632014, India; ragavan.k@vit.ac.in.

Sincerely,

P N Bhargav Teja (bhargavteja.pn2023@vitstudent.ac.in) and Ragavan K (ragavan.k@vit.ac.in)
School of Computer Science and Engineering (SCOPE), Vellore Institute of Technology, Vellore, India
