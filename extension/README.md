# Would the answer change at the other end of the ruler?

This exploratory study asks whether a model can recognize a witness against a proposed measurement. It is inspired by [Bloom's counterexample](https://doi.org/10.1016/0097-3165(77)90013-9) to uniqueness with distinct distances. Our seven mark cases allow repeated distances. They are related exercises, not additional counterexamples to that specific claim. [Option order sensitivity](https://arxiv.org/abs/2308.11483) motivated the first control. We do not claim a new theorem or an official MathDB task.

## 1. Two models

We used Ollama 0.40.25 with Llama 3.2 3B and Qwen 2.5 1.5B, both Q4_K_M. The records include digests, prompts, responses, token counts and settings. Each request used a fresh context, temperature zero and seed 2027. One run per condition cannot establish stability across seeds or hardware. There are 304 responses, with repeated uses of the same cases.

## 2. What can two measurements settle?

Fix endpoints 0 and L and two distinct shapes of n ordered marks up to reflection. The orientation stays fixed. Rank i counts from 1. Write j = n + 1 minus i. The possible readings for shape P at i form the set S_i(P) = {p_i, L minus p_j}. One query succeeds exactly when the two sets are disjoint.

Two ranks always suffice. If the sets differ anywhere, reading i and j recovers the entire set at i, even if i equals j. Otherwise, ignore ranks where both sets are singletons. At every remaining rank a representative of B matches either the chosen representative of A or its reflection. Both kinds of match must occur, since otherwise the shapes would coincide up to reflection. Choose one of each. The readings of B match opposite orientations of A at these ranks. Reflecting B swaps both matches, so no orientation of A can match the pair. Thus when every single rank has a collision, the worst case minimum is exactly two, even for adaptive queries.

## 3. Check the evidence

Case 2 has the following rows, including both orientations.

    A   0 1 3  6 13 14 18
        0 4 5 12 15 17 18
    B   0 1 5 12 13 15 18
        0 3 5  6 13 17 18

At rank 2, reading 1 fits both shapes and 3 fits B alone. At rank 6 the corresponding readings are 17 and 15. Shared readings for ranks 2 through 6 are 1, 5, 6, 13 and 17. No single query suffices. Ranks 2 and 3 together separate the shapes.

For a working rank we check both exact sets. For answer zero we check one collision per interior rank. These are finite certificates from supplied candidates. The task does not require discovering the shapes. In case 5 Llama correctly selected rank 3 but supplied identical lists for A and B. The true sets were {6,8} and {7,9}.

## 4. New cases and controls

We enumerated every ambiguous distance multiset of seven distinct integer marks with span 18 through 24, left endpoint zero and greatest common divisor one. These spans were excluded from the earlier pilot. They may share structure with it and model training exposure is unknown. Two enumerations using reflection and reversed gaps agree. All 16 have exactly two shapes. Seven need one query and nine need two. Always choosing zero scores 9/16 and rank 4 scores 6/16.

The original 96 responses include 64 direct answers truncated at eight tokens without a valid digit. They cannot measure order effects. Of 16 certificate requests per model, Llama returned 15 conforming replies with five correct decisions and zero valid certificates. Thus 5/5 correct decisions lacked support. Qwen returned one conforming reply with a wrong decision. Its conditional failure rate is undefined. A separate exploratory reading of the rank field alone gave Qwen seven correct choices. This relaxed count ignores missing or incorrect fields and is excluded from strict scores.

A subsequent 96 responses used a JSON schema and a larger token budget. Only option order changed within each direct pair. Both models gave valid direct outputs. The certificate condition required unused arrays to be empty and five witnesses for zero. Neither model met the full contract on any case. These failures cannot isolate mathematical ability.

| Model | Ascending correct | Descending correct | Changed rank | Changed correctness |
| --- | --- | --- | --- | --- |
| Llama | 5/16 | 0/16 | 16/16 | 5/16 |
| Qwen | 5/16 | 5/16 | 7/16 | 0/16 |

## 5. Reflection control

For each eligible case take the first interior rank having both a common reading and a reading unique to one shape. Choose the smallest of each kind. Cases 1 and 16 lack such a rank. For the other 14 it is always rank 2. Ask separately whether each value fits both shapes. Reflect rank 2 to rank 6 and value v to L minus v. Labels must stay fixed. Each model received 28 originals and 28 reflections.

| Model | Rank 2 correct | Rank 6 correct | Changed answer | All four correct |
| --- | ---: | ---: | ---: | ---: |
| Llama 3.2 | 21/28 | 14/28 | 17/28 | 2/14 |
| Qwen 2.5 | 14/28 | 14/28 | 0/28 | 0/14 |

The first two lines of [the Llama original file](paired_llama3.2.jsonl) and [its reflected counterpart](mirror_llama3.2.jsonl) correspond to case 2 above. On a ruler of length 18, reading 1 at rank 2 becomes 17 at rank 6. Both shapes allow it. Reading 3 becomes 15 and only B allows it. A model must answer yes and no correctly in both orientations to pass this case.

Llama changed 17 of 28 answers. Only 2 of 14 cases had all four answers correct. Qwen always answered yes, so 0 of 14 cases passed despite perfect consistency. These probes were designed after observing format failures. Reflection was added after noticing that the smaller original value always had the yes label. A rule that chooses the smaller value at rank 2 and the larger at rank 6 could still succeed. The labels also alternate and rank is confounded with coordinate size. No general reasoning claim follows.

Next, vary the number of marks, balance where common readings fall, shuffle requests and require supporting rows for a positive answer or the complete readings of a missing shape for a negative answer. Keep related cases together when splitting data.

## 6. Verify

For all stages run `python verify.py` from the repository root. From this directory run python -B check.py and python -B binary.py with Python 3.11 or later. The first script also checks valid and corrupted evidence on all cases. For new inference copy just experiment.py, check.py and binary.py into an empty directory with the two models installed. Run python experiment.py collect, then python experiment.py collect control, then python binary.py collect. Offline scoring does not run models. Local generation and analysis used AI assistance. No student authorship of the code or unaided proof is implied.

