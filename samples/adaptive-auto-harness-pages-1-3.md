# Adaptive Auto-Harness- Sustained Self-Improvement for Agentic System

> OCR 引擎: PaddleOCR PP-OCRv6_tiny · 页数: 3 · 总耗时: 9.3s · 速度: 3.10s/页

---

## 第 1 页

Adaptive Auto-Harness: Sustained Self-Improvement for Agentic System

Deployment on Open-Ended Task Streams

Zewen Liu¹, Zhan Shi², Yisi Sang², Bing He², Minhua Lin³, Tianxin Wei4

Dakuo Wang5, Benoit Dumoulin², Wei Jin¹, Hanqing Lu²

¹Emory University 2Amazon ³The Pennsylvania State University 4UIUC 5Northeastern University

{zewen.liu, wei.jin}@emory.edu; luhanqin@ amazon.com

Abstract

60

Generic skills

Domain-specific

100

SII!XS

40

Auto-harness systems such as A-Evolve,

Prompt size



970 unf

50

GEPA, and Meta-Harness improve LLM agents

20

by optimizing prompts, skills, tools, memo-

0

ries, and supporting infrastructure from exe-

'news_from_future. md' Skill

30

Cycle 3

cl1✓ Sports 二 Super Bowl LX MVP

Cycle 7

cution feedback, but they are typically eval

shortcut hits a real post-event source

c39 x Politics — US gov't shutdown

Cycle 15

uated on fixed offline benchmarks. Real de-

20

shortcut misreads non-confirming evidence

Cycle 30

!I ehel-sseD

Cycle 51

ployments instead present open-ended task

10

3

streams: histories grow without a fixed end-

point, heterogeneous tasks require different har-

0

DTSo]

nesses, and problem distributions shift over

-10

time. These challenges make a single re-

peatedly and densely updated harness brittle,

-20

causing performance degradation as accuracy

10

20

30

40

50

Evolution cycle

peaks early and then declines. This moti-

Figure 1: Longer frequent evolution can overfit ear-

vates sustained harness construction with task-

lier stream evidence. Top: The A-Evolve run with un-

乙A0LLI0°9097:A!XIe

wise adaptation. We introduce Adaptive Auto-

bounded evolution grows from 12 to 34 skills, while the

Harness, a framework and system for such

prompt grows from 2 KB to 68 KB. Bottom: Each curve

streams. The framework decomposes the gap

reports pass-rate increase relative to the no-evolution

to an oracle harness into evolution loss and

solver, with different evolution stopping cycles. Early

adaptation loss. The system addresses these

gains fade as later tasks arrive; news_from_future.md

losses with a stateful multi-agent evolver, a har

helps on a sports task yet misfires on a politics task

ness tree with solve-time routing, and human-

steering hooks for cases where history lacks

from execution feedback, and report substantial

the needed signal. Across prediction-market.

gains on static offline benchmarks such as SWE-

security-competition, and event-forecasting

bench (Jimenez et al., 2024). Those evaluations,

streams, Adaptive Auto-Harness outperforms

however, do not capture the central pressure of de-

five existing auto-harness baselines and abla-

ployment: the harness must keep improving while

tions attribute gains to better construction, rout-

ing, or targeted human steering. Code is avail-

operating on a chronological stream whose history

able in Link.

grows, task types vary, and distribution shifts.

Representative streams include prediction

1 Introduction

markets with thousands of questions over

Open-ended task streams are a common deploy-

weeks (Cheng et al., 2026), decade-long security

ment regime for LLM agents: tasks arrive continu-

competitions (Zhuo et al., 2025), and cross-

ously, feedback accumulates over time, and future

lingual forecasting services with heterogeneous

tasks may differ from earlier ones. In this regime,

sources (Zeng et al., 2025). Figure 1 illustrates

an agent's harness, comprising the prompts, skills,

why repeatedly evolving and injecting all harness

tools, and supporting infrastructure that surround

during solving is insufficient. On Polymarket: we

a fixed LLM, is a primary determinant of task-

run A-Evolve and stop evolution after 3, 7, 15.

solving performance. Auto-harness systems such as

30, or 51 cycles, comparing each run with the

A-Evolve (Lin et al., 2026), GEPA (Agrawal et al.

same solver without evolution. Early evolution

2025), and Meta-Harness (Lee et al., 2026) per-

improves pass rate, but longer runs accumulate

form evolution to construct harness automatically

larger prompts and more specialized skills, only

## 第 2 页

D1: Unbounded Stream

D2: Heterogeneity

D3: Non-stationarity

analytical framework and identify two root gaps

Harness

that prior auto-harness systems overlook. This

analysis motivates: (1) Sustained auto-harness

l

(§3.3), which replaces stateless one-shot evolution

O

8

with a stateful multi-agent system with cross-cycle

Single Harness

Static Harness

Limited Context Window

Fails to Adapt

knowledge for better harness construction; and (2)

vs Multi-Specialties

Solve-time adaptation (§3.4), which adapts a task-

Figure 2: Three deployment dimensions in open-

relevant harness for each problem prior to solving,

ended task streams. Unbounded stream, heterogeneous

restoring per-task fit on a heterogeneous, drifting

tasks, and non-stationary distributions expose the limits

stream. Beyond the two axes, we further introduce

of evolving a single dense harness for long-term deploy-

a third axis: human-in-the-loop (HITL) for auxil

ment

iary steering of the harness to incorporate human

insights and foresights that are absent from histori

some of which transfer. For example, a useful

cal experience. Our contributions are:

skill news_from_future.md (138 correct vs 16

(1) Deployment-regime analysis of open-ended

wrong BUYs) helps on a sports task yet misfires

agentic streams. We formalize why static auto-

on a politics task. All stopping budgets eventually

harness evaluation is insufficient once tasks ar-

peak and decline; later in the stream, shorter runs

rive as unbounded, heterogeneous, and non-

outperform longer ones. Sustained deployment

stationary streams. The framework decom-

therefore requires preserving useful history while

poses the gap towards the optimal harness into

adapting the active harness to the task at hand.

evolution loss and adaptation loss, providing

This failure exposes three deployment dimen-

guidance for auto-harness system designs.

sions that static benchmark evaluation does not

(2) Adaptive Auto-harness system. We introduce

capture (Figure 2). (D1) Unbounded Streams.

a stateful multi-agent evolver for sustained

The task stream has no fixed train/test cutoff or

harness construction, a harness-tree router for

designated endpoint (Karten et al., 2026; Wang

solve-time adaptation, and structurally trig-

et al., 2023); feedback, trajectories, and harness

gered human-in-the-loop hooks for evolutions

state accumulate throughout deployment, creating

when historical experience is insufficient.

a heavy burden for the evolution. Existing auto-

(3) Comprehensive empirical validation and di-

harness systems built around a single-agent evolver

agnosis. We evaluate on three streaming tasks

compress this expanding history into a finite con-

spanning prediction markets, security chal-

text window, creating a bottleneck for building the

lenges, and event forecasting against other

effective and generalizable harness. (D2) Task

auto-harness systems. Beyond aggregated per-

heterogeneity. Varied types of tasks are mixed in

formance, we provide in-depth analysis and

the same stream. A prediction-market platform, for

evidence for the proposed gaps, component ab-

example, mixes politics, sports, and finance ques-

lations, and human-in-the-loop slice analyses.

tions in the same hour, each calling for distinct

sources, tools, and prompting. However, existing

2 Related Work

auto-harness systems deploy a static dense harness

across the stream, with no solve-time adaptation to

Continual Learning in Task Streams. Contin-

the task at hand, and neglect the fact that a single

ual learning studies systems that learn from a se-

fixed policy is rarely optimal across heterogeneous

quence of tasks while retaining earlier capabili

problems (Miao et al., 2025). (D3) Distributional

ties (Buzzega et al., 2020; Wang et al., 2022b,a).

non-stationarity. As the stream progresses, in-

Domain and test-time adaptation address distribu-

coming tasks shift away from the experience the

tion shift (Ben-David et al., 2010; Ganin et al.

harness was last fitted on. A harness optimized

2016; Wang et al., 2020; Liang et al., 2020), and

for recent cycles therefore drifts out of fit for new

mixture-of-experts methods route heterogeneous

tasks, even with rich historical experience. Closing

inputs to specialised components (Jacobs et al.,

this gap requires per-task contextual adaptation of

1991; Shazeer et al., 2017). These directions cover

the harness, not only continued historical fitting.

pieces of our D1–D3 setting, but they usually adapt

Additional diagnostics are shown in Appendix A.

model weights, classifiers, or expert modules. In

We address these dimensions with a unified

contrast, we study the harness-level analogue.

## 第 3 页

Self-improving and self-evolving agents. The

which is the expected reward of the harness-

closest LLM-agent precedents to our setting are

conditioned solver. The full-history utility is the

systems that update the harness directly from exe-

corresponding ceiling under the capacity budget

cution feedback. A-Evolve (Lin et al., 2026) intro-

V(Ht, xt) := supc:|C|≤k V(C, xt), that is, the

duces a linear-chain evolver: each cycle reads batch

best utility attainable by any bounded harness on

trajectories and mutates prompts, skills, memory,

xt. The regret of the evolver-constructed harness is

and tools. GEPA (Agrawal et al., 2025) adds reflec-

then

tive Pareto prompt evolution using textual feedback

Regret(4, xt) = V(Ht, xt) — V(4(Ht), xt) ≥ 0,

rather than scalar reward. Meta-Harness (Lee et al.

(2)

2026) uses a growing filesystem archive and Claude

non-negative since p(Ht) is one element of the

Code as the proposer. Continual Harness (Karten

supremum's domain. Operationally, this ceiling

et al., 2026) enables online adaptation within a sin-

matches what a solver granted Ht directly, under

gle continuous deployment run through alternating

the same compute and tool budget as φ, could attain

action/refinement cycles. SkillOS (Ouyang et al.

by reconstructing any candidate harness on the fly,

2026) learns a skill curation policy via reinforce-

Solve-time optimal harness. Fix the evolver class

ment learning, training a curator to select and refine

Φ and define the solve-time optimal harness for a

reusable skills from repeated interactions.

particular task:

3 Method

C$(xt) = arg

max

V(C, xt).  (3)

C=φ(Ht,xt),4∈Φ

3.1 Problem Formulation

|C|≤K

We consider tasks arriving in an open-ended stream

This is an hypothetic oracle reference: it is the best

x1, x2, ... , xT with xt ～ Pt, where Pt is the task

harness the evolver class Φ could produce if it were

distribution at time t and each xt has a fixed ground

allowed to condition on the incoming task xt at

truth y(xt). The agent observes the history of prior

solve time. A deployed evolver p commits to one

tionally the realized reward on task x¿ and τ¿ is the

pivot between V(Ht, xt) and V(φ(Ht), xt) yields

agent's solving trajectory (actions, intermediate ob-

the following decomposition.

servations, tool calls). A harness C = φ(Ht), with

Proposition 1 (Regret Decomposition). For any

|C] ≤ K, is a bounded representation (prompts,

deployed evolver φ ∈ Φ,

skills, memory, and tools) with capacity budget

K, where φ is the evolver: the agentic system that

Ext[Regret(φ, xt)] = Levo(Φ) + Ladapt(φ), (4)

automatically transforms historic experience into

where

the harness. A solver agent then acts via the policy

at ～ π(a |xt, Ct), where π is the LLM-induced

Levo(Φ) = Ext[V(Ht,xt) − V(C$(xt), xt)],

sampling distribution over actions conditioned on

(5)

the task and harness.

Ladapt(φ) = Ext[V(C$(xt), xt) − V(4(Ht), xt)].

3.2 Analytical Framework

(6)

The three deployment dimensions of section §1

surface concrete failures, but they do not by them-

Levo is the evolution loss: it reflects the evolver

selves identify what an evolver should fix. To pin-

class Φ's capability gap, regardless of how many

point the root causes, we frame the problem ana-

cycles the evolver runs. A single-agent prompt ed-

lytically: we cast harness construction as a regret-

itor cannot produce multi-file infrastructure; that

minimization problem against an oracle reference,

ceiling is structural, not a matter of effort. Reduc-

and decompose the regret into two complementary

ing Levo therefore requires pursuing more capable

loss terms that map directly to actionable design

evolver systems with access to broader control and

axes.

feedbacks. Ladapt is the adaptation loss: the oracle

Utility and regret. We define the utility of a har-

builds the optimal harness per task, but a deployed

ness C on a task xt as

φ commits to one harness before seeing xt. There-

fore, even with an optimal evolver system, Ladapt

V(C, xt) = Eat∼π(-|xt,C)[r(at, y(xt))], (1) exists as long as task heterogeneity persists.

