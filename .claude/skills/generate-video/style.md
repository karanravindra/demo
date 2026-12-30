# The style we are aiming for

Learned from explainers we admire. Take their techniques, never their footage, audio, artwork or wording.

## The videos

| | [How Graph Attention Networks Work](https://www.youtube.com/watch?v=dXWoZ_i_8wY) | [The Most Important LLM Optimization Nobody Talks About](https://www.youtube.com/watch?v=q-bsIdmYrnM) |
|---|---|---|
| Length, shape | 2:40, vertical | 17:09, wide |
| Words per minute | 177 | 186 |
| Words per sentence, median | 16 | 21 |
| Seconds between new motions, typical | 1.8 | 2.3 |
| Length of one motion, typical | 0.5 s | 0.5 s |
| Longest still stretch | 9 s | 8 s |

Measured from the picture and a transcript of the audio. Two more are meant to be on this list but have not been
studied yet: [The World's Smallest MNIST Classifier](https://www.youtube.com/watch?v=QZp5xhnp_yk) and
[How Vision Transformers Learned to Glance](https://www.youtube.com/watch?v=Txwa0DNwqS4).

## Why they feel lively

1. **Something meaningful changes about every 2 seconds**, usually an object you already know moving, refilling or
   changing value. The motion is quick, then the picture holds while you take it in. The camera hardly moves.
2. **Changes land on the word.** The number appears as it is said. In the long video, 62% of sentences start
   within a quarter second of a visual change; chance would give 17%.
3. **The voice keeps going.** Sentences flow into each other and pauses last half a second at most.

## Narration

- The Short is calm: "we" and "our paper", no jokes, no questions, short turns such as "But a score isn't a weight".
- The long one is chatty: it says "you", asks questions, and voices the viewer's objection before answering it.
- Both open on a concrete problem, with no greeting and no agenda. Both recap near the end.

Ours sits between them: the Short's economy, with the long video's questions and objections.

## Structure

- **One picture, one example (the Short).** Four papers in a small graph stay on screen for over two minutes while
  labels, line weights and a lower panel change. A plain average gives the wrong topic; a minute later the same
  animation runs with attention weights and gives the right one. That repeat is the whole argument.
- **A chain of bottlenecks (the long one).** Each fix exposes the next problem, and one chart of GPU use returns
  after each fix to show how far we have come.

Under about 5 minutes, follow the Short. For longer videos, chain several such stories.

## Motion

- Quantities travel: bars leave each source and join into the average, squares fly one by one into empty slots, a
  transfer counter climbs as blocks cross from one memory to another.
- Unknowns are shown, then filled: a badge reads "?" until its value is worked out.
- What is not being discussed dims.

## Look, numbers and results

- Dark background, and one colour per concept for the whole video.
- Little text: a short title, labels, and at most one takeaway line.
- Worked numbers come first (4 × ¼ = 1). The formula arrives beside them, already understood.
- Results appear in the paper's own table with the key cells highlighted and the source in the corner. Anything
  estimated says so on screen.
- Light moments come after dense ones, as a rest.
