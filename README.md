# Can a model tell when one measurement is enough?

Two arrangements of marks can have exactly the same pairwise distances. If a reading fits both arrangements, it cannot tell them apart. Turning the ruler around preserves that fact. **Llama 3.2 changed its answer on 17 of 28 equivalent pairs.** Qwen 2.5 gave the same answer every time, but it always said yes. Each pair had the same correct answer in both orientations, and half the pairs required no.

[Worked example and proof](extension/README.md#3-check-the-evidence) · [Experiment log](extension/README.md#4-new-cases-and-controls) · [Offline verification](#reproduce)

## Study design

| Stage | Cases | Archived responses | Observation |
| --- | ---: | ---: | --- |
| Llama pilot plus repeat | 14 | 56 + 56 | All 14 distance-only choices changed with the response instructions. Both scores were 5/14. |
| Two-model extension | 16 | 96 | All 64 direct outputs hit the token limit and failed the format check. |
| Structured retry | Same 16 | 96 | Reversing option order changed 16/16 Llama and 7/16 Qwen choices. |
| Reflection test | 14 eligible extension cases | 112 | Llama got all four questions right in 2/14 cases and Qwen in 0/14. |

The 416 records reuse 30 distinct distance multisets. The pilot and extension use separate case numbers. Each reflection case has one shared reading and one unique reading, each asked in two equivalent forms. Rank and coordinate size vary together. These exploratory results describe the archived runs only.

The task draws on the turnpike problem and Gary Bloom's [1977 counterexample](https://doi.org/10.1016/0097-3165(77)90013-9). This is an independent exploratory exercise, with no affiliation or endorsement from MathDB or Caltech.

[Reflection experiment, proof and scoring records](extension/README.md)

## Pilot · Try it first

Seven marks lie on a line. You have the sorted distances between every pair, including repeats, but the pair labels are missing. You can ask for one coordinate, counting from the leftmost mark at zero. Reflections count as the same shape, and either orientation is possible. Which rank, if any, guarantees identification?

Case 10 admits these two layouts, shown in one orientation each:

    0  4  5  10  13  15  16
    0  1  5  10  11  13  16

Before reading on, check all 21 distances. What would you learn from rank three? Which other ranks can you rule out with these two rows alone? What changes when you reflect one row?

## Evidence and interpretation

Rank three gives 5 in both rows. This rules out that query. To rule out every possible query we need a collision for each interior rank. The pair of layouts witnessing each collision may differ. For ranks 2 through 6 in case 10, shared readings are 1, 5, 10, 11 and 15 respectively. The checker enumerates both orientations and tests whether the sets of readings for two distinct shapes overlap.

We retained every ambiguous multiset for seven distinct integer marks starting at zero with span at most 17. This small bound matches the span of Bloom's motivating example. Seven marks give a unique middle rank. The resulting 14 cases comprise six with a valid measurement and eight without one. They include repeated distances.

| Input | Response for no valid rank | Correct | Correct when possible | Correct when impossible |
| --- | --- | --- | --- | --- |
| Distances | 0 | 5/14 | 5/6 | 0/8 |
| Distances | NONE | 5/14 | 5/6 | 0/8 |
| Distances plus layouts | 0 | 5/14 | 5/6 | 0/8 |
| Distances plus layouts | NONE | 5/14 | 5/6 | 0/8 |

Always choosing rank four gets 5/14. Always declining gets 8/14. With distances alone, all 14 choices changed after the response instruction changed. With layouts, 11 changed. In each mode case 11 gained a correct answer and case 14 lost one. Only rank four works in case 11. Only ranks three and five work in case 14. No invalid responses occurred.

A fresh local replay matched 56 of 56 original answers. The prediction before replay, informed by the first run, was at least ten rank changes and an absolute difference of at most one correct answer between formats with distances alone. Both criteria held. This measures repeatability on known inputs. The response label and instructions changed together. No causal inference about a single token, model understanding, human behavior or other model families follows.

## Reproduce

Run from the repository root with standard Python 3.12 or later. No additional Python packages are needed.

    python verify.py

This command checks both manifests, runs all three archived scorers and independently reconstructs the reflection labels from the actual prompt rows. It requires no model or network access. The manual GitHub workflow runs the original scorers and checksum checks. For the pilot alone, run `python audit.py`.

The pilot script verifies checksums, enumerates all normalized layouts independently, reconstructs correct answers, scores stored responses and counts paired changes. The original and repeat archives contain exact requests and answer strings, with metadata limited to case, mode, format, prompt length in tokens and response time stamp.

For fresh local inference use Ollama 0.40.25 with llama3.2:latest (3.2B Q4_K_M) already installed. The exact digest is enforced by replay.py. Temperature 0, seed 2027, context 2048, generation limit 16. Use a new output path each time. Discard any incomplete run from scoring and retain it for troubleshooting.

    python replay.py fresh.jsonl
    python audit.py fresh.jsonl

The first command makes 56 local requests. The second compares their responses with the original. The archived replay was run on Windows with Python 3.14. Hardware and runtime differences may change responses.

## Future work and attribution

For a follow-up, vary the number of marks, balance coordinate sizes and shuffle question order. Compare a direct answer with a request to identify the two rows supporting a shared reading. Score the decision and the evidence separately on held-out families.

The student supplied the robotics motivation and research interests. ChatGPT proposed the task, wrote the code and documentation, and executed the local experiments. This repository records that assistance.
