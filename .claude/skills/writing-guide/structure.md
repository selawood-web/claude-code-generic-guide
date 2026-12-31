# Structure, format and length

Part of the writing-guide skill, version 1.1. Generated, so do not edit it here.

## 3. Structure rules

### S1. Answer four questions in the first 100 words

The questions are: What is this? Who is it for? What changes, or what do we recommend? What do we need from the reader? This is also the usual order. A document that asks for money or for a decision may start with the request.

- **Why:** Many readers stop after the opening, and the ones who continue need a frame for what follows.
- **Before:** The kitchen industry has changed greatly in recent years. Many companies are looking for new solutions, and technology plays a growing role.
- **After:** This document specifies automatic price updates for kitchen designers. Today a designer recalculates the price by hand after every change to the plan. With this feature, the price follows the plan. Please approve the rounding rule in section 5 by 14 January.

### S2. State what is in and what is out before the first detail

In a specification, list at least three things that a reader might expect and will not find. A business plan does not need such a list.

- **Why:** Readers fill a gap with their own expectation, and the disagreement appears only after the work is done.
- **Before:** This document covers pricing and related topics.
- **After:** This document covers the prices of cabinets, fronts and hardware. It does not cover installation, delivery or dealer discounts.

### S3. Divide each level on one basis, and name the basis

The parts of one level are of the same kind, do not overlap, and together cover the whole scope.

- **Why:** When the basis is clear, the reader can guess where to find a detail, and the writer can see what is missing.
- **Before:** 1. Ordering. 2. The mobile app. 3. The production manager. 4. Errors. (A step, a product, a person and a problem.)
- **After:** This document follows an order through the workshop: 1. Ordering. 2. Cutting. 3. Assembly. 4. Delivery.

### S4. Choose the order from the kind of subject

| Subject | Order of the parts |
|---|---|
| A process or a procedure | By time, from the first step to the last |
| Screens that people work with | By the user's tasks, from the most common to the rarest |
| A system that keeps records | By record: customer, then order, then item |
| Several independent modules | One example that passes through all of them, then a section for each |
| Calculations and rules | By dependency, so that a rule comes after the rules it uses |
| A decision | Recommendation, reasons, options, cost, risk |

Inside every part, put the general before the particular and the normal case before the exception.

- **Why:** The reader meets each thing only after the things needed to understand it.
- **Before:** If the supplier is closed, the order waits for the next working day. Orders go out at 14:00.
- **After:** Orders go to the supplier every day at 14:00. If the supplier is closed, the order waits for the next working day.

### S5. Write headings that carry the content

A person who reads only the headings can say what the document covers. Use no more than three levels. The fixed names in the templates, such as "Summary" and "Scope", may stay.

- **Why:** Readers use headings to decide where to read, and a general heading gives them nothing to decide by.
- **Before:** General. Pricing. Additional information.
- **After:** How the price is built. When the price changes. Who may override the price.

### S6. Put the conclusion of a section in its first sentence

The first sentences of all the sections, read in a row, form a summary of the document. There are two exceptions. A procedure opens with any warning the reader needs before starting, and bad news may open with one sentence of context.

- **Why:** The reader understands the evidence faster when they know what it proves.
- **Before:** We contacted three suppliers, compared their prices and visited two of them. After discussion, we decided on supplier B.
- **After:** We recommend supplier B, the only one of the three that delivers within five days. Its price is 6% higher.

### S7. Build every subtopic in the same order

| Place | Content | Form |
|---|---|---|
| 1 | What it is and whom it serves | One or two sentences |
| 2 | The rules or the facts | One statement each, numbered in a specification |
| 3 | Limits and exceptions | Directly under the rule they limit |
| 4 | An example | One case with real values, from start to end |
| 5 | The reason | A line that starts with "Why:", or "הסיבה:" in Hebrew |
| 6 | How it is checked | A test or a measure |
| 7 | What is still open | The question, who answers it, and by when |

Skip a place that has nothing to say, and keep the order of the others. An explanation that the reader needs in order to understand a rule comes before the rule. An explanation that justifies the rule comes in place 5.

- **Why:** After one subtopic, the reader knows where to look in all the others.
- **Before:** Because customers sometimes change their minds, and last month one of them changed the color twice, prices should be locked at some point, though not for dealers.
- **After:** The price locks when the customer signs the quote. Exception: a dealer may change it until cutting starts. Example: a customer signs on 3 March for ₪52,000, and a color change on 5 March opens a new quote. Why: the workshop orders the boards on the day of signing.

### S8. Write each requirement as one statement that can be tested

A requirement has an ID, one actor and one action. Add a limit wherever size, time or quantity matters. Replace "easy", "fast", "appropriate" and "etc." with a number or a full list. An ID is never reused, even after its requirement is deleted.

- **Why:** The developer, the tester and the customer must reach the same answer to "Is it done?"
- **Before:** The system should be fast and easy to use, and should support exporting.
- **After:** R12. The system must open a plan of up to 60 cabinets within 3 seconds. R13. The system must let the designer export the cutting list as a CSV file.

### S9. Define a professional term where it first appears

Name the family the thing belongs to, and then what makes it different. One definition is enough. After it, use only the defined term.

- **Why:** The reader does not stop to look a term up. They guess, and the guess stays with them.
- **Before:** Check the reveal before release.
- **After:** Before release, check the reveal, which is the visible gap between two closed fronts.

## 6. Format rules

### F1. Let the content choose the format

| Content | Format |
|---|---|
| Reasons, an argument, a link between facts | Paragraph |
| One or two items | A sentence |
| Three or more parallel items in no fixed order, each longer than two or three words | Bulleted list |
| Actions in order, or items that people will cite | Numbered list |
| Two or more items compared on two or more points | Table |
| Position, size, branches, or who is connected to whom | Drawing or diagram |
| Change over time, or parts of a whole | Chart |

- **Why:** Each format shows one kind of relation. A list, for example, drops the word "because".
- **Before:** • New supplier • Boards arrive later • Cutting moved
- **After:** The new supplier delivers a day later, so we moved cutting from Sunday to Monday.

### F2. Introduce a list with a full sentence, and build its items alike

All the items start with the same kind of word. A list of more than seven items is split into groups or becomes a table.

- **Why:** The first sentence says what the items share, and a matching form lets the reader compare them.
- **Before:** The screen: • shows orders • filtering by date • you can also print
- **After:** The manager can do three things on this screen: • see the open orders • filter them by date • print the list

### F3. Say above a comparison or a table of figures what the reader should see in it

Put units in the header. Leave no empty cell among the figures: write "no data" or "not applicable". Keep explanations in the text and only short entries in the cells. A table that people only look things up in, such as a glossary, needs a heading and nothing more.

- **Why:** A table shows values and leaves the conclusion to the reader, who may draw a different one.
- **Before:** Table 2: Suppliers.
- **After:** Supplier B is the only one that delivers within a week.

| Supplier | Price (₪ per m²) | Delivery (days) |
|---|---|---|
| A | 118 | 12 |
| B | 125 | 5 |
| C | no data | 9 |

### F4. Draw when the reader would otherwise have to draw

One diagram carries one message, and its caption states that message. The labels use the same terms as the text. The text also states every fact that a decision depends on.

- **Why:** Words describe a branch or a position slowly, while a diagram without a message leaves the reader searching.
- **Before:** Figure 3: Order process.
- **After:** Figure 3. An order waits twice: for the customer's approval and for the boards.

### F5. Set the direction of a Hebrew document from right to left

The text, the table columns and the steps of a process run from right to left. Do not mirror numbers, code, photographs, kitchen plans, elevations or charts of measured data. After saving, look at every line that mixes Hebrew with Latin letters or numbers.

- **Why:** Mixed lines can change their order on screen, and a mirrored kitchen plan describes a different kitchen.
- **Before:** The line is set from left to right, so it starts at the wrong end:

<div dir="ltr">

MDF הוא החומר של הגוף, והעובי שלו 18 מ"מ.

</div>

- **After:** The same line, set from right to left:

<div dir="rtl">

MDF הוא החומר של הגוף, והעובי שלו 18 מ"מ.

</div>

## 7. Brevity rules

### B1. Test each detail with three questions

If the detail were removed, could the reader decide or act wrongly? Would they be unable to check a claim? Would they have to ask?

| Answer | What to do |
|---|---|
| Yes to at least one, for most readers | Keep it in the text |
| Yes, but only for some readers | Move it to an appendix, or link to it |
| No to all three | Cut it |

- **Why:** "Is it interesting?" keeps everything. These questions keep what somebody will use.
- **Before:** The hinge, which was chosen after a long discussion and is also available in black, opens to 110 degrees, so the door needs 40 mm of free space beside the wall.
- **After:** The hinge opens to 110 degrees, so the door needs 40 mm of free space beside the wall.

### B2. Delete every sentence that would fit any other document

- **Why:** A sentence that is true of every project tells the reader nothing about this one.
- **Before:** Quality and service are at the center of everything we do.
- **After:** We replace a damaged front within 10 working days.

### B3. Say it once, in one word

Cut pairs that mean the same thing, such as "each and every". Cut words that only add force, such as "very" and "completely". Cut a closing sentence that repeats the paragraph.

- **Why:** A reader who meets two words looks for two meanings.
- **Before:** Each and every measurement must be completely checked and verified.
- **After:** The installer checks every measurement.

### B4. Keep to the length limits

| Unit | Limit |
|---|---|
| Opening paragraph | 100 words |
| Summary of a document | One page |
| Paragraph | Five sentences and 150 words, whichever comes first |
| Subtopic, without its tables | One page |

- **Why:** Reaching a limit is a sign that the unit holds more than one idea.
- **Before:** One paragraph of nine sentences covers price, delivery and warranty.
- **After:** Three paragraphs, one for each subject.
