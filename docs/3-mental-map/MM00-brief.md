# Populate: Mental Map Brief

## 1. What Populate is
An ideation map: the user's brain in front of them. They can think of ideas and see them, or learn new concepts and connect them to what they already know.

Studying is a major use, and it needs a source document. The study goal is very fast reading with deep understanding.

Parts of Populate:
1. Content provider: book reader and text-to-speech
2. LLM: Google Vertex (chosen as a free option; confirm current limits and cost)
3. Mental map (the next feature)
4. Tracker

## 2. Problem
- Knowing a concept exists is only knowledge. People forget, because memory depends on frequency and emotion.
- Understanding makes knowledge easier to learn and apply.
- Organising concepts is draining and happens subconsciously.
- Large amounts of text make reading feel unrewarding.

Populate turns this hidden activity into a visible, interactive adventure.

## 3. What a concept is made of
| Part | Meaning |
|---|---|
| Identity | Its definition |
| Attributes | The qualities that make up the identity |
| Aspects | Smaller concepts within it, with no depth limit |
| Behaviour | Factual statements, properties, pros and cons, lists, points |
| Purpose | What it does, represents or identifies |

Study material has a subject matter, which contains concepts. Each aspect can have its own identity, attributes, aspects, behaviour and purpose.

Example: statistics is the science of collecting, organising, analysing, interpreting and presenting data.
- Attributes: collecting, organising, analysing, interpreting, presenting
- Aspects: descriptive statistics, quantitative, qualitative

## 4. Understanding
Identify a concept, its aspects, attributes, behaviour and purpose, and anchor them visually to familiar things.

## 5. The six learning processes
1. **Identify:** meet the concept and get its formal definition.
2. **Componentialise:** take out and inspect its attributes.
3. **Anchor:** turn a formal attribute into familiar words, sentences or everyday scenarios.
4. **Stack:** anchor all the unfamiliar attributes.
5. **Reconstruct:** replace the formal definition with the stacked anchors.
6. **Formalise:** translate the reconstruction back into the formal version.

The user goes back and forth until it sticks.

## 6. Flow
1. The user adds study material.
2. The AI agent identifies concepts, factual statements, lists and points. This work is hidden.
3. The agent holds a conversation with the user, using voice (Kokoro).
4. The user works through the six processes.
5. What happens in the conversation becomes part of the map.

## 7. The map
Like Google Maps: zoom from the whole world down to your own roof.

- **Empty by default.** A new account sees a bare, cloudy map with no content. The user populates it over time — nothing is pre-seeded.
- One map holds all subjects (physics, maths, English).
- The biggest concepts are the most visible, even above moving clouds.
- Zooming in reveals detail, down to the smallest factual statement.
- Concepts have borders and are linked by lines.
- Water or mountain ranges show isolated concepts.
- Similar concepts in different subjects are still linked.
- First version: coloured buttons.
- Later: images the user already knows, for both formal and reconstructed versions.

### Map UI shell
| Element | Where | What |
|---|---|---|
| Hamburger menu | Top left, next to "Mental Map" title | Dropdown: Book Reader · Topics (highest-level node) · Recent topics · AI assistant chat · Activities · Tracker |
| Search bar | Top right | Find topics/concepts on the map |
| Chat input pill | Bottom centre | Type to the AI assistant from inside the map |

## 8. Open questions — answered by user 12-23
- **How does an idea with no source document get onto the map?** The user creates it manually. First topic will be **Populate** itself — the user ideates directly on the map.
- **What decides that a concept is "big"?** Node type. **Topics** is the biggest level; everything else gets smaller from there.
- **Can the user edit or correct what the AI puts on the map?** Yes — user creates nodes by hand for now. AI hidden parts (Identity, Attributes, Aspects, Behaviour, Purpose) exist in the model, but the user fills them in themselves for now.
- **What shows that a concept has been understood?** Not decided yet.
- **What is the smallest first version?** Circles with words in them. No SVGs.

### M4: manual population (user's build flow)
1. Create the top-level **Populate** topic.
2. Inside it, list the concepts of the idea.
3. Expand and relate them.
4. Keep improving as the idea grows.

**AI organise:** a future hamburger item that arranges everything on the map into an order.

## 9. Instruction to the agent
Follow AGENTS.md. Start in plan mode. Record the plan in CBC PEDIGREE.md only after the user approves.
