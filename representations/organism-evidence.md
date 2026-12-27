# What can an embedding tell us beyond the species name?

[Start with identities and PathoMIC](organism-representations.md) · [Trees and knowledge graphs](organism-graphs.md) · [Paper index](organism-representations-reference.md)

Imagine two records called A1 and A2. Both refer to strains of the fictional species A. Our species lookup returns the same row for both. **Could another input tell them apart?**

Keep track of what the model actually reads. If someone attaches the very same paragraph to both records, even the best deterministic text encoder gives both records the same vector. If the descriptions differ, we can ask whether the calculation preserves that difference.

[Projectors](#what-does-a-projector-learn) · [Sequence](#2-how-can-a-long-sequence-become-a-vector) · [Proteins and traits](#3-what-if-we-have-proteins-or-measured-traits) · [Previous observations](#4-how-can-previous-observations-represent-an-organism) · [AMPHORA](#5-what-does-multimodal-alignment-do-in-amphora)

## 1. How does a paragraph become one vector?

Suppose A's description is “A inhabits marshes”. We need one list of numbers for the entire sentence. The hard part is that the next description might be a hundred words long.

### Read the pieces

A language model first breaks text into pieces called **tokens**. A token can be a whole word or part of one. For simplicity, let each word here be one token.

The model gives each token a vector. How does it choose the numbers? A model such as PubMedBERT has practiced inferring missing pieces of text from surrounding words. In a sentence like “A inhabits ___”, the surrounding words give clues about what might fit. During that earlier training the model learned numerical features that help it use context. The same word can receive different numbers in different sentences.

Imagine we could inspect two coordinates per token. These numbers are fictional outputs of the text encoder.

```text
A           [2, 0]
inhabits    [0, 3]
marshes     [1, 1]
```

### Average one column at a time

The first coordinates average to `(2 + 0 + 1) / 3 = 1`. The second coordinates average to `(0 + 3 + 1) / 3 = 4/3`. Our entire sentence is now represented by `[1, 4/3]`.

This operation is called **mean pooling**. Ten tokens would still give two output numbers. The number of tokens changes how many terms go into the average.

### Make the length comparable

Treat the two numbers as the horizontal and vertical components of an arrow. Its length is `√(1² + (4/3)²) = 5/3`. Divide both entries by that length.

```text
[1, 4/3] ÷ (5/3) = [0.6, 0.8]
```

The arrow still points in the same direction. Its length is now 1 because `0.6² + 0.8² = 1`. This is **L2 normalization**. It leaves two coordinates in the vector.

### What does a projector learn?

Imagine a small module that takes the two numbers and gives one number back. Call the inputs x and y. Suppose it currently uses the rule `x + y`.

```text
A    [0.6, 0.8] → 0.6 + 0.8 = 1.4
B    [0.8, 0.6] → 0.8 + 0.6 = 1.4
```

The input vectors differ, but the output hides that difference. Suppose the downstream task benefits from distinguishing them and learning changes the rule to `2x + y`.

```text
A    [0.6, 0.8] → 2 × 0.6 + 0.8 = 2.0
B    [0.8, 0.6] → 2 × 0.8 + 0.6 = 2.2
```

The original vectors are identical to what they were before. Only the projector's weights changed. That is how a **frozen text encoder** can coexist with a **learned representation**.

[PathoMIC, Figure 3b and Section 4.2](../papers/organism-studies/07-PathoMIC.pdf#page=5) does this on a larger scale. Its SP adapter uses several operations to map 768 input numbers to 128. The two rules above are deliberately simpler.

### Which text went into the model?

Read the following versions of A's description in order. Each gives the encoder different evidence.

1. **A name.** Imagine the names “G alpha” and “G beta”. Even before reading a description, a language model can see that both contain G. An opaque ID like 173 would hide that shared word. [AMPBench-MT, Table 4](https://arxiv.org/pdf/2607.25518#page=15) includes species strings in prediction experiments.
2. **A name and rank.** “Genus G” tells us what sort of thing G is. This is useful when the inputs include both groups and individual species. PathoMIC uses such phrases for higher nodes in the tree.
3. **A paragraph.** “A belongs to genus G and inhabits marshes” supplies two clues. A may resemble B because of genus and C because C also inhabits marshes. PathoMIC uses encyclopedia descriptions. A high text score alone cannot tell us which words mattered.
4. **A standardized record.** Every entry follows the same fields, for example “Group G. Habitat marsh. Record 17.” The consistent wording reduces differences in writing style. The unique record number can still identify the entry. [AMPHORA, p. 13](../papers/conditional/04-AMPHORA.pdf#page=13) uses standardized descriptions.
5. **A model-written description.** Another model produces the prose before the encoder sees it. A replacement like “this organism” can obscure the name while a distinctive sentence still gives its identity away. The prose can also contain errors or prior results. [ApexOracle, p. 9](../papers/graph-study/ApexOracle.pdf#page=9) describes how its text was collected.

## 2. How can a long sequence become a vector?

We will use made-up strings over the letters x and y. This keeps the arithmetic visible. The papers use biological sequences.

### Count short words

Let A1 have the string `xyxy` and A2 have `xyyx`. Each string contains two x's and two y's, so single-letter counts make them identical.

Now read two letters at a time, moving forward one place.

```text
A1    xyxy    →    xy, yx, xy
A2    xyyx    →    xy, yy, yx

Columns            xx  xy  yx  yy
A1 counts          [0,  2,  1,  0]
A2 counts          [0,  1,  1,  1]
```

That small change revealed a distinction. A1 contains `xy` twice. A2 contains `yy` once. Dividing each row by three gives frequencies, so entries describe proportions.

A word of length k is called a **k-mer**. Here k is 2. These counts preserve some local order. They still lose information. The strings `xyxxy` and `xxyxy` both have counts `[1, 2, 1, 0]` despite starting differently.

[AMP0, Section 2.2.2](https://arxiv.org/pdf/1911.06106#page=3) and [LLAMP](https://doi.org/10.1093/bib/bbaf343) are prediction examples of using sequence composition.

### Compare with a list of references

Change the question. Instead of “How often does xy occur?”, ask “How similar is this object to each reference?”

Take reference 1 to be `xyxy` and reference 2 to be `yyyy`. To make the calculation easy, count the proportion of matching positions in these four-letter strings.

```text
                reference 1     reference 2
A1   xyxy           4/4             2/4
A2   xyyx           2/4             2/4
```

A1's vector is `[1, 0.5]`. A2's vector is `[0.5, 0.5]`. Using only reference 2 would make them identical. In this representation, the choice of references determines which distinctions are visible.

The fraction of matching positions is a toy score. [Vishnepolsky et al.](https://doi.org/10.1093/bib/bbac233) study similarity and composition descriptors in AMP prediction.

### Read a marker or read a broader collection?

A **marker** is a particular region used to represent a larger object. Suppose only the first two letters of our examples are available. Both are `xy`. Any deterministic encoder given only those two identical letters must return the same result.

A marker is a choice of **which material is read**. Counting patterns and using a learned encoder are choices of **how to read it**. They are separate decisions. A related microbiome example is [16S rRNA sequence embeddings](https://doi.org/10.1371/journal.pcbi.1006721).

### Learn from context, then decide what to keep

A sequence language model learns to represent patterns in context. Think back to the text encoder. It transformed each piece of a sentence into numbers, taking other pieces into account. Here the pieces come from a sequence.

Suppose a long record has been represented by two parts. The encoder returns the following vectors for the parts.

```text
A1    [0, 4] and [4, 0]    →    average [2, 2]
A2    [2, 2] and [2, 2]    →    average [2, 2]
```

A1 contains two very different parts. A2 is uniform. **The encoder saw the difference. Averaging erased it.** A later model receiving only the mean cannot recover which collection produced it. Keeping both vectors preserves that distinction but leaves more information for the next model to process.

[AMPHORA, p. 13](../papers/conditional/04-AMPHORA.pdf#page=13) averages vectors from parts of a representative genome. [ApexOracle, Figure 2](../papers/graph-study/ApexOracle.pdf#page=4) represents genome fragments separately. This illustrates a design difference between the papers. Their results do not isolate the effect of pooling.

**A separate limitation comes earlier.** If A1 and A2 are both assigned the same representative genome, the two inputs were already identical before encoding. That is a different explanation for identical outputs.

## 3. What if we have proteins or measured traits?

### A checklist of protein families

Imagine three families of proteins labeled P, Q and R. A1 has two members of P and one of R. A2 has one member of P and one of R.

```text
Columns                 P  Q  R
A1 counts              [2, 0, 1]
A2 counts              [1, 0, 1]
A1 presence            [1, 0, 1]
A2 presence            [1, 0, 1]
```

A presence vector asks whether a family is represented at all. It deliberately forgets how many members there are. An entry such as “the second coordinate” has an exact meaning because we know the family order.

The [bacterial proteome foundation model study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13042016/) uses family inventories in its genome clustering analysis. That is one use of these inventories in genomics.

### A summary of individual protein vectors

A **proteome** is the collection of proteins associated with an organism. Imagine that each protein has its own vector. In A1 the three proteins receive `[2, 0]`, `[1, 0]` and `[0, 3]`. Their average is `[1, 1]`.

If A2 contains just the first and last, the average is `[1, 1.5]`. Our two strains looked identical in the presence checklist. They now look different because each individual protein contributed to the average.

A coordinate in this summary no longer corresponds to a named family. Its meaning depends on the encoder that supplied the protein vectors. [tsAMP](https://doi.org/10.3389/fmicb.2026.1842380) is an AMP prediction example using a strain-level summary of protein representations.

### A table of measured traits

Imagine a catalog with a yes/no trait. A1 has a measured “no”. A2 has a blank field. If both are written as 0, the model cannot recover the difference between “known to be absent” and “unknown”.

One way to illustrate that difference is to use two columns, `[value, was measured]`. A measured no reads `[0, 1]`. An unknown reads `[0, 0]`, with the first zero serving as a placeholder. A measured yes reads `[1, 1]`.

[Madin et al.](https://doi.org/10.1038/s41597-020-0497-4) distinguish strain records from species aggregates. The two-column example above illustrates missing information. It is independent of the paper's file format.

## 4. How can previous observations represent an organism?

Imagine a library with numbered reviews of collections A and B. Each review gives a score between 0 and 4. We know nothing else about the collections.

```text
A received scores 0 and 4.
B received scores 2 and 2.
```

**Count.** Both have two reviews. Count tells us how much attention each received. A well-studied collection can be recognizable simply because it has so many reviews.

**Mean.** Both average 2. If we have a vector for each review instead of a score, we can average each coordinate. For example, `[0, 1]` and `[4, 3]` give `[2, 2]`. This representative point is often called a **prototype**.

**Distribution.** Keep the actual scores and ask what a randomly selected review would say. A gives 0 half the time and 4 half the time. B always gives 2. A reviewer never actually gave A its average score. The distribution reveals disagreement that the prototype erased.

**History.** Imagine both collections have the same average and the same spread. If we also know who reviewed them, we can ask whether the same people reviewed both. That takes us back to the [graph of shared items](organism-graphs.md#2-keep-the-species-fixed-and-change-the-meaning-of-a-connection).

Three places to recognize these ideas in papers are worth distinguishing.

- [AMPBench-MT, Table 4](https://arxiv.org/pdf/2607.25518#page=15) includes simple statistical predictors. They help show how much a dataset summary can explain.
- [KPPepGen, Figure 3c](../papers/conditional/01-KPPepGen.pdf#page=6) includes an average of training-example embeddings as one representation alongside text and graph prompts. The plotted score asks how often the recorded label ranks first.
- [OmegAMP, p. 5](../papers/conditional/02-OmegAMP.pdf#page=5) describes subset conditioning. It retains a collection of property vectors from examples. The target group determines which examples belong to the collection. There need be no permanent vector labeled A.

If a completely new collection has zero reviews, the mean of its reviews is undefined. A name or a description could still be available. This difference explains why it matters whether “unseen” means no past observations or no information of any kind.

## 5. What does multimodal alignment do in AMPHORA?

A **modality** is one kind of input. Suppose a description and a sequence both refer to A. The text encoder returns `[1, 0]` for A and `[0, 1]` for B. The sequence encoder returns the reverse.

```text
                  Text         Sequence
A                [1, 0]         [0, 1]
B                [0, 1]         [1, 0]
```

Both encoders distinguish A and B perfectly. Both use two numbers. Yet A's text vector is identical to **B's** sequence vector. Matching vectors by their raw numbers produces the wrong pairs.

### Putting both inputs side by side

**Concatenation** just joins lists. For A, it gives `[1, 0, 0, 1]`. For B it gives `[0, 1, 1, 0]`. A later network can learn how to use each half. No one has required coordinate 1 of the text vector to mean the same thing as coordinate 1 of the sequence vector.

### Teaching the two encoders' outputs to agree

An **alignment** objective rewards agreement between representations that belong together. In this example a projector could learn to swap the two coordinates on the sequence side.

```text
                          Sequence after
             Text         swapping coordinates
A           [1, 0]              [1, 0]
B           [0, 1]              [0, 1]
```

Now a comparison across the two sources works. Why also compare with other records? If every input became `[1, 0]`, every matching pair would agree perfectly, but every mismatched pair would agree too. A **contrastive** objective rewards a correct match *relative to alternatives*. The constant answer would fail to distinguish them.

### Read the paper's diagram

Open [AMPHORA, Figure 1b](../papers/conditional/04-AMPHORA.pdf#page=9). The hand calculation used two sources and one exact match per record. The paper has three sources in Stage 1 and defines several kinds of related records.

1. On [page 13](../papers/conditional/04-AMPHORA.pdf#page=13), a description produces 1,024 numbers and the pooled representative genome produces 2,560. Separate adapters map them to 256 numbers each.
2. [Page 14](../papers/conditional/04-AMPHORA.pdf#page=14) describes alignment with a third representation, the peptide. The comparison objective teaches the projections what should count as related. Simply giving them the same width could never do this by itself.
3. Stage 2 and Stage 3 have other jobs. Stage 2 learns a compact sequence representation. Stage 3 learns an **unconditional** model over that representation. The organism inputs return in Stage 4. This is why the arrows in the diagram are easier to read by following one source at a time.

An aligned vector can still contain information shared across sources, such as identity. If removing one source barely changes a result, a second source may already contain the same clue. Another possibility is that the model ignored the first source. A single score cannot distinguish those explanations.

## 6. Can a paper be organism-specific without an organism embedding?

Imagine a document system with one folder for A and one for B. There are several places where the letter A might matter.

- A single model might receive A as an input. Then we can point to A's row or the output of its encoder.
- A dispatcher might select a separate model associated with A. The selected model itself never reads the letter. [Zhao et al.](../papers/graph-study/Pathogen-targeted.pdf#page=8) describe separate generators. [AMP-RL](../papers/05-AMP-RL.pdf#page=4) uses target-specific sets of adapter weights, small parts of a larger model.
- One model might always answer the same question about A. A yes/no label changes the requested property, but there is no choice between A and B. [HydrAMP](https://doi.org/10.1038/s41467-023-36994-z) illustrates this distinction.
- The name might only reach a later scoring model. That model can sort the same list of results differently for A and B. [AMP-Diffusion](../papers/09-AMP-Diffusion.pdf#page=10) illustrates why it matters which component receives the target.

A useful check when reading a diagram is to cover every box except the one you are studying. **If the label changes from A to B, which input to this box actually changes?** The answer may be a vector, the selected weights, or nothing at all.

[Return to PathoMIC](organism-representations.md) · [Read the graph examples](organism-graphs.md) · [Look up a paper](organism-representations-reference.md)
