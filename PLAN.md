# Legion Sort

## Idea

Build a personality sorting system that matches users to Warhammer 40K Space Marine legions using embedding similarity.

## Hypothesis

Legion-associated text (lore wikis, Reddit discussions, fan analysis) will naturally cluster in embedding space by legion. Users can be matched by embedding their responses and finding the closest legion distribution.

## Proof of Concept

Test whether legion text actually separates in embedding space.

1. **Collect text** for 2-3 psychologically distinct legions (e.g., Iron Warriors, Emperor's Children, Salamanders)
   - Sources: Lexicanum, 40K Fandom wiki, r/40klore posts

2. **Process** into chunks, embed them

3. **Analyze** — visualize clusters, measure separation quantitatively

If clusters form → proceed to user matching pipeline.
If not → diagnose (embedding model? source text? need fine-tuning?).

## End Goal

An interactive experience where users answer questions / have conversations, their responses get embedded, and they're matched to a legion (and eventually rank) based on distribution similarity.

## Constraints

- Let the embedding space discover what matters—avoid hand-coding personality dimensions
- Prioritize engagement and accuracy in the final product
