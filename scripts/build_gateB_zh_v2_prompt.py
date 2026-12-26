# -*- coding: utf-8 -*-
"""Build the Gate B RE-REVIEW prompts (3 vendors, 3 roles) for the Chinese
submission manuscript v2 of round-015 candidate 1 (UK HSE RIDDOR fatal vs
non-fatal burden mismatch across industries and accident mechanisms,
2014/15-2024/25). Target journal: 安全与环境工程.
v2 answers v1 Gate B P0 (3 items), P1 (9 items) and P2 (3 items). Re-review
must independently verify whether P0 is cleared, with at least one vendor new
relative to the v1 panel (DeepSeek, Zhipu GLM, Kimi). Qwen is the new vendor."""
import hashlib
import os

STAGE3 = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-HSE机制致死"
SRC = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round015_hse_mech"
MS = os.path.join(STAGE3, "Manuscript_zh_v2_安全与环境工程.md")
V1_PROMPT = os.path.join(STAGE3, "gateB_zh_v1_prompt_deepseek.txt")
OUT_DIR = STAGE3

HEAD = """You are a peer reviewer conducting a Gate B RE-REVIEW (adversarial, independent) for 安全与环境工程 \
(Safety and Environmental Engineering; Chinese core journal: 北大中文核心 2023, CSCD 2025-2026 expanded edition, \
中国科技核心 CSTPCD 2025, RCCSE A, 中国科协安全科学领域高质量科技期刊 T1; no JCR/中科院 quartile because it is a \
Chinese-language journal; scope covers safety science fundamentals, safety management, safety engineering, \
occupational health engineering, disaster prevention, environmental protection and monitoring; publishes domestic \
and international safety and environmental research, no geographic restriction). The manuscript below is the REVISED \
Chinese submission manuscript v2 prepared for 安全与环境工程 under its Guide for Authors: single-column Word, Chinese \
abstract 250-300 Chinese characters with 【目的】【方法】【结果】【结论】, English abstract corresponding to the Chinese \
abstract and >=250 words, 4-7 keywords, GB/T 7714-2025 numbered references in order of first appearance (first 3 \
authors then 等/et al.), 15+ references with >30% from the last 5 years and >30% English, anonymous review (no author \
info in body), max 6 authors. Be concrete, terse, and evidence-grounded; do not invent literature or numbers. \
Respond in English; quote short Chinese phrases from the manuscript where useful.

"""

V2_META = """
V2 MANUSCRIPT METADATA: 286 lines, 42,488 bytes, 25,310 characters (22,216 non-space; 7,629 Chinese characters), \
SHA-256 e168b19ae1e5d7a8fd2b92a06a92fd07f42b67241a2ae25b94cd8886beb75069. Title 47 Chinese characters; Chinese \
abstract 267 Chinese characters (497 characters including labels, four elements 【目的】【方法】【结果】【结论】); \
English abstract 257 words and aligned item-by-item with the Chinese abstract; 6 keywords (first: 安全工程); 3 main \
tables (Table 1 16 mechanisms, Table 2 14 sections, Table 3 shift-share two levels) and 3 main figures (Figure 1 \
mechanism fatal share log scale with Wilson CI + mismatch diff; Figure 2 log-log shares scatter vs equality line; \
Figure 3 annual counts/fatal share/shift-share); 22 references with 3 journal self-citations ([18] 李悦等 2021, [19] \
晋良海等 2024, [20] 钟化雨等 2024), 14/22 from 2021+, 19/22 English. Single author, School of Safety Engineering, \
China University of Mining and Technology (author page separate, not in manuscript body).

V1 GATE B FINDINGS AND WHAT V2 CLAIMS TO CHANGE (v2 relative to v1 is claimed to consist of only 25 targeted \
replacements; nothing else intended to change). v1 panel: adversarial deepseek-v4-pro (Verdict Major revision), \
verification glm-4-flash (Minor revision), independent third Kimi-K2.6 (Major revision). v1 P0 items: P0-1 no \
declarations section in the manuscript body (ethics, data/code availability, competing interests, funding, AI-use \
disclosure; all three vendors); P0-2 supplementary Tables S1 (annual totals), S2 (224 section x mechanism \
cross-cells plus merged display) and S4 (full sensitivity results) were cited in the text but not yet written \
(S2 is the only source for the 3.6 cross-cell main results); P0-3 notation of cross-cell fatal-share fractions was \
inconsistent (some written F/N, some F/(F+N), which made the adversarial reviewer suspect an arithmetic error even \
though all values matched stage-2 CSV). v2 claims: (a) a declarations section is added after the Conclusion (## 声明) \
covering ethics/consent, data and code availability, competing interests, funding, author contributions and AI-use \
disclosure; (b) supplementary tables S1, S2 and S4 are generated in 补充材料/ (S1 annual summary incl. 2025/26p; \
S2 224 cross-cells + 35 merged display rows; S4 sensitivity complete results), verified against stage-2 CSV (28 \
checks PASS); (c) all cross-cell fractions are unified to F/(F+N) with denominators 40/1,060, 41/1,091, 24/1,090, \
52/4,918 and 216/9,447, values unchanged. v1 P1 items: P1-1 "fatal risk" wording overreach (fatal-risk ranking \
without exposure denominator) -> v2 uses fatal burden / reported fatal share wording; P1-2 small-n Spearman \
(n=16 and n=14) over-interpreted -> v2 labels it exploratory descriptive with small sample and no interval, creates \
no inferential conclusion; P1-3 "same reporting basis" imprecise because fatal table includes self-employed and \
non-fatal table employees only -> v2 uses "same RIDDOR published-table basis" and keeps the employee-only \
sensitivity; P1-4 LFS and RIDDOR ratio mixed years/geographies -> v2 states it is magnitude-of-underreporting \
reference only, not a same-period UK estimate; P1-5 no explicit comparison with the simplest benchmark -> v2 adds \
sentences (e.g., falls ranks 1st by fatal count but 7th by fatal share; 3.6 unthresholded 224 cross-cells dominated \
by 80 zero and 86 one-to-four-case cells; with threshold construction falls 2.286% highest); P1-6 cross-cell \
thresholds 10 and 1,000 lacked rationale -> v2 states they were pre-locked in the stage-2 analysis plan to control \
small denominators and wide Wilson intervals; P1-7 shift-share mixes numerators (workers F) and denominators \
(employees N) -> v2 states the mixed basis in Table 3 note and 4.4 and keeps employee-only sensitivity; P1-8 \
mechanism-level shift-share components rounded sum to -13.99 -> v2 adds a rounding note that the total uses the \
unrounded -14.00; P1-9 weak China relevance -> v2 adds 1-2 sentences in 4.3 on transferable statistical production \
operations (section x mechanism cross-tab with minimum-count threshold; placing fatal and non-fatal tables side by \
side with explicit population coverage; exposure-rate same-source comparison), citing [18-20], without introducing \
China data. v1 P2 items: P2-1 Figure 3 not cited in text -> v2 cites Figure 3 in 3.4; P2-2 English abstract ~470 \
words much longer than Chinese abstract -> v2 compresses English abstract to 257 words and aligns items; P2-3 \
Figure 1 caption did not state ordering -> v2 states mechanisms ordered as Table 1 by descending fatal count. v1 \
non-accepted items: the three journal self-citations are allowed (global rule requires 2-3) and the cross-cell \
"arithmetic error" was a notation issue, not a calculation error.

Gate evidence for v2: numbers audit 99 assertions PASS / 0 FAIL (tables, abstract, text anchors, sensitivity); \
supplementary-table verification 28 PASS / 0 FAIL; writing_check pass (0 quotes, 0 dashes, 0 semicolons); gate_text \
FAIL 0 / WARN 0; writing-gate PASS_WITH_WARN (AI rate 51.5 low, 3 limitation flags non-blocking); paper_quality_gate \
PASS 100/100 (innovation 40/40, academic 30/30, quality 30/30); all 3 figures verified 600 dpi PNG + TIFF with \
captions and source CSV. NOT YET DONE in v2 and planned as immediate next steps: single-column Word/PDF submission \
typesetting for this candidate; Gate A page-by-page visual check; Gate C mechanical check on the typeset output; \
public GitHub repository (data/code availability statement in v2 currently says scripts, derived tables and \
supplementary tables are kept in the author's project archive and available on reasonable request; a repository link \
is planned to be inserted before submission); author information page v2; submission.

"""

INSTRUCTIONS = """INSTRUCTIONS:
1. Answer the FOUR gate questions explicitly, each in 2-4 sentences:
   1. Contribution in one sentence: is it supported by the evidence actually shown?
   2. How much stronger is it than the simplest reasonable benchmark (e.g., a plain table of fatal counts and shares \
from RIDKIND Table 1 and Table 2, the HSE published statistics pages, or sorting mechanisms/industries by fatal \
counts or rates), and does the main analysis contain the appropriate comparison?
   3. Do the conclusions exceed what the evidence supports (especially any causal, policy, "first", "prevention \
priority", ranking, "fatal risk", or trend claim)?
   4. Would 安全与环境工程 send it for review / accept its scope, and what would reviewers demand? Consider that \
this is a UK-based ecological analysis of HSE published aggregate tables in a Chinese safety journal, with no China \
data and three journal self-citations.
2. Verify EACH prior v1 P0 item independently: for P0-1, P0-2 and P0-3 state CLEARED or NOT CLEARED with quoted \
evidence from v2 (do not assume the claimed fix was applied correctly). Also check whether the v1 P1 items (P1-1 to \
P1-9) and P2 items (P2-1 to P2-3) were adequately addressed.
3. List any remaining problems as P0 (must fix before submission; fatal to credibility or journal acceptance), P1 \
(should fix; material weakness), P2 (optional improvement), each item tight and concrete. If there is no P0, say so \
explicitly.
4. Check the manuscript against its own reported evidence: Chinese and English abstract numbers vs text vs Tables \
1-3 (abstracts must agree with each other and with the text/tables); denominators and sums (16 mechanisms sum to \
1,497 and 720,618; 14 sections sum to 1,497 and 720,618); Wilson CI arithmetic; fatal-share ordering (drowning \
29.496% highest, handling 0.005% lowest); claim that falls 0.703% ranks 7th; Spearman values and their exploratory \
framing; shift-share signs and rounding note; employee-only, 2025/26p and pandemic-year sensitivity; RIDIND rate \
units/denominators; LFS ratio arithmetic and its mismatch caveat; cross-cell threshold counts and coverage; \
declarations completeness (check whether data/code availability is adequate without a public repository link); \
reference numbering and self-citation placement; journal limits (Chinese abstract 250-300 characters, English \
abstract >=250 words, keywords 4-7, >=15 references with >30% last 5 years and >30% English).
5. Do NOT invent literature or numbers. Quote short Chinese phrases where useful.
6. Finally give: Verdict = Accept / Minor revision / Major revision / Reject (before submission), and the top 3 \
concrete fixes (or state that no further mandatory fix is needed).

Keep the whole answer under 1500 words. Required structure:
## Answers to four gate questions
## Prior P0 verification
## Problems (P0 / P1 / P2)
## Verdict
## Top 3 fixes

--- MANUSCRIPT (Chinese submission manuscript v2, 安全与环境工程) ---
"""

ROLE_HEAD = {
    "deepseek": """ROLE ASSIGNMENT: You are the ADVERSARIAL reviewer (re-review round). Your primary job is to attack the \
revised manuscript: try to refute its main claim, question the data and definitions, test whether the v1 P0 fixes are \
real and complete, identify remaining fatal flaws and overclaims, and test whether it now deserves publication in \
安全与环境工程. Be skeptical but fair; every objection must cite the manuscript text or numbers.\n\n""",
    "qwen": """ROLE ASSIGNMENT: You are the VERIFICATION reviewer (new vendor in this re-review panel, first independent \
read of the revised version). Your primary job is to audit internal coherence: check Chinese and English abstract \
numbers against each other and against the text and Tables 1-3, sums and arithmetic of fatal shares, Wilson CIs, \
BMI, Spearman correlations and shift-share decomposition, sensitivity numbers, RIDIND and LFS arithmetic, \
sample/count consistency, reference numbering and self-citations, whether the declarations section covers ethics, \
data/code availability, competing interests, funding, author contributions and AI-use disclosure, and whether the \
journal's requirements (abstract length/format, keywords, references) are met. Verify the prior P0 items from the \
manuscript text itself. Report any mismatch you can verify from the text; do not invent numbers.\n\n""",
    "kimi": """ROLE ASSIGNMENT: You are an INDEPENDENT third-vendor reviewer. Give a fresh, balanced assessment of \
the revised study's contribution, validity, and fit to 安全与环境工程, focusing on whether the burden-mismatch \
measurement and shift-share decomposition are a genuine, non-trivial addition over HSE published tables, whether \
the v1 P0 issues are truly resolved, and whether the study meets the journal's scope and quality expectations.\n\n""",
}


def build():
    ms = open(MS, encoding="utf-8").read()
    ms_bytes = open(MS, "rb").read()
    v1p = open(V1_PROMPT, encoding="utf-8").read()
    i = v1p.find("STUDY SUMMARY:")
    j = v1p.find("MANUSCRIPT METADATA:")
    if i < 0 or j < 0:
        raise SystemExit("cannot locate STUDY SUMMARY block in v1 prompt")
    study = v1p[i:j].rstrip() + "\n"
    common = HEAD + study + V2_META + INSTRUCTIONS
    print("manuscript", len(ms), "chars", len(ms_bytes), "bytes",
          "sha256", hashlib.sha256(ms_bytes).hexdigest())
    for role, head in ROLE_HEAD.items():
        prompt = head + common + ms
        out = os.path.join(OUT_DIR, "gateB_zh_v2_prompt_%s.txt" % role)
        open(out, "w", encoding="utf-8", newline="\n").write(prompt)
        print(role, "prompt chars", len(prompt),
              "sha256", hashlib.sha256(prompt.encode("utf-8")).hexdigest(), "->", out)


if __name__ == "__main__":
    build()
