# Judge Q&A bank

Short answers, three sentences at most. Each cites where the fact comes from:
`F`, `L`, `R` and `A` rows are in [facts.md](facts.md); **[R]** is
[research/RESULTS.md](research/RESULTS.md). Say an estimate is an estimate.
Never name a person, college or city of study.

## 1. Problem and relevance

**Why does this matter to a small business?**
Since 2022 a buyer gets input tax credit only on invoices its supplier has reported, and the credit shows up in GSTR-2B (L1). If the owner does not catch a mismatch before 30 November of the next year, the credit is gone for good (L2). For a business on thin working capital, that is lost cash, and MSMEs name credit friction among their top worries (R1).

**Isn't this the accountant's job?**
It is, for businesses that can pay one: monthly return filing costs ₹500 to ₹5,000 (F7). Many small owners pay nothing and check nothing. Pocket CA gives them the check, and it also gives accountants a partner plan instead of replacing them.

**What changed recently that makes this urgent?**
The Invoice Management System went live on the GST portal on 1 October 2024 (L4). Since then the buyer must accept, reject or keep pending each supplier invoice. Matching moved from an annual chore to a monthly decision for every buyer.

**Who exactly is the user?**
An owner-run shop, trader or small manufacturer registered as a regular GST taxpayer, with no accountant on staff. Composition dealers cannot claim this credit, so they are left out (F3).

## 2. Originality

**Who are your competitors, and how do you compare on price?**
TallyPrime, Zoho Books, myBillBook and ClearTax all match GSTR-2B, starting from records typed into their own books (C1 to C4). Their prices run from about ₹3,490 a year to ₹750 a month, or on request, and an accountant costs ₹500 to ₹5,000 a month (F7). We start from the invoice photo, explain in Hindi or Marathi, and our estimated price is ₹199 a month (A3).

**What stops Tally or Zoho from adding photo reading?**
Nothing stops them adding a camera, and we list that as our biggest threat. Their product is built around the bookkeeper's ledger, while ours is built around the owner holding the invoice, explaining in the owner's language and ending in the portal action. Our advantage is that focus, plus the record of real mismatches we build from use.

**Tally, ClearTax and others already reconcile GSTR-2B. What is new?**
Those tools reconcile 2B against a purchase register that someone has already typed in. Pocket CA starts from the paper invoice in the owner's hand, matches line by line at HSN and rate level, and ends in the exact portal action. It explains the reason in Hindi or Marathi and drafts the supplier message.

**Isn't this just an OCR wrapper around a language model?**
Reading is one of six steps. The rules for matching, the rupee impact, the blocked credit check under section 17(5) and the portal action are our own deterministic engine, with unit tests. The reading step can be swapped: a second, offline engine is already built.

**What is your moat?**
Corrections from owners build a record of real mismatches by supplier and HSN code. The law and the portal workflow are encoded and kept current. Reach comes through WhatsApp and accountants, the two places small owners already turn to.

## 3. Methodology and research

**What was your research question and hypothesis?**
Can a phone photo of a GST invoice be read and matched against GSTR-2B well enough for an owner to take the right action without an accountant? We hypothesised that it can, and tested reading and detection separately [R].

**How did you measure reading accuracy?**
Eight invoices, each read three times through the production reader, gave 24 reads of seven fields [R]. Every field was compared to the printed value after normalising case, spacing and number format. All 168 fields were correct, with a median read time of 1.73 seconds [R].

**How did you test the matching?**
We built six GSTR-2B files; three planted one kind of mismatch with a known rupee amount [R]. The app found all three amounts exactly: ₹2,700, ₹2,400 and ₹720. On the clean file it raised no false alarm.

**Eight invoices is a tiny sample. Why should we believe it?**
It is a small, controlled study and we present it that way; it is not a population estimate [R]. It does show the full chain works end to end, with exact rupee amounts. The next study uses real shop photos at a larger size.

**Why were the invoices clean images and not phone photos?**
We wanted to measure the reader and the matcher before adding photo noise. Skewed, folded or low-light photos will do worse, and that study is next on the roadmap [R].

## 4. Results and limits

**Did anything fail?**
Yes. One supplier reported the tax as IGST while the invoice charged CGST and SGST for the same total, and the engine passed it because it compares total tax, not the tax head [R]. A tax head check is the first item on our roadmap.

**The results screen says ₹8,700 blocked. Why isn't the ₹720 rate mismatch in it?**
On the demo month, ₹8,700 is credit the app treats as blocked: ₹2,400, ₹2,700 and ₹3,600. The ₹720 rate mismatch is something the supplier can fix by amending, so the app files it under follow-up, not blocked. Together they make ₹9,420 at risk.

**Some reads took almost 10 seconds. Why?**
The primary model hit its free-tier rate limit on some calls, and an automatic fallback answered them [R]. No read was lost. A paid tier or the offline engine removes that dependency.

## 5. Technology

**Which OCR engine is running right now?**
The live demo uses Gemini Vision, a cloud model, and so did our accuracy study [R]. We have also built an offline PaddleOCR engine that runs on our own server. In an internal measurement, downscaling images cut its read time from about 40 seconds to 24 seconds on a CPU, but it was not part of the accuracy study.

**Why not use only the offline engine?**
It is slower on a CPU today, and the cloud model is faster for a live demo. The offline engine matters for cost and privacy, so making it the default is on the roadmap.

**How does the WhatsApp bot work?**
The owner sends a photo of the invoice to the bot. The same matching engine behind the app reads it and replies in the chat with the verdict. No install is needed to try it.

**What about privacy?**
The app has an app lock and keeps the owner's data on the device. We do not sell data. Invoice images sent for reading go to the reading engine only for that read.

## 6. Law

**Is "Pending" the same as the "HOLD" label in the app?**
Yes. The portal calls the option "Pending", and the app's mismatch cards label it "IMS — HOLD"; both mean keep the invoice undecided until the supplier fixes it (L4). We say "Pending" on the poster and handout to match the portal.

**What happens if the owner does nothing in IMS?**
An invoice that is not acted on is treated as accepted when the return is filed (L4). That is why a wrong invoice left alone can mean claiming credit that is not due.

**Does the app file anything on the portal?**
No. It recommends the action and shows a step by step guide; the owner clicks the button on the GST portal. That keeps the legal decision with the taxpayer.

**What if the supplier never files, but the buyer genuinely paid?**
The law still ties the credit to the supplier's filing (L1). Courts have asked for a hearing before credit is denied to a genuine buyer (L5), but the practical fix is to get the supplier to file, which is what the one-tap supplier message is for.

**Your app once said IMS was mandatory from April 2026. Which is right?**
IMS went live on 1 October 2024 (L4). An older line in the app gave the later date; we corrected it to October 2024, and a test now guards it.

## 7. Market and business model

**How big is the market?**
There are 1.49 crore regular GST taxpayers who claim credit (F2). Applying the proprietorship share gives about 1.14 crore owner-run businesses, which is our estimate (A1). Our three year goal is half a percent of that, about 57,000 businesses (A2).

**How will you make money?**
A few free scans each month, then ₹199 a month for unlimited checks, which is our estimated price and sits below the lowest accountant fee (A3, F7). A partner plan lets one accountant manage many clients. At the three year goal that is about ₹13.6 crore a year (A4), which is an estimate.

**What does one scan cost you, and is the business profitable?**
At Google's listed price for the reading model, one invoice costs about ₹0.20 to read, so a month of fifty invoices costs about ₹10 to serve (A5, A6). That leaves most of the ₹199 for servers, support and growth; both figures are our estimates. The offline engine can bring the reading cost close to zero.

**What are your TAM, SAM and SOM?**
TAM is 1.49 crore regular GST taxpayers, who claim credit (F2). SAM is about 1.14 crore sole proprietors, applying the GSTN proprietorship share, and SOM is about 57,000 businesses in three years, half a percent of SAM (A1, A2). SAM and SOM are our estimates.

**Why would an owner pay when the portal is free?**
The portal shows the data but not what it means or what to click. One caught mismatch can be worth more than a year of the subscription; in our test month it was ₹5,820 [R].

**Why start in Maharashtra?**
It has 20.6 lakh active GST taxpayers (F5), and Marathi support is already built. Hindi covers the next ring of states.

**How will owners find it?**
Through WhatsApp, where they already are, and through accountants who use the partner plan with their clients.

## 8. Feasibility and next steps

**Is it working today, or is it a prototype?**
The phone app, the matching engine and the WhatsApp bot work end to end, and you can see them live. The study numbers come from the production reader and the production matching code [R].

**What would you build next?**
In order: the tax head check, a study with real shop photos, the offline engine as default, a direct GSTR-2B import and an accountant dashboard.

**What is the biggest risk?**
Reading accuracy on poor phone photos, which we have not yet measured. The second is that portal rules change, so the rule engine has to be kept current.
