# Cover letter

5 December 2026

To the Editors, Frontiers in Plant Science, section Plant Breeding

Dear Editors,

We submit the Original Research article "Choosing new plant lines from DNA-based predictions: how often the picks are wrong, and whether testing a few lines first helps" for consideration in the Plant Breeding section.

At the end of every genomic selection cycle a breeder decides which untested lines to advance. How many of the advanced lines are truly above the selection threshold is rarely measured, and the error statements on offer assume that candidates resemble the training population. On seven public plant datasets, with pig and oyster as external checks, we measured this error for truncation, Bayesian and conformal selection, both for random candidates and for candidates from a new genetic group, in a plan fixed on development data before a logged evaluation of locked data. For a new group, truncation's false discovery rate was {{pool.release.E2.all.truncation.a0.2.q0.2.fdr}}, close to that of random selection. Rules that control the false discovery rate met the 0.2 target mainly by advancing nothing, and the lists they did return had an error of {{pool.release.E2.all.LGO-CS.a0.2.q0.2.cfdr}}.

We then asked what would help. A model-based ceiling showed that the missing information is mainly how promising the new group is. Phenotyping a small pilot of the group and using it in cross-conformal selection raised power at a similar average error on the development data, in a post hoc evaluation on the locked data (pilot-matched conformal selection: power gain {{e15p.PM-LGO.a0.2.m10.d_power}}, Holm-adjusted P {{r3p.PM-LGO.a0.2.m10.p_holm}}) and in a simulation with known truth; on development data most of this gain came from adding the pilot to the training set. We report the limits as plainly as the gains: the pre-specified test of the adaptive rule failed, control was approximate at the stricter level, and pilots apply only to large groups.

The work fits the Plant Breeding section because it gives breeders a measured answer to a practical question: when material comes from a new population, how many lines picked on genomic predictions will turn out not to be better, and which safeguards actually help. It complements recent work in this journal on calibrated genomic prediction in simulated panels (Kumar et al., 2026, Front. Plant Sci. 17:2021142) by testing related methods on real data under genetic shift.

This manuscript is original, has not been published and is not under consideration elsewhere. All data are public (EasyGeSe, Zenodo record 15348871, CC-BY-4.0). The code, the study plan with its dated amendment and deviation log, the split identifiers, the log of every access to the locked data and all result files are available at https://github.com/Bhargavteja-9779/f_1. A generative AI tool (Claude Code, Anthropic; model Claude Opus 5.5) was used as described in the Generative AI statement; the authors checked all content and take full responsibility for it. We will suggest reviewers with expertise in genomic selection and in conformal inference through the submission system, and we request no exclusions. Both authors approve the submission.

Sincerely,

Ragavan K (corresponding author)
School of Computer Science and Engineering (SCOPE), Vellore Institute of Technology, Vellore, Tamil Nadu 632014, India
ragavan.k@vit.ac.in

P N Bhargav Teja
School of Computer Science and Engineering (SCOPE), Vellore Institute of Technology, Vellore, Tamil Nadu 632014, India
bhargavteja.pn2023@vitstudent.ac.in
