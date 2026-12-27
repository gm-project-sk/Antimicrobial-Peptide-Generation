# How can two papers use graphs and learn different things?

[Start with the four species](organism-representations.md) · [Other sources of evidence](organism-evidence.md) · [Paper index](organism-representations-reference.md)

Imagine we ask two people to find A's closest neighbor. The first picks B because A and B share a genus. The second picks C because A and C occur in the same records. Both can be right.

To understand the difference, separate two decisions. **What does an edge mean?** Then, **what calculation turns those edges into a vector?** We will change one decision at a time.

[Tree distances](#count-the-steps-to-each-species) · [PCA](#how-pca-compresses-the-distance-table) · [Random walks](#let-a-walker-explore-the-tree) · [Association graphs](#2-keep-the-species-fixed-and-change-the-meaning-of-a-connection) · [KPPepGen](#3-what-is-a-knowledge-graph-doing-in-kppepgen) · [Leakage](#5-where-could-the-answer-accidentally-enter-the-input)

## 1. Keep the tree fixed and change the calculation

Here is the whole tree again. Every line connects a group to one of its members.

```text
             F
           /   \
          G     H
         / \   / \
        A   B C   D
```

### Count the steps to each species

Suppose all we can do is follow a line in either direction and count one step each time. To get from A to B, walk `A → G → B`. That takes two steps. To reach C, walk `A → G → F → H → C`. That takes four.

Fix the column order to A, B, C, D. Write down the distances from one starting point at a time.

```text
End at        A  B  C  D
Start at A   [0, 2, 4, 4]
Start at B   [2, 0, 4, 4]
Start at C   [4, 4, 0, 2]
Start at D   [4, 4, 2, 0]
```

**The first row is already an embedding of A.** Each coordinate answers an exact question. A's third entry is 4 because C is four steps away. A and B have very similar rows even though the entries for their own names differ.

The choice of columns matters. If we keep only distances to C and D, A and B both become `[4, 4]`. The original tree still distinguishes them, but our summary has lost that distinction.

### What if the lines have lengths?

A **taxonomy** records named groups. In our toy tree, going up one rank always cost one step. A **phylogenetic tree** represents inferred evolutionary relationships. Its branches can have unequal lengths reflecting an estimate of evolutionary change.

Imagine the branch A–G has length 0.1 and B–G has length 0.4. The distance between the two leaves is now `0.1 + 0.4 = 0.5`. It still takes two edges. The quantity being measured has changed.

[DeepPhylo](https://doi.org/10.1002/advs.202404277) uses phylogenetic distance information in microbiome research. The equal-step example above uses our fictional taxonomy.

### How PCA compresses the distance table

A table with thousands of columns can contain many repeated patterns. **Principal component analysis**, or PCA, finds combinations of columns along which the rows vary the most. Here we can inspect one such combination by hand.

Look at A's row. The first two entries are small and the last two are large. B has the same pattern. C and D have the reverse pattern. One number can summarize that contrast.

```text
score = mean distance to C and D − mean distance to A and B

A    (4 + 4)/2 − (0 + 2)/2 =  3
B    (4 + 4)/2 − (2 + 0)/2 =  3
C    (0 + 2)/2 − (4 + 4)/2 = −3
D    (2 + 0)/2 − (4 + 4)/2 = −3
```

For this symmetric table that is exactly the first principal component score, up to a sign. In general PCA subtracts column averages and finds the direction with the largest spread automatically. Here each column average is 2.5, so subtracting it from both halves cancels out.

**Read the result.** We went from four numbers per species to one. The sign tells us the branch. We can no longer distinguish A from B. The original values 0, 2 and 4 were distances. A score of −3 now means a position on an axis, never a negative tree distance.

### Let a walker explore the tree

What if we keep no distance table? Start a walker at A. At each step it follows one neighboring edge, with some randomness. Imagine it takes these short walks.

```text
A → G → B → G → A
A → G → F → H → C
C → H → D → H → C
```

Read each walk like a sentence of names. For this illustration, consider names within two steps of the first A. In the first walk A sees G and B. In the second it sees G and F. C appears in that walk too, but it is too far away to count for that A.

1. Repeating this process produces many examples of which nodes appear near each other.
2. A learning algorithm starts with a row of numbers for each node. It uses the row for A to score possible nearby names. Seeing G nearby repeatedly gives the algorithm evidence to raise its score for G relative to unrelated alternatives.
3. Updates accumulate across walks. Since both A and B often see G and F, their rows can develop similar patterns. We keep the learned row for A as its embedding.

This is the idea behind **node2vec**. Its walk can give different probabilities to going back, staying nearby and moving farther away. Those choices affect which contexts the model learns. Coordinate 3 no longer has the literal meaning “distance to C”.

[DeepToA](https://doi.org/10.1093/bioinformatics/btac584) is an example of using node2vec on a taxonomic tree. Compare it with the [GNN calculation](organism-representations.md#3-how-does-a-graph-neural-network-use-the-same-tree). The walk method learns from lists of visited names. In the GNN example, the input to a layer includes the current values at neighboring nodes.

### What changes with a hyperbolic embedding?

This is a choice about **how to measure distance between the final points**. It can be used with different sources of data.

Imagine a tree that doubles the number of nodes at each level. Five levels down there are 32 leaves. Ten levels down there are 1,024. If each level sits one unit farther from the center, the circumference of an ordinary circle only doubles when the radius goes from 5 to 10.

In hyperbolic geometry, circumference grows exponentially with radius. That gives branches more room to separate. In a common drawing called the Poincaré disk, points near the rim can look almost touching on the page while their distance under the model's rule is large.

An encoder still has to assign coordinates to each organism. The geometry changes how distances are calculated from those coordinates. It supplies no new organism records by itself. [The Bacterial Kingdom in Hyperbolic Space](https://openreview.net/forum?id=ypn1Xnos3T) is a related representation study.

## 2. Keep the species fixed and change the meaning of a connection

Now someone gives us a different source. Imagine an archive of tagged items, where X, Y and Z are item IDs. A mark says an association was recorded. A blank means we have no such record here.

| Item | A | B | C | D |
|---|:---:|:---:|:---:|:---:|
| X | ✓ | | ✓ | |
| Y | ✓ | | ✓ | |
| Z | | ✓ | ✓ | |

### Keep the item IDs

Draw one node for each item and one for each species. Connect each item to its recorded labels. For X we get `A — X — C`. There is a path from A to C through X. We can still tell which item explains that connection.

This is a **bipartite graph**. Every edge goes between the two sets of nodes. It also gives a simple numerical encoding if we list the item IDs in order X, Y, Z. A has the row `[1, 1, 0]`. C has `[1, 1, 1]`. A zero means “no mark in this archive”.

If the graph also connects similar items to one another, we now need to distinguish a similarity edge from a recorded association. A graph with multiple kinds of nodes or relations is called **heterogeneous**. [triAMPh](https://doi.org/10.64898/2026.05.23.727347) is an AMP prediction example involving association and similarity information.

### Count shared items and remove their IDs

For each row, connect the labels that appear together. X adds one connection between A and C. Y adds a second one. Z links B and C.

```text
A —— 2 —— C —— 1 —— B        D has no recorded neighbor
```

The **co-occurrence graph** says A and C share two items. The names X and Y are gone. One possible vector for A is the list of shared counts with A, B, C, D, setting self-links to zero. This gives `[0, 0, 2, 0]`. Again, C is A's closest companion under this definition, even though A and B share a genus.

[PepXML](https://doi.org/10.1093/bib/bbaf548) is an example of learning from label co-occurrence in AMP prediction. The count vector illustrates the information available before learning.

### Compare whole histories

Suppose we care what fraction of the combined history is shared. A's recorded items are {X, Y}. C's are {X, Y, Z}. Two are shared out of three distinct items, giving `2/3`. For B and C the score is `1/3`.

This particular calculation is called **Jaccard similarity**. If we add 97 extra records to C alone, A and C still share two items, but their score falls from `2/3` to `2/100`. A shared count and a normalized similarity answer different questions.

[AEPMA](https://doi.org/10.1093/bib/bbaf334) uses interaction-profile similarity in association prediction. Jaccard is our hand-calculable illustration of comparing histories. The paper uses its own similarity definitions.

**Why D matters.** D's empty history could mean nobody collected data on D. It would be a mistake to read the blank column as evidence that every association was investigated and ruled out.

## 3. What is a knowledge graph doing in KPPepGen?

Look at [Figure 1b and 1c](../papers/conditional/01-KPPepGen.pdf#page=3). The first panel shows statements. The second shows how the model learns from them.

### Read one arrow as a sentence

A **triple** has a subject, a named relationship and an object. These two triples make different claims.

```text
(A, belongs to, G)
(X, is recorded with, A)
```

A taxonomy could supply the first claim. We needed our archive for the second. The word *graph* by itself leaves open which kinds of evidence the model has seen.

KPPepGen has two stages of graph pretraining. The **Gene Ontology (GO) graph** contains biological concepts, relations among those concepts and annotations linking peptides to concepts. A concept can have multiple parents. A statement about a biological function does not, on its own, identify a target organism.

The **pathogen graph** has organism categories, group relationships and recorded peptide–organism associations. The organism vectors called *prompts* come from this second graph. This is why a KPPepGen prompt can reflect information that a taxonomic family tree alone would never contain.

### How can a model learn from a statement?

We can see the scoring idea with just our membership statement. Pretend the points sit on a number line and that the relation “belongs to” means “move 3 units right”. The numbers below illustrate a scoring rule called **TransE**.

```text
A sits at 2.   G sits at 5.   H sits at 9.
Starting at A and following “belongs to” lands at 2 + 3 = 5.

Recorded statement   A belongs to G      miss distance = |5 − 5| = 0
Altered statement    A belongs to H      miss distance = |5 − 9| = 4
```

A small distance means the numbers agree with the statement. If G were at 8 instead, the first miss would be 3. The learning objective rewards arrangements that give recorded statements small misses and the comparison statements large misses. Many statements share the same nodes, so changing one node can affect several scores.

In [KPPepGen's methods, p. 11, equations 1–2](../papers/conditional/01-KPPepGen.pdf#page=11), the entities have vectors. A text encoder reads class descriptions and a sequence encoder reads peptide nodes. **Projectors** are learned transformations that put their outputs into a common coordinate system, so the score can compare them. The model learns from the statements. The resulting vector for an organism is the prompt. The miss distance above is a score for one statement, a different output.

**Compare with PathoMIC.** In the [PathoMIC example](organism-representations.md#4-what-pathomic-actually-did), the central calculation mixed neighboring node values. Here we scored whether a named relation takes us near the right endpoint. A knowledge graph can be used without the particular GNN operation we studied.

The [release inventory](../organism_comparison/kppepgen-release.md) distinguishes the starting text vectors, learned weights and final prompts. The numeric example here illustrates the paper. It does not reproduce a released prompt.

## 4. Could an edge mean something else again?

Imagine a catalog that lists A and C in habitat M. Drawing `A — M — C` preserves the reason they are connected. With columns for habitats M and N, a record for M alone gives A the code `[1, 0]`. A catalog can also include measured traits and taxonomy as separately named relations. [KG-Microbe](https://pmc.ncbi.nlm.nih.gov/articles/PMC13536490/) is a microbial knowledge resource of this kind.

A sample survey answers a different question. If two samples list {A, C} and {B, C}, then C occurs next to both A and B. A model can learn from those groupings in much the same way the walker learned from lists of names. [Decoding the language of microbiomes](https://doi.org/10.1371/journal.pcbi.1007859) uses shared sample context.

An **interaction** is a stronger claim. A survey could repeatedly find A and C together simply because both occur in M. To claim one affects the other requires additional evidence. [Khatbane et al.](https://doi.org/10.1038/s41598-025-27591-9) study measured ecological interactions.

## 5. Where could the answer accidentally enter the input?

Imagine a quiz asks whether X was recorded with C. Someone hides that cell but hands us the old graph. The edge X–C still contains the answer. Even if they remove that edge, a previously computed total for C may still count X. This is **information leakage** through a derived quantity.

The family tree makes no claim about X. An embedding learned from an earlier archive might. Freezing that embedding today only prevents it from changing today. It says nothing about what the earlier archive contained.

This is a reason to distinguish an overlap in source records from proof of leakage in a specific experiment. The [project's overlap notes](../organism_comparison/kppepgen-overlap.md) explain what can and cannot be inferred about the released material.

[Continue to text, sequence and other inputs](organism-evidence.md) · [Return to the first chapter](organism-representations.md)
