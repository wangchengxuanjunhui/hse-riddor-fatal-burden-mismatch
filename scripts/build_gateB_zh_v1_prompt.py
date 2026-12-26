# -*- coding: utf-8 -*-
"""Build the Gate B adversarial review prompts (3 vendors, 3 roles) for the
Chinese submission manuscript v1 of round-015 candidate 1
(UK HSE RIDDOR fatal vs non-fatal burden mismatch across industries and
accident mechanisms, 2014/15-2024/25).
Target journal: 安全与环境工程 (Safety and Environmental Engineering)."""
import os

STAGE3 = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-HSE机制致死"
MS = os.path.join(STAGE3, "Manuscript_zh_v1_安全与环境工程.md")
OUT_DIR = STAGE3

COMMON = """You are a peer reviewer conducting a Gate B adversarial review for 安全与环境工程 \
(Safety and Environmental Engineering; Chinese core journal: 北大中文核心 2023, CSCD 2025-2026 expanded edition, \
中国科技核心 CSTPCD 2025, RCCSE A, 中国科协安全科学领域高质量科技期刊 T1; no JCR/中科院 quartile because it is a \
Chinese-language journal; scope covers safety science fundamentals, safety management, safety engineering, \
occupational health engineering, disaster prevention, environmental protection and monitoring; publishes domestic \
and international safety and environmental research, no geographic restriction). The manuscript below is the Chinese \
submission manuscript v1 prepared for 安全与环境工程 under its Guide for Authors: single-column Word, Chinese abstract \
250-300 Chinese characters with 【目的】【方法】【结果】【结论】, English abstract corresponding to the Chinese abstract, \
4-7 keywords, GB/T 7714-2025 numbered references in order of first appearance (first 3 authors then 等/et al.), 15+ \
references with >30% from the last 5 years and >30% English, anonymous review (no author info in body), max 6 authors. \
Be concrete, terse, and evidence-grounded; do not invent literature or numbers. Respond in English; quote short Chinese \
phrases from the manuscript where useful.

STUDY SUMMARY: A descriptive ecological analysis of reported fatal vs non-fatal occupational injuries in Great Britain \
across 14 SIC 2007 sections and 16 accident mechanisms, 2014/15-2024/25 (11 years; 2025/26p provisional excluded from \
main analysis). Data: UK HSE RIDDOR published aggregate tables RIDKIND (Table 1 fatal, includes employees and \
self-employed; Table 2 non-fatal, employees only, >7 days absence and specified injuries; 2014/15-2025/26, published \
2026-11-19) and RIDIND (fatal and non-fatal incidence rates per 100,000 workers) plus Eurostat LFS self-reported \
work-related accident share hsw_ac1 (2007/2013/2020, UK and EU27). Main measures: reported fatal share FS = F/(F+N) \
with Wilson 95% CI; share of fatal and share of non-fatal, mismatch difference in percentage points (pp); Burden \
Mismatch Index BMI = 0.5 * sum |pF - pN|; Spearman rank correlation between the two shares; employee-only numerator \
sensitivity; inclusion of 2025/26p sensitivity; exclusion of pandemic years 2020/21 and 2021/22 sensitivity; \
shift-share decomposition of the fatal count change 2014/15->2024/25 using F = sum N_i*r_i with r_i = F_i/N_i into \
non-fatal count effect, lethality-ratio effect and interaction; cross-cell minimum-count rule (a section x mechanism \
cell is shown only if fatal >= 10 and non-fatal >= 1,000 over 11 years, otherwise suppressed and merged into Other \
mechanisms within its section). Main results (11 years, 2014/15-2024/25): fatal 1,497 (employees 1,015, self-employed \
482), non-fatal 720,618, reported fatal share 0.207% (95% CI 0.197-0.218, ~1 death per 482.4 reported injuries), \
employee-only 0.141%. Mechanism BMI 64.92 pp, industry BMI 47.16 pp; Spearman between fatal and non-fatal shares \
-0.065 (mechanism) and 0.163 (industry). Highest mechanism fatal share: drowning/asphyxiation 29.496% (41/139, 95% CI \
22.55-37.55), explosion 5.976%, trapped/crushing 5.614%, electricity 2.692%; largest mechanism fatal counts: falls from \
height 404 (26.99% of fatal, fatal share 0.703%, only 7th), vehicles 270 (18.04%), struck by object 215 (14.36%); \
lowest fatal shares: handling/lifting 0.005%, slips/trips 0.01%, violence 0.024%. Largest positive mismatch diffs: \
falls from height +19.08 pp, vehicles +15.85 pp, trapped +9.93 pp; largest negative: slips/trips -28.29 pp, handling \
-19.28 pp, other kind -8.39 pp. Industry highest fatal share: agriculture 3.275% (292/8,916), mining 1.237%, \
construction 0.876% (424/48,396); construction 28.32% of fatal vs 6.66% of non-fatal (+21.66 pp), agriculture 19.51% \
vs 1.20% (+18.31 pp), human health/social work 0.87% vs 18.32% (-17.45 pp). Annual: fatal 142 (2014/15) -> 128 \
(2024/25) (-9.9%), non-fatal 75,919 -> 59,931 (-21.1%), fatal share 0.1867% -> 0.2131%; 2020/21 fatal share peak \
0.2822%. Shift-share industry level: ΔF = -14 = -33.24 (count effect) + 29.23 (lethality-ratio effect) - 9.99 \
(interaction); mechanism level: -26.02 + 20.40 - 8.37. Sensitivity: employee-only BMI 62.48/37.80; incl. 2025/26p \
fatal 1,623, non-fatal 778,916, fatal share 0.208%, BMI 64.87/46.53; excl. pandemic years 1,229 fatal, 606,908 \
non-fatal, 0.202%, BMI 64.62/47.23. RIDIND same-source check: 2014/15 fatal rate 0.46/100k, non-fatal 292.0/100k; \
2024/25 0.38 and 211.0; counts exactly match RIDKIND; Spearman industry fatal share vs RIDIND fatal rate 0.829 and \
0.88; RIDIND fatal vs non-fatal rate Spearman 0.569/0.636. LFS: UK self-reported 3.2% (2007, 2013), 2020 missing; \
EU27 3.2/2.8/2.3%; RIDDOR non-fatal reporting rate 0.292%/0.185%/0.211% (2014/15, 2020/21, 2024/25), ratio 0.066-0.092 \
(~7-9% of LFS self-report). Cross-cell: 224 cells; fatal 0 in 80, 1-4 in 86, 5-9 in 21, >=10 in 37; non-fatal <100 \
in 62, 100-999 in 73, >=1000 in 89; 21 cells reportable, covering 50.3% of fatal and 17.81% of non-fatal; 7 sections \
have at least 1 reportable cell. Largest reportable cross-cell fatal shares: construction falls 2.286% (216/9,447), \
construction vehicles 3.774% (40/1,020), agriculture falls 3.758% (41/1,050). All analysis deterministic Python 3.14, \
no sampling or random seed; analysis plan pre-locked in stage 2 directory.

MANUSCRIPT METADATA: 272 lines, 20,962 non-space characters (6,781 Chinese characters), title 47 Chinese characters, \
Chinese abstract 262 Chinese characters (four elements), English abstract ~470 words, 6 keywords (first: 安全工程), \
3 main tables (Table 1 16 mechanisms, Table 2 14 sections, Table 3 shift-share two levels) and 3 main figures \
(Figure 1 mechanism fatal share log scale with Wilson CI + mismatch diff; Figure 2 log-log shares scatter vs equality \
line; Figure 3 annual counts/fatal share/shift-share), 22 references with 3 journal self-citations ([18] 李悦等 2021, \
[19] 晋良海等 2024, [20] 钟化雨等 2024), 14/22 from 2021+, 19/22 English. Single author, School of Safety Engineering, \
China University of Mining and Technology (author page separate, not in manuscript body). NOT YET DONE in v1 and \
planned as immediate next steps: a declarations section (ethics, data/code availability, competing interests, funding, \
AI-use disclosure) is not yet in the manuscript body; supplementary Tables S1 (annual totals), S2 (224 cross-cells), \
S4 (full sensitivity results) are referenced but not yet written (S3 STROBE checklist exists); public repository not \
yet created; manuscript not yet typeset to Word/PDF for this candidate; Gate A (page-by-page visual check) and Gate C \
(mechanical check) not yet run for this candidate. Gate evidence so far: Numbers_traceability.md with 99 assertions \
PASS 0 FAIL; STROBE checklist (S3) 34 subitems: 29 applicable, 28 Reported (96.55%), 1 Partial (13c no flow diagram), \
5 N/A; writing_check pass (0 quotes/dashes/semicolons); gate_text FAIL 0 / WARN 0; writing-gate PASS (AI rate 51.5 \
low, 2 defensive hits non-blocking); paper_quality_gate 92/100 FAIL, the single FAIL being this Gate B review report \
not yet generated; innovation self-assessment 34/40; figures verified 600 dpi PNG + TIFF and captions match source \
CSV and manuscript; reference_verify 15/16 English refs VERIFIED (1 CHECK was a test string issue, final refs use \
full accented names). Journal editor reply 2026-12-26: 600 dpi TIFF/PNG accepted at submission, vector graphics \
(PDF/EPS) needed only after acceptance; no review fee; publication fee about 5000-6000 RMB if accepted, invoice by \
email after acceptance.

INSTRUCTIONS:
1. Answer the FOUR gate questions explicitly, each in 2-4 sentences:
   1. Contribution in one sentence: is it supported by the evidence actually shown?
   2. How much stronger is it than the simplest reasonable benchmark (e.g., a plain table of fatal counts and shares \
from RIDKIND Table 1 and Table 2, the HSE published statistics pages, or sorting mechanisms/industries by fatal \
counts or rates), and does the main analysis contain the appropriate comparison?
   3. Do the conclusions exceed what the evidence supports (especially any causal, policy, "first", "prevention \
priority", ranking, or trend claim)?
   4. Would 安全与环境工程 send it for review / accept its scope, and what would reviewers demand? Consider that \
this is a UK-based ecological analysis of HSE published aggregate tables in a Chinese safety journal, with no China \
data and three journal self-citations.
2. List problems as P0 (must fix before submission; fatal to credibility or journal acceptance), P1 (should fix; \
material weakness), P2 (optional improvement), each item tight and concrete. If there is no P0, say so explicitly.
3. Check the manuscript against its own reported evidence: abstract numbers vs text vs Tables 1-3; denominators and \
sums (16 mechanisms sum to 1,497 and 720,618; 14 sections sum to 1,497 and 720,618); Wilson CI arithmetic; \
fatal share ordering (drowning 29.496% highest, handling 0.005% lowest); the claim that falls 0.703% ranks 7th; \
Spearman values; shift-share signs and whether negative count/ratio effects are possible (N declined while r rose); \
employee-only sensitivity; 2025/26p Z-row handling; RIDIND rate units and denominators; LFS ratio arithmetic; \
cross-cell threshold counts and coverage; references numbering and self-citation placement; whether missing \
declarations and supplementary tables S1/S2/S4 matter for submission.
4. Do NOT invent literature or numbers. Quote short Chinese phrases where useful.
5. Finally give: Verdict = Accept / Minor revision / Major revision / Reject (before submission), and the top 3 \
concrete fixes (or state that no further mandatory fix is needed).

Keep the whole answer under 1400 words. Required structure:
## Answers to four gate questions
## Problems (P0 / P1 / P2)
## Verdict
## Top 3 fixes

--- MANUSCRIPT (Chinese submission manuscript v1, 安全与环境工程) ---
"""

ROLE_HEAD = {
    "deepseek": """ROLE ASSIGNMENT: You are the ADVERSARIAL reviewer. Your primary job is to attack the manuscript: \
try to refute its main claim, question the data and definitions, identify fatal flaws and overclaims, and test whether \
it deserves publication in 安全与环境工程. Be skeptical but fair; every objection must cite the manuscript text or \
numbers.\n\n""",
    "zhipu": """ROLE ASSIGNMENT: You are the VERIFICATION reviewer. Your primary job is to audit internal coherence: \
check abstract numbers against text and Tables 1-3, sums and arithmetic of fatal shares, Wilson CIs, BMI, Spearman \
correlations and shift-share decomposition, sensitivity numbers, RIDIND and LFS arithmetic, sample/count consistency, \
reference numbering and self-citations, and whether the journal's requirements (abstract, keywords, references) are \
met. Report any mismatch you can verify from the text; do not invent numbers.\n\n""",
    "kimi": """ROLE ASSIGNMENT: You are an INDEPENDENT third-vendor reviewer. Give a fresh, balanced assessment of \
the study's contribution, validity, and fit to 安全与环境工程, focusing on whether the burden-mismatch measurement \
and shift-share decomposition are a genuine, non-trivial addition over HSE published tables, and whether the study \
meets the journal's scope and quality expectations.\n\n""",
}


def build():
    ms = open(MS, encoding="utf-8").read()
    for role, head in ROLE_HEAD.items():
        prompt = head + COMMON + ms
        out = os.path.join(OUT_DIR, "gateB_zh_v1_prompt_%s.txt" % role)
        open(out, "w", encoding="utf-8").write(prompt)
        print(role, "prompt chars", len(prompt), "->", out)
    print("manuscript chars", len(ms))


if __name__ == "__main__":
    build()
