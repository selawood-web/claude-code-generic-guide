# Templates

Part of the writing-guide skill, version 1.1. Generated, so do not edit it here.

## 9. Templates

Copy the template, replace the text in brackets, and delete the sections that do not apply. An empty section is never left in a document.

### 9.1 Specification, in English

**[Name of the thing]: specification**
Responsible person, version, date, status

1. **Summary.** Three to five sentences: what this is, whom it serves, what changes for them, and what you need from the reader.
2. **Scope.** What is included, and at least three things that are not, each with its reason.
3. **The situation today.** What people do now, how often it happens, and what it costs. Facts only, each with its source. Requirements do not belong here.
4. **Users and main scenario.** One line for each role, and then one story with real values from start to end.
5. **Goals and measures.** A table: goal, measure, value today, target, date.
6. **Terms.** Only the terms that the reader may not know, one line each.
7. **How it works.** The whole flow in one paragraph or one diagram, and a sentence that says how section 8 is divided.
8. **Requirements.** One subtopic for each user task, in this order: the rules, the exceptions, an example, the reason, the check, and what is still open. Each subtopic has a table of states (what happened, what the user sees, what the system does) that covers empty, loading, error and success.
9. **Limits for the whole system.** Speed, permissions, privacy and languages, with a number or a rule for each.
10. **Acceptance tests.** For each requirement: the starting point, the action and the expected result.
11. **Dependencies and risks.** What may happen, its effect and the response.
12. **Open questions.** The question, who answers it, and by when.

**Appendices.** Rejected alternatives with the reason, and full data tables.

### 9.2 Specification, in Hebrew

<div dir="rtl">

**[שם הדבר]: מסמך אפיון**
אחראי, גרסה, תאריך, מצב המסמך

1. **תקציר.** שלושה עד חמישה משפטים: מה המסמך מגדיר, למי זה מיועד, מה ישתנה בעבודה שלו ומה מבקשים מהקורא.
2. **תכולה.** מה כלול, ולפחות שלושה דברים שלא כלולים, עם הסיבה לכל אחד.
3. **המצב היום.** איך עובדים עכשיו, כל כמה זמן זה קורה וכמה זה עולה. כותבים רק עובדות, וליד כל אחת את המקור שלה. דרישות לא נכנסות לסעיף הזה.
4. **משתמשים ותרחיש מרכזי.** לכל תפקיד שורה אחת, ואחר כך סיפור אחד עם מספרים אמיתיים, מההתחלה ועד הסוף.
5. **יעדים ומדדים.** טבלה: היעד, איך מודדים אותו, הערך היום, הערך הרצוי והתאריך.
6. **מונחים והגדרות.** רק מונחים שהקורא אולי לא מכיר, בשורה אחת לכל מונח.
7. **איך זה עובד.** המהלך כולו בפסקה אחת או בתרשים אחד, ומשפט שאומר לפי מה חילקתם את סעיף 8.
8. **דרישות.** בראש הסעיף כותבים: “מה שכתוב בלשון עתיד, כמו ‘תציג’, הוא חובה”. לכל משימה של המשתמש יש תת־סעיף, תמיד באותו סדר: הכללים, החריגים, דוגמה, הסיבה, הבדיקה ומה שעוד פתוח. לכל תת־סעיף מצרפים טבלת מצבים: מה קרה, מה המשתמש רואה ומה המערכת עושה. הטבלה מתארת גם מסך ריק, טעינה, שגיאה והצלחה.
9. **דרישות לכל המערכת.** מהירות, הרשאות, פרטיות ושפות, ולכל אחת יעד במספרים או כלל.
10. **בדיקות קבלה.** לכל דרישה: ממה מתחילים, מה עושים ומה אמור לקרות.
11. **תלויות וסיכונים.** מה עלול לקרות, על מה זה ישפיע ומה נעשה.
12. **שאלות פתוחות.** השאלה, מי עונה עליה ועד מתי.

**נספחים.** חלופות שנפסלו והסיבה לכך, וטבלאות נתונים מלאות. כל נספח מקבל אות: נספח א', נספח ב'.

</div>

### 9.3 Business plan, in English

**[Name of the business or project]: business plan**
Written for, date, version

1. **Executive summary.** One page, in this order: the amount requested or the recommendation, and what the business does and for whom. Then two or three figures that show why it works, and the main risk with its answer.
2. **The need.** Who has the problem, how they solve it today, and what it costs them. Each outside figure has a source and a year.
3. **Product and customers.** What is sold, to whom and at what price, and who has already bought or committed.
4. **Market and competitors.** The part of the market that you can reach, and the reason to choose you. A table compares the customer's alternatives, including staying as they are.
5. **Delivery.** Operations, team and timeline: who does what and by when, and which roles are still open.
6. **Finances.** First the assumptions (assumption, value, basis, effect if it is wrong). Then the forecast, the monthly cash flow, the sources and uses of the money, and one case in which the main assumption fails.
7. **Risks and responses.** What may happen, its effect, the response, and what remains after it.

**Appendices.** Detailed calculations, quotes from suppliers, and résumés.

### 9.4 Business plan, in Hebrew

<div dir="rtl">

**[שם העסק או הפרויקט]: תוכנית עסקית**
למי היא מיועדת, תאריך, גרסה

1. **תקציר מנהלים.** עמוד אחד: הסכום שמבקשים או ההמלצה, מה העסק עושה ולמי, שניים או שלושה מספרים שמראים למה זה כדאי, והסיכון העיקרי והדרך להתמודד איתו.
2. **הצורך.** מי נתקל בבעיה, איך הוא פותר אותה היום וכמה זה עולה לו. ליד כל נתון חיצוני כותבים מקור ושנה.
3. **המוצר והלקוחות.** מה מוכרים, למי ובאיזה מחיר, ומי כבר קנה או התחייב.
4. **השוק והמתחרים.** פלח השוק שאפשר להגיע אליו, והסיבה לבחור דווקא בכם. בטבלה משווים את החלופות שיש ללקוח, כולל האפשרות להישאר במצב הקיים.
5. **ביצוע.** תפעול, צוות ולוח זמנים: מי עושה מה ועד מתי, ואילו תפקידים עוד לא מאוישים.
6. **כספים.** קודם הנחות העבודה: ההנחה, הערך, על מה היא מבוססת ומה קורה אם היא לא נכונה. אחר כך התחזית, תזרים מזומנים חודשי, המקורות והשימושים (מאיפה הכסף מגיע ועל מה הוא יוצא), ותרחיש אחד שבו ההנחה העיקרית לא מתקיימת.
7. **סיכונים ודרכי התמודדות.** מה עלול לקרות, על מה זה ישפיע, מה נעשה ומה עדיין יישאר פתוח.

**נספחים.** חישובים מפורטים, הצעות מחיר של ספקים וקורות חיים.

</div>

### 9.5 Change the order of a business plan for its reader

The sections stay the same, and one of them moves up to stand right after the summary.

| Reader | What comes right after the summary |
|---|---|
| Bank | Section 6, which opens here with the amount, its use and the source of repayment |
| Investor | The team, taken out of section 5, and then the customers in section 3 |
| Management of the same company | A new section: the options, including doing nothing, with the cost of each |
