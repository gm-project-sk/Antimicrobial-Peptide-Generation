# How does an organism become a vector?

**Why could PathoMIC replace the text about each organism with random numbers and still get almost the same prediction error?**

We can work this out with four made-up species and a handful of numbers. Along the way we will calculate an embedding by hand, change one input and see which answers change. The arithmetic is invented for teaching. The paper's actual results appear at the end.

**Jump to a paper** · [PathoMIC](#4-what-pathomic-actually-did) · [KPPepGen](organism-graphs.md#3-what-is-a-knowledge-graph-doing-in-kppepgen) · [AMPHORA](organism-evidence.md#5-what-does-multimodal-alignment-do-in-amphora) · [Full paper index](organism-representations-reference.md)

## Meet the four species

Imagine that A, B, C and D are the **target species** in a dataset. The target is the organism against which an observation was made. Which organism originally produced the peptide is a separate question.

A **genus** groups related species. A **family** groups related genera. Here is everything we know about these four species so far.

```text
               family F
               /      \
          genus G    genus H
           /   \      /   \
          A     B    C     D
```

Keep asking one question as we change the representation. **What, if anything, tells the model that A is more closely related to B than to C?**

An embedding is the list of numbers the model uses to represent one object. In a table with one row per species, A's row is A's embedding. A row of length 768 simply has 768 numbers. Sometimes we know what each number means. Sometimes we only know how the numbers were learned.

## 1. What if we only give the model a name?

### A fixed code for each species

Suppose the input is just the letter B. We write the four possible names across the top of a sheet and put a 1 under the name we received.

```text
Columns      A  B  C  D
Input A     [1, 0, 0, 0]
Input B     [0, 1, 0, 0]
Input C     [0, 0, 1, 0]
Input D     [0, 0, 0, 1]
```

This is **one-hot encoding**. We can recover the name perfectly by looking for the 1.

Now compare A with B. The first two entries differ. Compare A with C. Again, two entries differ. **Every other species is equally different from A under this code.** The fact that A and B share a parent is missing from the input.

[BioAMPify, PDF p. 6](../papers/conditional/03-BioAMPify.pdf#page=6) is a generation example of encoding the target identity this way.

### A learned row for each species

Now imagine a second table. Each species has a row of numbers whose values can change as the model learns. Two numbers per row are enough for our example.

```text
A    [2, 1]
B    [8, 4]
C    [3, 7]
D    [7, 2]
```

When the input is B, the model takes the second row, `[8, 4]`. This operation is an **embedding lookup**. It involves no search through descriptions or family trees.

**Where did 8 and 4 come from?** Imagine the table was initialized with arbitrary values. To show how learning can affect one of them, give a toy model a very simple job. It reads B's first number as its estimate of a score. The correct score in one example is 6.

1. The estimate is 8. The squared error is `(8 − 6)² = 4`.
2. A learning step that moves the estimate halfway toward 6 changes the first number to 7.
3. B's row is now `[7, 4]`. The next lookup for B returns this updated row. Its squared error on the same example is now 1.

In this tiny model only the first number contributed to the error. A larger neural network can use many entries at once. The calculation that traces how each entry affected the error is called **backpropagation**.

The row can eventually reflect patterns in the examples involving B. If the training records contain evidence that A and B behave similarly, the model could learn to use them similarly. It has never been handed their family tree. A new species E with no training examples would have no learned row of its own.

[AMPGAN v3](https://arxiv.org/html/2606.17127v1) is a generation example with learned species embeddings.

### Are one-hot and a lookup two different experiments?

Suppose the first thing the model does with a one-hot code is multiply it by the original table above. For B, multiply each row by the corresponding entry of B's code and add.

```text
0 × [2, 1] + 1 × [8, 4] + 0 × [3, 7] + 0 × [7, 2] = [8, 4]
```

That is exactly the row the lookup returned. If both versions train the same table, they can implement the same function. The interesting change comes when one version receives **additional information**, such as a shared parent.

## 2. How can we give A and B something in common?

Start again with the tree. This time the two columns mean “belongs to G” and “belongs to H”.

```text
             G  H
A and B     [1, 0]
C and D     [0, 1]
```

We gained a relationship and lost a distinction. Looking at `[1, 0]`, we know the genus but cannot recover whether we started with A or B.

Can we have both? Append the original species code to the genus code. The vertical line just separates the two parts.

```text
             G  H     A  B  C  D
A           [1, 0  |  1, 0, 0, 0]
B           [1, 0  |  0, 1, 0, 0]
C           [0, 1  |  0, 0, 1, 0]
D           [0, 1  |  0, 0, 0, 1]
```

A and B now differ in two positions. A and C differ in four. We have represented the hierarchy without training anything. Adding a family column would give everyone a 1, so it would add no information for distinguishing these four species.

This is an **ancestor indicator** representation. A **multi-hot** code uses the same idea of several active columns, but the columns can mean any set of labels. In [AMPGAN v2, Figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8281497/), the flags describe recorded target groups for a peptide. Several flags can be on because the record can mention several groups. That vector describes the coverage of the record.

**What about strains?** If A1 and A2 are two strains within A, they follow exactly the same path down to A. Every code above gives them the same result. A downstream model seeing only that code has no way to distinguish them.

## 3. How does a graph neural network use the same tree?

A graph neural network, or **GNN**, gives each point in the tree a current value. A point is called a **node**. One layer lets nodes use values from their neighbors to calculate new ones. The passing of information along a connection is often called **message passing**.

Let's calculate one round. We will use just one number per node, so that distance is as simple as subtracting two numbers. This is a fresh example. The numbers have no biological meaning.

```text
                  F = 0
                 /     \
            G = 10     H = −10
             /  \        /  \
          A = 2  B = 8  C = 3  D = 7
```

**Before any messages.** A is at 2 and C is at 3. They are 1 unit apart. B is at 8, so A and B are 6 units apart. The starting numbers make C look much closer to A.

**One round.** For each species, take the average of its own number and its parent's number. Use the original numbers for every calculation.

```text
A receives  10 from G      (2 + 10) / 2 =  6
B receives  10 from G      (8 + 10) / 2 =  9
C receives −10 from H      (3 − 10) / 2 = −3.5
D receives −10 from H      (7 − 10) / 2 = −1.5
```

**Read the result.** A and B are now 3 units apart. A and C are 9.5 units apart. B has become A's nearest neighbor. The only reason A received the same extra number as B was the edge connecting each of them to G.

Where does learning enter? We chose to give self and parent equal weight. A learnable layer can transform the incoming numbers using weights shared across the graph. If a layer learned to ignore the parent entirely, A would keep its original 2. If it kept only the parent, A and B would both become 10. Those two extremes explain why the balance matters.

**Try changing one connection.** Keep every number fixed and move B under H. B becomes `(8 − 10) / 2 = −1`. The same starting ID now produces a different answer. This is what it means for the representation to depend on the graph.

**Would this happen with any random numbers?** Restore B under G. Now change only H's starting number from −10 to 9. C becomes `(3 + 9) / 2 = 6`, exactly the same as A, despite belonging to a different genus. So the tree creates a way for relatives to share information. It cannot guarantee that relatives always end up closest.

One detail does hold for every choice of G's value in this averaging example. A and B always receive the same parent contribution. When we subtract their new values, that contribution cancels. Their distance is always half their original distance. The distance between A and C also depends on the difference between G and H. This is the part that changes with the draw.

## 4. What PathoMIC actually did

Open [Figure 3 on page 4](../papers/organism-studies/07-PathoMIC.pdf#page=4). Panel **a** shows the tree. Panel **b** shows how a description becomes a vector. [Section 4.2 on page 5](../papers/organism-studies/07-PathoMIC.pdf#page=5) explains which parts each model uses.

PathoMIC predicts a numerical measurement called MIC, or minimum inhibitory concentration. The authors compare different ways of telling a predictor which organism a measurement concerns. This is a prediction study. Its results cannot establish how well a generator works.

### SP — start with a paragraph

1. The input for A is a description of A from Wikipedia. A pretrained language model called PubMedBERT reads it and gives each piece of text a list of 768 numbers.
2. The authors average corresponding entries over the pieces. They rescale all 768 numbers by the same factor so their squares add up to 1. Now A has **one fixed list of 768 numbers**. [A smaller example shows every calculation](organism-evidence.md#1-how-does-a-paragraph-become-one-vector).
3. A small trainable network called an **adapter** converts that list into 128 numbers. Prediction errors can change the adapter while the original 768 numbers stay fixed.

SP reads the description directly. A paragraph can itself mention A's genus, so some ancestry information may already be available.

### GNN — put descriptions on the tree

1. A gets its description vector. Ancestors also get vectors, using text such as “genus G”. This supplies an initial value for every node.
2. Two graph convolution layers transform the node values using the graph. The starting vectors stay fixed while the layers learn. The paper uses a graph convolutional network with many coordinates and learned transformations. Our one-number average showed only the idea of sharing information.
3. For A, the model retrieves three updated vectors, one each for **A, G and F**. It puts them end to end and applies a learned transformation to produce **640 numbers**. For B it retrieves **B, G and F**.

Notice the second way information is shared. Even after the graph layers finish, A and B reuse the exact same G and F vectors in that last step. This operation is called the **hierarchical readout**.

### GNN-RI — replace the descriptions

Draw a random list for every node once. Store it. Every time A appears, use the same list for A. Every time G appears, use the same list for G.

The starting values no longer come from words. The graph, stable node identities, learned layers and shared ancestor vectors are all still available. In particular, A and B still retrieve the same G and F. This explains how GNN-RI can remain informative even though the starting numbers are arbitrary.

### Shuffle — break a different connection

Each column below is one training record. A and B identify which description the model receives. Each record's measured value stays fixed.

```text
Record                 1   2   3
Correct description    A   B   A
After one shuffle      B   A   A
```

There are still two A labels and one B label. Record 3 even kept its original label by chance. The descriptions themselves are unchanged, but their assignment to observations is disrupted. The paper shuffles the training column once in **SP**. Validation and test labels remain correct. No taxonomy edges are shuffled.

## 5. What did the results actually show?

**Question A. Does the embedding reveal the genus?** Pick one species. Find the closest other organism vector. Give one point if they share a genus and zero otherwise. For A in our tree, we score 1 if B is closest and 0 if C or D is closest.

For our single numbers we measured distance by subtraction. For the paper's vectors, imagine each list as an arrow. **Cosine distance** is smallest when two arrows point in the same direction.

Among 282 names with a same-genus neighbor, the nearest neighbor shared the genus **99.65%** of the time for GNN, **97.87%** for GNN-RI and **79.79%** for SP. The dots in [Figure 5](../papers/organism-studies/07-PathoMIC.pdf#page=12) are a picture of the results. The percentages were measured before reducing the vectors to two plotting coordinates, as [Appendix A](../papers/organism-studies/07-PathoMIC.pdf#page=11) explains.

**Question B. How close were the predictions to the recorded measurements?** The authors worked on a logarithmic scale, squared each prediction error and averaged the squares. A smaller mean squared error (MSE) is better. In [Table 2](../papers/organism-studies/07-PathoMIC.pdf#page=8), the ranking changes with the evaluation setting.

| Setting | SP | GNN | GNN-RI |
|---|---:|---:|---:|
| Few-shot, with training examples for the target | **0.1528** | 0.1675 | 0.1677 |
| Zero-shot, with no training examples for the target | 0.4442 | **0.4118** | 0.4249 |

In the first row, changing the GNN's starting features shifted the reported mean by just 0.0002. For comparison, both GNN variants had a standard deviation of 0.0060 across three runs. SP had the lowest mean error despite its lower genus score. In the second row, the GNN had the lowest mean of these three.

**What can we conclude?** The GNN variants made it easy to recover genus. In the few-shot comparison the semantic starting features made little observable difference to GNN prediction error. Finding relatives and predicting a measurement are different jobs. And because both GNN variants kept the real tree and stable IDs, this comparison cannot tell us how much of their performance came from the tree alone.

## Where to go next

- [How can one tree give several embeddings? Why is KPPepGen different?](organism-graphs.md) Work through distances, random walks and scoring a statement in a knowledge graph.
- [How do text, sequence, protein, trait and example data become numbers?](organism-evidence.md) Follow the calculations, then read the AMPHORA diagram.
- [Paper index and comparison tables](organism-representations-reference.md) Look up the original papers, the distinction between prediction and generation, and the project audits.
