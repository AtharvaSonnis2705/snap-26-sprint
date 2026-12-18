"""Builds app/bank.json: two full SNAP 2026-pattern mocks (sets A and B).
Convention: the correct option is written FIRST; the script shuffles options
deterministically per id (unless keep=<index> is given) and records the answer index.
Quant/LR items with chk= are recomputed here and the build fails on any mismatch."""
import json, random, re, sys, datetime
from fractions import Fraction
from math import comb

Q = []
FIXED_IO = ["Only I follows", "Only II follows", "Both I and II follow", "Neither I nor II follows"]
CE = ["I is the cause and II is its effect", "II is the cause and I is its effect",
      "I and II are independent causes", "I and II are effects of a common cause"]
DS = ["Statement I alone is sufficient", "Statement II alone is sufficient",
      "Both statements together are needed", "Neither is sufficient even together"]
ARG = ["Only argument I is strong", "Only argument II is strong", "Both I and II are strong", "Neither I nor II is strong"]

def q(id, sec, ch, diff, t, text, opts, h, trick, trap, chk=None, keep=None):
    Q.append(dict(id=id, sec=sec, ch=ch, diff=diff, t=t, q=text, o=opts, h=h,
                  trick=trick, trap=trap, chk=chk, keep=keep))

def emv(id, text, opts, why, trap, ch="Choice of Action"):
    q(id, "EMV", ch, "E", 30, text, opts,
      ["Which option is legal, honest and goes through the proper channel?",
       "Strike out: anything illegal or dishonest, then extreme reactions (public shaming, quitting, aggression), then passive ones (ignore it). One option is left.",
       why], "Lawful + honest + proper channel + proportionate. Never extreme, never passive.", trap)

# ------------------------------------------------------------------ QUANT A
q("A-QA-01","QA","Percentages","E",45,"A's salary is 25% more than B's. By what percent is B's salary less than A's?",
  ["20%","25%","22.5%","18%"],["The base changes: 'less than A' means divide by A's salary.","If B = 100, A = 125. The difference is 25 on a base of 125.","25/125 × 100 = 20%."],
  "x% more → x/(100+x) less. 25/125 = 1/5 = 20%.","25% — forgetting that the base switches to A.",chk=Fraction(25,125)*100)
q("A-QA-02","QA","Profit & Loss (Faulty Balance)","E",45,"A shopkeeper claims to sell at cost price but uses a 900 g weight in place of 1 kg. What is his gain percent?",
  ["11.11%","10%","9.09%","12.5%"],["He gives 900 g but charges for 1000 g.","Gain% = error / (true weight given) × 100.","100/900 × 100 = 11.11%."],
  "Faulty-weight gain = error/(given) ×100 → 100/900.","10% — dividing by 1000 instead of 900.",chk=Fraction(100,900)*100)
q("A-QA-03","QA","Profit & Loss (Faulty Balance)","M",75,"A dealer sells at 10% profit on cost price and also uses an 800 g weight for 1 kg. What is his total gain percent?",
  ["37.5%","30%","35%","40%"],["Two sources of gain multiply; they do not add.","Effective SP/CP = 1.10 × 1000/800.","1.1 × 1.25 = 1.375, so the gain is 37.5%."],
  "Multiply the factors: 1.1 × (1000/800) = 1.375.","30% — adding 10% + 20% (or 10% + 25% = 35%).",chk=Fraction(11,10)*Fraction(1000,800)*100-100)
q("A-QA-04","QA","Time & Work","E",45,"A can finish a job in 12 days and B in 18 days. Working together, in how many days will they finish it?",
  ["7.2 days","7.5 days","6.8 days","8 days"],["Add their one-day rates.","Use LCM 36 as the total work: A does 3 units a day, B does 2.","36/(3+2) = 7.2 days."],
  "Together = ab/(a+b) = 216/30 = 7.2.","15 days — averaging 12 and 18.",chk=Fraction(12*18,30))
q("A-QA-05","QA","Time & Work","M",75,"A and B can do a work in 10 days, B and C in 15 days, and A and C in 12 days. In how many days can A, B and C together do it?",
  ["8 days","9 days","7.5 days","10 days"],["Adding all three pairs counts each person twice.","Take LCM 60 as the work: the pair rates are 6, 4 and 5 units a day.","2(A+B+C) = 15, so A+B+C = 7.5 units a day → 60/7.5 = 8 days."],
  "Sum the pair rates, halve, then divide the work by that.","7.5 days — forgetting to divide by 2.",chk=60/Fraction(15,2))
q("A-QA-06","QA","Time, Speed & Distance","E",40,"A train 240 m long crosses a pole in 12 seconds. What is its speed in km/h?",
  ["72 km/h","64 km/h","80 km/h","60 km/h"],["Crossing a pole means covering only the train's own length.","Speed = 240/12 = 20 m/s.","20 × 18/5 = 72 km/h."],
  "m/s → km/h: multiply by 18/5.","20 — forgetting to convert units.",chk=Fraction(240,12)*Fraction(18,5))
q("A-QA-07","QA","Time, Speed & Distance","E",40,"A man goes to a town at 40 km/h and returns along the same route at 60 km/h. What is his average speed for the whole journey?",
  ["48 km/h","50 km/h","45 km/h","52 km/h"],["Equal distances, so do NOT take the simple average.","Use the harmonic mean: 2ab/(a+b).","2×40×60/100 = 48 km/h."],
  "Equal distance → average speed = 2ab/(a+b).","50 — the simple average.",chk=Fraction(2*40*60,100))
q("A-QA-08","QA","Simple & Compound Interest","E",45,"What is the compound interest on ₹10,000 at 10% per annum, compounded annually, for 2 years?",
  ["₹2,100","₹2,000","₹2,210","₹2,150"],["CI for 2 years = SI for 2 years + interest on the first year's interest.","SI = 2,000; the first year's interest of 1,000 earns another 10% = 100.","2,000 + 100 = ₹2,100."],
  "2-year CI rate = 2r + r²/100 = 21%.","₹2,000 — that is SI.",chk=10000*(Fraction(11,10)**2-1))
q("A-QA-09","QA","Simple & Compound Interest","M",50,"The difference between compound interest and simple interest on a sum for 2 years at 5% per annum is ₹25. Find the sum.",
  ["₹10,000","₹8,000","₹12,500","₹9,000"],["There is a direct formula for the 2-year CI − SI difference.","Difference = P(r/100)².","P × 0.0025 = 25 → P = ₹10,000."],
  "D = P r²/10000 for 2 years.","₹12,500 — using r/100 instead of (r/100)².",chk=25/Fraction(1,400))
q("A-QA-10","QA","Quadratic Equations","E",50,"The roots of x² − 7x + k = 0 differ by 3. Find k.",
  ["10","12","8","6"],["You know the sum of the roots and their difference.","Sum = 7 and difference = 3, so the roots are 5 and 2.","k = product = 10."],
  "Sum and difference → both roots → product.","12 — guessing 3 × 4.",chk=5*2)
q("A-QA-11","QA","Quadratic Equations","E",40,"If α and β are the roots of x² − 5x + 6 = 0, find α² + β².",
  ["13","11","25","19"],["Don't solve for the roots; use the identity.","α²+β² = (α+β)² − 2αβ.","25 − 12 = 13."],
  "(sum)² − 2(product).","25 — forgetting to subtract 2αβ.",chk=25-12)
q("A-QA-12","QA","Mensuration","E",40,"A cylinder has radius 7 cm and height 10 cm. Find its curved surface area (π = 22/7).",
  ["440 cm²","308 cm²","462 cm²","154 cm²"],["Curved surface area only, so no circles at the ends.","CSA = 2πrh.","2 × 22/7 × 7 × 10 = 440."],
  "r = 7 cancels the 7 in 22/7: 2 × 22 × 10.","748 — adding both bases (total surface area).",chk=2*Fraction(22,7)*7*10)
q("A-QA-13","QA","Mensuration","E",35,"Each side of a square is increased by 20%. By what percent does its area increase?",
  ["44%","40%","20%","21%"],["Area depends on side².","1.2² = 1.44.","The area increases by 44%."],
  "Successive change: a + b + ab/100 = 20 + 20 + 4.","40% — doubling 20%.",chk=Fraction(144,100)*100-100)
q("A-QA-14","QA","Number System","E",45,"What is the remainder when 2³¹ is divided by 5?",
  ["3","1","2","4"],["The powers of 2 mod 5 repeat in a cycle.","The cycle is 2, 4, 3, 1, with length 4.","31 mod 4 = 3 → the third term = 3."],
  "Unit digits of 2ⁿ cycle 2, 4, 8, 6; 2³¹ ends in 8, and 8 mod 5 = 3.","1 — assuming the cycle restarts at 31.",chk=pow(2,31,5))
q("A-QA-15","QA","Number System","E",35,"The HCF of two numbers is 12 and their LCM is 360. If one number is 72, find the other.",
  ["60","48","72","90"],["Use the HCF–LCM product rule.","HCF × LCM = product of the two numbers.","12 × 360 / 72 = 60."],
  "Other = HCF × LCM / given.","90 — dividing 360 by 4.",chk=Fraction(12*360,72))
q("A-QA-16","QA","Logarithms","E",35,"Find log₂8 + log₃81 − log₅25.",
  ["5","4","6","7"],["Write each number as a power of its base.","8 = 2³, 81 = 3⁴, 25 = 5².","3 + 4 − 2 = 5."],
  "log_b(bⁿ) = n.","7 — adding the last term.",chk=3+4-2)
q("A-QA-17","QA","Permutation & Combination","E",40,"In how many ways can the letters of the word LEVEL be arranged?",
  ["30","60","120","20"],["Look for repeated letters.","L appears 2 times and E appears 2 times.","5!/(2!·2!) = 120/4 = 30."],
  "n!/(repeats!).","60 — dividing by only one 2!.",chk=120//4)
q("A-QA-18","QA","Probability","E",45,"Two fair dice are thrown. What is the probability that the sum is 8?",
  ["5/36","1/6","7/36","1/9"],["Count the favourable ordered pairs out of 36.","(2,6),(3,5),(4,4),(5,3),(6,2).","5/36."],
  "Sum s ≤ 7: s−1 ways; s ≥ 7: 13−s ways → 13−8 = 5.","1/6 — that's for a sum of 7.",chk=Fraction(5,36))
q("A-QA-19","QA","Venn Diagrams","E",40,"In a class of 60 students, 35 like tea, 30 like coffee and 10 like neither. How many like both?",
  ["15","10","20","5"],["First find how many like at least one.","60 − 10 = 50 like at least one.","35 + 30 − 50 = 15."],
  "Both = A + B − (Total − Neither).","5 — ignoring the 10 who like neither.",chk=35+30-50)
q("A-QA-20","QA","Data Interpretation","M",60,"A company's sales (₹ crore) were: 2021: 120, 2022: 150, 2023: 165, 2024: 198. In which year was the percentage growth over the previous year the highest?",
  ["2022","2023","2024","Equal in 2022 and 2024"],["Compare each increase with the previous year's value, not the absolute increase.","Growth: 30/120, 15/150, 33/165.","25%, 10%, 20% → 2022."],
  "Look for 'increase is what fraction of the base': 1/4 vs 1/10 vs 1/5.","2024 — it has the largest absolute increase (33).",keep=0)

# ------------------------------------------------------------------ QUANT B
q("B-QA-01","QA","Percentages","E",40,"A town's population increases by 10% in the first year and 20% in the second. What is the total percentage increase over two years?",
  ["32%","30%","31%","28%"],["Successive changes multiply.","1.10 × 1.20 = 1.32.","32%."],"a + b + ab/100 = 10 + 20 + 2 = 32.","30% — adding them.",chk=Fraction(11,10)*Fraction(12,10)*100-100)
q("B-QA-02","QA","Percentages","M",60,"In an election between two candidates, the winner gets 58% of the valid votes and wins by 1,920 votes. How many valid votes were cast?",
  ["12,000","10,000","11,520","14,000"],["The loser got 42%.","The margin is 58 − 42 = 16% of the valid votes.","16% = 1,920 → 100% = 12,000."],"Margin% = 2 × winner% − 100.","11,520 — taking 1,920 as 16.67%.",chk=Fraction(1920*100,16))
q("B-QA-03","QA","Profit & Loss (Faulty Balance)","E",40,"A trader marks his goods 40% above cost price and allows a 10% discount. What is his profit percent?",
  ["26%","30%","28%","24%"],["Markup and discount multiply.","SP/CP = 1.4 × 0.9.","1.26 → 26%."],"40 − 10 − (40×10)/100 = 26.","30% — subtracting directly.",chk=Fraction(14,10)*Fraction(9,10)*100-100)
q("B-QA-04","QA","Profit & Loss (Faulty Balance)","E",40,"A seller sells at cost price but gives 20% less weight. What is his profit percent?",
  ["25%","20%","16.67%","22.5%"],["He gives 800 g and charges for 1000 g.","Gain = 200 on 800.","200/800 = 25%."],"x% less weight → x/(100−x) gain.","20% — dividing by 1000.",chk=Fraction(200,800)*100)
q("B-QA-05","QA","Time & Work","E",45,"Pipe A can fill a tank in 20 minutes and pipe B can empty it in 30 minutes. If both are opened together, in how many minutes will the empty tank be filled?",
  ["60 min","50 min","45 min","12 min"],["The emptying pipe's rate is negative.","Take LCM 60 as the tank: A fills 3 units a minute, B empties 2.","Net 1 unit a minute → 60 minutes."],"ab/(b−a) = 600/10 = 60.","12 — adding the rates as if both fill.",chk=Fraction(600,10))
q("B-QA-06","QA","Time & Work","E",30,"15 men can finish a work in 24 days. In how many days can 20 men finish it?",
  ["18 days","20 days","16 days","32 days"],["Men × days stays constant.","Total work = 15 × 24 = 360 man-days.","360/20 = 18 days."],"M₁D₁ = M₂D₂.","32 — treating it as direct proportion.",chk=Fraction(360,20))
q("B-QA-07","QA","Time, Speed & Distance","M",60,"A boat's speed in still water is 15 km/h and the stream flows at 3 km/h. How long will the boat take to go 36 km downstream and come back?",
  ["5 hours","4.8 hours","6 hours","4.5 hours"],["Downstream speed = b + s and upstream speed = b − s.","Downstream 18 km/h and upstream 12 km/h.","36/18 + 36/12 = 2 + 3 = 5 hours."],"Write both speeds first, then add the two times.","4.8 — using a 15 km/h average.",chk=Fraction(36,18)+Fraction(36,12))
q("B-QA-08","QA","Time, Speed & Distance","E",50,"Two trains 150 m and 100 m long run in opposite directions at 54 km/h and 36 km/h. How long do they take to cross each other?",
  ["10 s","12 s","25 s","8 s"],["Opposite directions → add the speeds; distance = sum of the lengths.","90 km/h = 25 m/s; distance = 250 m.","250/25 = 10 s."],"Convert once: 90 × 5/18 = 25 m/s.","50 s — subtracting the speeds.",chk=Fraction(250,25))
q("B-QA-09","QA","Simple & Compound Interest","E",35,"A sum doubles in 5 years at compound interest. In how many years will it become 8 times?",
  ["15 years","20 years","25 years","10 years"],["8 = 2³.","Each doubling takes 5 years.","3 doublings = 15 years."],"For CI, the multiples follow powers: 2ⁿ in 5n years.","20 — thinking linearly as with SI (8× needs 7 more 'units').",chk=3*5)
q("B-QA-10","QA","Quadratic Equations","E",35,"If x + 1/x = 4, find x² + 1/x².",
  ["14","16","12","18"],["Square both sides.","(x + 1/x)² = x² + 1/x² + 2.","16 − 2 = 14."],"Square minus 2.","16 — forgetting the 2.",chk=16-2)
q("B-QA-11","QA","Quadratic Equations","E",40,"For what positive value of k does x² + kx + 16 = 0 have equal roots?",
  ["8","4","16","6"],["Equal roots → the discriminant is 0.","k² − 4 × 16 = 0.","k = 8."],"b² = 4ac.","4 — taking √16.",chk=8)
q("B-QA-12","QA","Mensuration","M",50,"Find the area of a triangle with sides 13 cm, 14 cm and 15 cm.",
  ["84 cm²","72 cm²","91 cm²","96 cm²"],["Use Heron's formula.","s = 21; area = √(21×8×7×6).","√7056 = 84."],"Memorise 13-14-15 → 84 (height 12 on base 14).","91 — taking ½ × 13 × 14.",chk=84)
q("B-QA-13","QA","Mensuration","E",30,"A cube has volume 343 cm³. Find its total surface area.",
  ["294 cm²","245 cm²","343 cm²","196 cm²"],["Find the side first.","Side = ∛343 = 7.","TSA = 6 × 49 = 294."],"Know cubes up to 12³.","196 — using 4 faces (lateral area).",chk=6*49)
q("B-QA-14","QA","Number System","E",30,"What is the remainder when 7¹⁰⁰ is divided by 6?",
  ["1","0","5","3"],["Reduce the base modulo 6 first.","7 ≡ 1 (mod 6).","1¹⁰⁰ = 1."],"If base ≡ 1, the remainder is 1; if base ≡ −1, check whether the power is even or odd.","0 — guessing.",chk=pow(7,100,6))
q("B-QA-15","QA","Number System","E",40,"Find the smallest number which, when divided by 12, 15 and 20, leaves a remainder of 5 in each case.",
  ["65","125","185","60"],["Same remainder → LCM + remainder.","LCM(12, 15, 20) = 60.","60 + 5 = 65."],"LCM + common remainder.","60 — forgetting the remainder.",chk=60+5)
q("B-QA-16","QA","Logarithms","M",45,"Given log 2 = 0.3010, how many digits does 2⁵⁰ have?",
  ["16","15","17","14"],["Digits = floor(log N) + 1.","log 2⁵⁰ = 50 × 0.3010 = 15.05.","floor(15.05) + 1 = 16."],"Digits = ⌊n log a⌋ + 1.","15 — forgetting the +1.",chk=len(str(2**50)))
q("B-QA-17","QA","Permutation & Combination","E",45,"In how many ways can a committee of 3 men and 2 women be chosen from 6 men and 5 women?",
  ["200","150","300","462"],["Choose the men and women separately, then multiply.","C(6,3) = 20 and C(5,2) = 10.","20 × 10 = 200."],"AND → multiply; OR → add.","462 — C(11,5), ignoring the gender split.",chk=comb(6,3)*comb(5,2))
q("B-QA-18","QA","Probability","M",50,"A bag has 4 red and 5 blue balls. Two balls are drawn at random. What is the probability that both are red?",
  ["1/6","4/27","2/9","1/9"],["Without replacement → combinations.","C(4,2) = 6 and C(9,2) = 36.","6/36 = 1/6."],"Or 4/9 × 3/8 = 1/6.","16/81 — assuming replacement.",chk=Fraction(comb(4,2),comb(9,2)))
q("B-QA-19","QA","Venn Diagrams","E",35,"Of 100 students, 60 study Maths, 50 study Physics and 20 study both. How many study neither?",
  ["10","20","0","30"],["Find the union first.","60 + 50 − 20 = 90.","100 − 90 = 10."],"Neither = Total − (A + B − both).","0 — forgetting to subtract 'both'.",chk=100-90)
q("B-QA-20","QA","Data Sufficiency","M",45,"What is the value of x?\nI. x² = 49\nII. x > 0",
  DS[:],["Check each statement alone first.","I gives x = ±7 (two values); II gives no value.","Together: x = 7 → both are needed."],
  "A square alone never fixes the sign.","Statement I alone — forgetting −7.",keep=2)

# ------------------------------------------------------------------ LR A
q("A-LR-01","LR","Critical Reasoning","M",70,"To reduce traffic congestion, the municipal corporation plans to build three new flyovers on the city's busiest roads. Which of the following is an assumption behind the plan?",
  ["Flyovers will let vehicles on these roads move faster than they do now","Every citizen of the city owns a car","Public transport in the city has completely failed","The corporation has never built a flyover before"],
  ["An assumption is an unstated link without which the plan makes no sense.","Negate each option: if flyovers would NOT speed up traffic, the plan collapses.","So 'flyovers will let vehicles move faster' is assumed."],"Negation test: negate the option; if the argument breaks, it's the assumption.","'Public transport has failed' — too extreme; the plan doesn't need it.")
q("A-LR-02","LR","Critical Reasoning","M",70,"A survey found that students who eat breakfast score higher in exams. Therefore, eating breakfast improves exam performance. Which statement most WEAKENS this argument?",
  ["Students who eat breakfast also tend to sleep more and study more regularly","Breakfast cereals have become expensive this year","Some students who skip breakfast also score high","The survey covered over 5,000 students"],
  ["The argument jumps from correlation to cause.","Look for another factor (a third cause) that explains both.","Sleep and study habits explain the higher scores → weakens."],"Correlation → causation? Attack with an alternative cause.","'Some who skip also score high' — 'some' exceptions barely dent a trend.")
q("A-LR-03","LR","Critical Reasoning","M",70,"Company X's sales rose 30% after it launched an online advertising campaign, so the campaign caused the rise. Which statement most STRENGTHENS this conclusion?",
  ["Sales of competitors who ran no new campaigns stayed flat in the same period","Company X has been in business for 20 years","Online ads are cheaper than TV ads","Company X plans another campaign next year"],
  ["Strengthen a causal claim by ruling out other causes.","A control group (similar firms without the campaign) helps.","Competitors stayed flat → the market didn't rise overall → the campaign is the likely cause."],"Strengthen a cause → show 'no cause, no effect' (a control group).","'Ads are cheaper' — irrelevant to whether they worked.")
q("A-LR-04","LR","Critical Reasoning","E",50,"All employees who completed the training were promoted. Riya was not promoted. Which of the following must be true?",
  ["Riya did not complete the training","Riya was not eligible for promotion","Only trained employees are ever promoted","Riya will complete the training next year"],
  ["If A → B, then not-B → not-A.","Training → promoted. Riya: not promoted.","So Riya did not complete the training."],"Contrapositive: flip and negate both.","'Only trained employees are promoted' — that reverses the rule.")
q("A-LR-05","LR","Critical Reasoning","M",60,"In the five years since helmets were made compulsory for two-wheeler riders, two-wheeler deaths in the city fell by 40%, even though the number of two-wheelers rose. Which conclusion is best supported?",
  ["The helmet rule probably helped reduce two-wheeler deaths","Helmets prevent all road accidents","The number of two-wheelers will now fall","Car accidents rose in the same period"],
  ["Pick the conclusion that stays inside the given facts.","Remove the extreme options ('all') and the unrelated ones (cars, future numbers).","The modest, probable claim survives."],"In conclusion questions, soft words (probably, likely) usually win.","'Helmets prevent all accidents' — too extreme.")
q("A-LR-06","LR","Critical Reasoning","E",45,"Statement: 'Use our toothpaste for whiter teeth.' — an advertisement.\nAssumptions: I. People want whiter teeth. II. Advertisements influence people's buying decisions.",
  ["Only I is implicit","Only II is implicit","Both I and II are implicit","Neither I nor II is implicit"],
  ["Why would anyone publish this advertisement?","The ad offers whiteness (so it assumes people want it) and it advertises (so it assumes ads work).","Both are implicit."],"Every ad assumes: people want the benefit AND ads affect choices.","Only I — forgetting that every advertisement assumes ads work.",keep=2)
q("A-LR-07","LR","Course of Action","E",40,"Statement: Several cases of food poisoning were reported in a hostel after dinner.\nCourses of action: I. The authorities should get the food samples tested and inspect the kitchen. II. The hostel should be shut down permanently.",
  FIXED_IO[:],["A course of action should solve or reduce the problem practically.","I investigates the cause. II is an extreme over-reaction.","Only I follows."],"Reject extreme or permanent actions; accept practical, proportionate ones.","Both follow — II is too drastic.",keep=0)
q("A-LR-08","LR","Course of Action","E",40,"Statement: Heavy rain is forecast for a coastal district over the next 48 hours.\nCourses of action: I. Fishermen should be advised not to go out to sea. II. The district administration should keep relief teams ready in low-lying areas.",
  FIXED_IO[:],["Are both steps practical precautions?","I protects fishermen; II prepares for flooding.","Both follow."],"Preventive + preparedness steps both follow in disaster statements.","Only I — II is equally sensible.",keep=2)
q("A-LR-09","LR","Cause & Effect","E",40,"I. The government has raised the import duty on gold.\nII. Gold smuggling cases at airports have increased.",
  CE[:],["Which event would make the other one happen?","Higher duty makes smuggling more profitable.","I is the cause and II is its effect."],"Ask 'which naturally leads to the other?' and check the time order.","Common cause — nothing given causes both.",keep=0)
q("A-LR-10","LR","Cause & Effect","E",40,"I. Prices of vegetables have risen sharply in the city.\nII. Unseasonal heavy rains damaged crops in nearby farming districts.",
  CE[:],["Which happened first?","Crop damage cuts supply, and less supply raises prices.","II is the cause and I is its effect."],"Supply shock → price rise.","I is the cause — reversed.",keep=1)
q("A-LR-11","LR","Syllogism","E",45,"Statements: All pens are books. Some books are bags.\nConclusions: I. Some pens are bags. II. Some bags are books.",
  FIXED_IO[:],["Draw the Venn diagram with the minimum overlap.","Bags can overlap books outside the pens.","I is not certain. II is the conversion of 'some books are bags' → true. Only II."],"'Some A are B' ⇔ 'Some B are A' always.","Both — 'some pens are bags' is only possible, not definite.",keep=1)
q("A-LR-12","LR","Syllogism","M",50,"Statements: No cat is a dog. All dogs are animals.\nConclusions: I. Some animals are not cats. II. No cat is an animal.",
  FIXED_IO[:],["Dogs are animals and no dog is a cat.","So the animals that are dogs are definitely not cats.","I follows; II is not certain (cats may be animals). Only I."],"No A is B + All B are C → Some C are not A.","Neither — I is definite through the dogs.",keep=0)
q("A-LR-13","LR","Series","E",35,"Find the next term: 2, 6, 12, 20, 30, ?",
  ["42","40","44","36"],["Look at the differences.","The differences are 4, 6, 8, 10 → next is 12.","30 + 12 = 42 (also n(n+1): 6 × 7)."],"Check the differences, then n(n+1), then n²±k.","40 — adding 10 again.",chk=6*7)
q("A-LR-14","LR","Series","E",35,"Find the next letter: B, E, I, N, ?",
  ["T","S","U","R"],["Convert letters to positions.","2, 5, 9, 14 → differences 3, 4, 5.","14 + 6 = 20 = T."],"Memorise EJOTY: E5 J10 O15 T20 Y25.","S — adding 5 again.",chk="T")
q("A-LR-15","LR","Blood Relations","E",40,"Pointing to a man, Neha says, 'He is the son of my grandfather's only son.' How is the man related to Neha?",
  ["Brother","Cousin","Uncle","Father"],["'My grandfather's only son' must be Neha's father.","The son of Neha's father is …","… her brother."],"'Only son of grandfather' = father (on the paternal side).","Cousin — there is no other son to have children.")
q("A-LR-16","LR","Analogy","E",30,"Pen : Writer :: Scalpel : ?",
  ["Surgeon","Hospital","Knife","Nurse"],["Find the relation: the tool and the person who uses it.","A writer uses a pen.","A surgeon uses a scalpel."],"Name the relation in one phrase first, then apply it.","Knife — a type of tool, not the user.")
q("A-LR-17","LR","Binary Logic","M",60,"Knights always tell the truth and knaves always lie. A says, 'B is a knave.' B says, 'A and I are both knights.' What are A and B?",
  ["A is a knight, B is a knave","A is a knave, B is a knight","Both are knights","Both are knaves"],["Assume B is a knight and test it.","If B is a knight, A is a knight — but then A's claim 'B is a knave' is false. Contradiction.","So B is a knave; then A's statement is true → A is a knight."],"Assume one case, look for a contradiction, flip it.","Both knaves — then A's statement 'B is a knave' would be true, which a knave can't say.")
q("A-LR-18","LR","Calendar","E",40,"If 1 January 2027 is a Friday, what day of the week is 1 January 2028?",
  ["Saturday","Sunday","Friday","Monday"],["Is 2027 a leap year?","No, so it has 365 days = 52 weeks + 1 odd day.","Friday + 1 = Saturday."],"Normal year +1 day, leap year +2 (counting the year that has passed).","Sunday — treating 2027 as a leap year.",chk=datetime.date(2028,1,1).strftime("%A"))
q("A-LR-19","LR","Clocks","E",40,"What is the angle between the hands of a clock at 3:40?",
  ["130°","120°","140°","125°"],["Use θ = |30H − 5.5M|.","30 × 3 = 90 and 5.5 × 40 = 220.","|90 − 220| = 130°."],"θ = |30H − 11M/2|; if it's over 180, subtract from 360.","120° — ignoring the hour hand's movement.",chk=abs(30*3-Fraction(11,2)*40))
q("A-LR-20","LR","Direction Sense","E",45,"Ravi walks 10 m north, turns right and walks 6 m, then turns right again and walks 18 m. How far is he from the start, and in which direction?",
  ["10 m, South-East","14 m, South-East","10 m, North-East","8 m, South"],["Track x and y separately.","x = +6 (east), y = 10 − 18 = −8 (south).","√(36 + 64) = 10 m, towards the South-East."],"Use a 6-8-10 triangle; know the Pythagorean triples.","North-East — mixing up the sign of y.")

# ------------------------------------------------------------------ LR B
q("B-LR-01","LR","Critical Reasoning","E",50,"A college has made attendance at morning yoga sessions compulsory for all hostel students. Which is an assumption behind this decision?",
  ["Regular yoga benefits students' health or well-being","Students dislike all forms of exercise","Day scholars do not need any exercise","Yoga will replace all sports in the college"],
  ["Why would the college bother making it compulsory?","It must believe yoga does students some good.","Negate it: 'yoga has no benefit' → the decision is pointless. So it's assumed."],"The decision implies a believed benefit.","'Students dislike exercise' — not needed for the decision.")
q("B-LR-02","LR","Critical Reasoning","M",70,"Since the city introduced the odd-even vehicle rule, air pollution readings have fallen by 15%. So the rule is reducing pollution. Which most WEAKENS this?",
  ["The same weeks had strong winds and rain, which usually lower readings by a similar amount","Many people dislike the odd-even rule","Some vehicles are exempt from the rule","Pollution is also high in nearby cities"],
  ["Find another reason the readings could have dropped.","Weather can lower readings on its own.","An alternative cause of a similar size → weakens."],"Alternative cause of the same size = strongest weakener.","'Some vehicles are exempt' — the rule can still help.")
q("B-LR-03","LR","Critical Reasoning","M",70,"Remote workers at Firm Y are more productive than its office workers, so the firm should let everyone work remotely. Which most STRENGTHENS this?",
  ["When office workers were randomly moved to remote work, their productivity also rose","Remote workers save money on travel","Office rent in the city is rising","Most remote workers are senior employees"],
  ["Remote workers might be different kinds of people (selection bias).","Random assignment removes that difference.","Productivity rose for randomly moved workers → strengthens."],"Random assignment kills selection bias.","'Most remote workers are senior' — this WEAKENS (another reason for productivity).")
q("B-LR-04","LR","Critical Reasoning","M",55,"Every candidate who scored above 90 was called for interview. Aman was called for interview. Which of the following must be true?",
  ["No candidate who scored above 90 was left out of the interview list","Aman scored above 90","Only candidates above 90 were called","Aman will be selected"],
  ["'Every A is B' tells you nothing about B going back to A.","Aman being called (B) does not prove he scored above 90 (A).","Only a restatement of the rule must be true."],"Don't reverse a one-way rule (affirming the consequent).","'Aman scored above 90' — the classic reversal trap.")
q("B-LR-05","LR","Critical Reasoning","E",50,"Should private cars be banned in city centres?\nArgument I: Yes, it will cut congestion and pollution in the busiest areas.\nArgument II: No, all cars are bad for the environment.",
  ARG[:],["A strong argument is relevant, important and supports its own side.","I gives a real benefit. II says 'No' but its reason actually supports a ban.","Only I is strong."],"Check that the reason supports its own yes or no.","Both — II is self-contradictory.",keep=0)
q("B-LR-06","LR","Critical Reasoning","M",60,"Although Town Z's hospital hired 30% more doctors this year, the average waiting time for patients went up. Which best explains this?",
  ["The town's population jumped after a new factory opened, raising patient numbers by over 50%","Doctors in Town Z are well qualified","The hospital bought new equipment","Waiting rooms were renovated"],
  ["Paradox: more supply, yet a worse outcome.","Look for demand rising even faster.","Patients +50% > doctors +30% → waiting rises."],"Resolve a paradox with a factor that changes the other side of the ratio.","'New equipment' — doesn't explain longer waits.")
q("B-LR-07","LR","Course of Action","E",40,"Statement: Many passengers complain that a railway station's escalators are often out of order.\nCourses of action: I. The authorities should set up regular maintenance checks for the escalators. II. Escalators should be removed from all stations.",
  FIXED_IO[:],["Does each action fix the problem practically?","I fixes it; II is extreme and harms everyone.","Only I follows."],"Fix the problem, don't remove the facility.","Both — II is extreme.",keep=0)
q("B-LR-08","LR","Course of Action","E",40,"Statement: A large number of fake currency notes have been found in circulation in a state.\nCourses of action: I. Police should intensify the crackdown on gangs printing fake notes. II. Banks should be asked to teach people how to spot fake notes.",
  FIXED_IO[:],["One tackles the source and one protects the public.","Both are practical and proportionate.","Both follow."],"Enforcement + awareness both follow.","Only I — awareness is a valid step too.",keep=2)
q("B-LR-09","LR","Cause & Effect","E",40,"I. A large number of people have shifted to electric scooters this year.\nII. Petrol prices increased steeply early this year.",
  CE[:],["Which came first?","Higher petrol prices push people to alternatives.","II is the cause and I is its effect."],"Price shock → behaviour change.","I causes II — reversed.",keep=1)
q("B-LR-10","LR","Cause & Effect","M",45,"I. Schools in the region have announced a week's holiday.\nII. Several roads in the region are flooded.",
  CE[:],["Does either one directly cause the other?","A holiday doesn't flood roads; flooding alone may or may not close schools.","Both most likely come from heavy rain → effects of a common cause."],"If neither clearly causes the other, look for a hidden common cause.","II causes I — possible, but the common cause (rain) fits better.",keep=3)
q("B-LR-11","LR","Syllogism","E",45,"Statements: Some doctors are singers. All singers are dancers.\nConclusions: I. Some doctors are dancers. II. All dancers are doctors.",
  FIXED_IO[:],["Doctor-singers are inside 'singers', which is inside 'dancers'.","So those doctors are dancers.","I follows; II is not certain. Only I."],"Some + All → Some (in the same direction).","Both — 'all dancers are doctors' reverses the inclusion.",keep=0)
q("B-LR-12","LR","Syllogism","M",50,"Statements: Some apples are mangoes. Some mangoes are bananas.\nConclusions: I. Some apples are bananas. II. No apple is a banana.",
  ["Only I follows","Only II follows","Either I or II follows","Neither I nor II follows"],
  ["Neither conclusion is definite on its own.","But I and II are a complementary pair: one of them must be true.","Either I or II follows."],"'Some A are B' + 'No A is B' with the same subject and predicate → Either-or.","Neither — missing the complementary pair.",keep=2)
q("B-LR-13","LR","Series","E",35,"Find the next term: 3, 7, 15, 31, 63, ?",
  ["127","125","126","129"],["Each term relates to the one before.","×2 + 1.","63 × 2 + 1 = 127."],"Near-doubling → check ×2±1; also 2ⁿ−1.","125 — guessing a nearby number.",chk=63*2+1)
q("B-LR-14","LR","Series","E",35,"Find the next term: 4, 9, 25, 49, 121, ?",
  ["169","144","143","196"],["Each term is a perfect square.","2², 3², 5², 7², 11² — squares of primes.","Next prime 13 → 169."],"Squares → check the bases (prime? consecutive?).","144 — 12 isn't prime.",chk=13*13)
q("B-LR-15","LR","Blood Relations","E",40,"A is the brother of B. B is the sister of C. C is the father of D. How is A related to D?",
  ["Uncle","Father","Grandfather","Cousin"],["A, B and C are siblings.","C is D's father.","A (male) is the father's brother → uncle."],"Draw a family tree: + for male, − for female.","Father — C is the father, not A.")
q("B-LR-16","LR","Analogy","E",35,"BDF : CEG :: MOQ : ?",
  ["NPR","NOP","LNP","OQS"],["Compare the letters position by position.","B→C, D→E, F→G: each letter +1.","M→N, O→P, Q→R = NPR."],"Use letter numbers: B2 D4 F6 → C3 E5 G7.","OQS — +2 instead of +1.",chk="NPR")
q("B-LR-17","LR","Binary Logic","M",70,"Exactly one of P, Q and R is lying. P says, 'Q is lying.' Q says, 'R is telling the truth.' R says, 'I am telling the truth.' Who is lying?",
  ["P","Q","R","Cannot be determined"],["Test each person as the liar.","If Q lies, P is truthful, and R must be truthful — but then Q's claim is true. Contradiction. If R lies, P's claim (Q lies) is false. Contradiction.","If P lies: Q and R are truthful, consistent → P."],"Exactly-one-liar puzzles: test each case and keep the one without a contradiction.","Q — P accuses Q, but the accusation itself is the lie.")
q("B-LR-18","LR","Calendar","M",50,"What day of the week was 15 August 1947?",
  ["Friday","Thursday","Saturday","Sunday"],["Count odd days.","1600 → 0, 300 → 1 (adds to 1), 46 years → 46 + 11 leap = 57 → 1, Jan–Jul 1947 = 212 days → 2, plus 15 → 1.","Total odd days 1 + 1 + 2 + 1 = 5 → Friday."],"Odd-days method; year codes help.","Thursday — off by one in the century count.",chk=datetime.date(1947,8,15).strftime("%A"))
q("B-LR-19","LR","Clocks","E",30,"How many times do the hands of a clock coincide in a day (24 hours)?",
  ["22","24","23","44"],["They coincide once every 65 5/11 minutes, not every hour.","In 12 hours they coincide 11 times.","In 24 hours, 22 times."],"Coincide 22, opposite 22, at right angles 44 times a day.","24 — assuming once per hour.",chk=22)
q("B-LR-20","LR","Coding-Decoding","E",45,"In a code, TEACHER is written as VGCEJGT. How is STUDENT written in that code?",
  ["UVWFGPV","UVWEGPV","TUVFGPV","UVWFGOV"],["Compare T→V, E→G …","Each letter moves +2.","S→U, T→V, U→W, D→F, E→G, N→P, T→V = UVWFGPV."],"Check the first 2 and last 2 letters to eliminate options fast.","UVWEGPV — D+1 slip.",chk="".join(chr(ord(c)+2) for c in "STUDENT"))

# ------------------------------------------------------------------ GE A / B
GE = [
 ("A-GE-01","Prepositions","She has been working at this firm ___ 2019.",["since","for","from","by"],"'since' + a point in time; 'for' + a duration.","'for' — used with a duration (for 5 years)."),
 ("A-GE-02","Articles","He is ___ honest man.",["an","a","the","no article"],"The article depends on the SOUND: 'honest' starts with a vowel sound (the h is silent).","'a' — looking at the letter h, not the sound."),
 ("A-GE-03","Tenses","By the time we reached the station, the train ___.",["had left","has left","left","was leaving"],"Earlier of two past actions → past perfect.","'left' — the simple past loses the sequence."),
 ("A-GE-04","Conjunctions","___ he was tired, he finished the report.",["Although","Because","Unless","So"],"Contrast between tiredness and finishing → a concession word.","'Because' — the meaning is opposite, not cause."),
 ("A-GE-05","Adverbs","She sang ___ at the concert.",["beautifully","beautiful","beauty","beautify"],"Modifying the verb 'sang' → an adverb (-ly).","'beautiful' — an adjective can't modify a verb."),
 ("A-GE-06","Subject-Verb Agreement","Neither the manager nor the employees ___ aware of the change.",["were","was","is","has been"],"Neither…nor: the verb agrees with the nearer subject ('employees' → plural).","'was' — agreeing with 'manager'."),
 ("A-GE-07","Idioms","Choose the meaning of the idiom: 'to turn over a new leaf'.",["to start behaving in a better way","to read a book quickly","to change jobs often","to plant trees"],"An idiom is not literal; think of a fresh page in life.","'to read a book quickly' — the literal reading."),
 ("A-GE-08","Contextual Vocabulary","The witness's account was so LUCID that the jury had no doubts. 'Lucid' means:",["clear","confusing","lengthy","emotional"],"The context clue is 'no doubts', so the account was easy to understand.","'lengthy' — unrelated to doubts."),
 ("A-GE-09","Figures of Speech","Identify the figure of speech: 'The classroom was a zoo.'",["Metaphor","Simile","Personification","Hyperbole"],"A direct comparison without like or as → metaphor.","'Simile' — that needs like or as."),
 ("A-GE-10","Active & Passive Voice","Choose the passive form: 'The committee will announce the results tomorrow.'",["The results will be announced by the committee tomorrow.","The results would be announced by the committee tomorrow.","The results will announce by the committee tomorrow.","The results are announced by the committee tomorrow."],"will + V1 → will be + V3; the tense stays the same.","'would be' — the tense changed."),
 ("B-GE-01","Prepositions","He is accused ___ stealing the documents.",["of","for","with","about"],"Fixed pairing: accused OF (but charged WITH).","'for' — that goes with 'blamed for'."),
 ("B-GE-02","Pronouns","Between you and ___, this plan will not work.",["me","I","myself","mine"],"After a preposition (between) → the object pronoun.","'I' — sounds formal but is wrong."),
 ("B-GE-03","Tenses","If I ___ you, I would accept the offer.",["were","was","am","had been"],"Imaginary present → subjunctive 'were' for all persons.","'was' — common in speech, wrong in exams."),
 ("B-GE-04","Determiners","There is ___ milk left in the jug; we need to buy more.",["little","few","a few","many"],"Uncountable noun + almost none → 'little' (not 'a little').","'few' — used with countable nouns."),
 ("B-GE-05","Adverbs","The new policy will ___ affect small businesses.",["adversely","adverse","adversity","adversary"],"Modifying the verb 'affect' → an adverb.","'adverse' — an adjective."),
 ("B-GE-06","Conjunctions","Hardly had I reached home ___ it started raining.",["when","than","then","that"],"Fixed pairs: hardly/scarcely…WHEN; no sooner…THAN.","'than' — that goes with 'no sooner'."),
 ("B-GE-07","Idioms","Choose the meaning of the idiom: 'a blessing in disguise'.",["something that seems bad at first but turns out good","a gift given secretly","a person who hides their talent","a lucky escape from danger"],"Disguise = it looks like something else at first.","'a gift given secretly' — too literal."),
 ("B-GE-08","Contextual Vocabulary","His FRUGAL lifestyle allowed him to save enough to start a business. 'Frugal' means:",["economical","lavish","careless","lazy"],"Context: frugal → saved money.","'lavish' — the opposite."),
 ("B-GE-09","Figures of Speech","Identify the figure of speech: 'The wind whispered through the trees.'",["Personification","Metaphor","Simile","Alliteration"],"A human action (whispering) given to a non-human thing → personification.","'Metaphor' — close, but the human trait makes it personification."),
 ("B-GE-10","Active & Passive Voice","Choose the passive form: 'Who wrote this letter?'",["By whom was this letter written?","Who was this letter written?","By whom this letter was written?","Whom was written this letter?"],"Who → By whom; the past tense → was + V3; keep question order.","'By whom this letter was written?' — statement order in a question."),
]
for id, ch, text, opts, rule, trap in GE:
    q(id, "GE", ch, "E", 30, text, opts, ["Read the whole sentence; find the word the blank connects to.", "Rule: " + rule, "Answer: " + opts[0] + ". " + rule], rule, trap)

# ------------------------------------------------------------------ EMV A / B
emv("A-EMV-01","At a petrol pump, the attendant mistakenly gives you ₹200 extra change. What should you do?",
    ["Return the extra ₹200 to the attendant right away","Keep it, since it was the attendant's mistake","Donate the ₹200 to charity","Return it only if the attendant asks"],
    "Honesty: the money isn't yours, and the attendant may have to pay for the shortfall. Return it at once.","'Donate it' — sounds noble, but it isn't your money to give.")
emv("A-EMV-02","A government clerk asks you for ₹500 'speed money' to process your passport verification, although you have paid the official fee. What should you do?",
    ["Refuse, and if pressured, report it through the official grievance or anti-corruption channel","Pay, since everyone does it","Argue loudly and create a scene in the office","Pay now and complain on social media later"],
    "Bribery is illegal. Refuse, and use the proper channel to report it.","'Create a scene' — the right intent but an extreme, unproductive method.")
emv("A-EMV-03","An agent offers to 'manage' your shop's trade licence for three times the official fee, with no receipt. What should you do?",
    ["Apply through the official process and pay only the prescribed fee against a receipt","Pay the agent; it saves time","Pay the agent but ask for a discount","Run the shop without a licence"],
    "A lawful fee comes with a receipt; a 'management' fee without one is a bribe in disguise.","'Ask for a discount' — still paying an illegitimate fee.")
emv("A-EMV-04","Your team needs images for a client presentation. You find great photos on a photographer's website marked 'All rights reserved'. What should you do?",
    ["Use licensed or royalty-free images, or get the photographer's permission","Use them, since the presentation is only for one client","Use them and credit the photographer","Crop out the watermark and use them"],
    "'All rights reserved' means you need permission or a licence. Giving credit is not permission.","'Use them with credit' — credit ≠ licence (the most common trap).")
emv("A-EMV-05","A friend asks to see your completed assignment 'just for reference' the day before it is due. What should you do?",
    ["Help explain the concepts, but do not share your solution","Share it; friends help each other","Share it but ask them to change a few words","Refuse and stop talking to them"],
    "Academic integrity, but stay helpful: teach the concept, don't hand over work to copy.","'Refuse and stop talking' — too extreme; kindness and integrity can go together.")
emv("A-EMV-06","Over dinner, a friend who works at a competitor asks about your company's upcoming product pricing. What should you do?",
    ["Politely decline, as the information is confidential","Share only rough numbers","Share it, since your friend is trustworthy","Give false numbers to mislead them"],
    "Confidential information stays confidential, even 'roughly'. Decline politely without lying.","'Share rough numbers' — still a breach.")
emv("A-EMV-07","You notice a senior repeatedly mocking a colleague with offensive comments in team chats. What should you do?",
    ["Support the colleague and report the behaviour through the formal channel (HR / Internal Committee)","Ignore it; it's not your business","Publicly abuse the senior in the same chat","Post screenshots on social media"],
    "Harassment needs action through the proper channel, together with support for the victim.","'Post screenshots' — exposes the victim and bypasses the process.")
emv("A-EMV-08","A vendor whose contract is up for renewal sends an expensive watch to your home before Diwali. What should you do?",
    ["Politely return it and inform your manager as per the company's gift policy","Keep it; it's a festival gift","Keep it but don't let it affect your decision","Give it to a colleague"],
    "A costly gift from a vendor seeking business creates a conflict. Return it and disclose it.","'Keep it but stay neutral' — the appearance of bias still matters.")
emv("A-EMV-09","You discover an error in a report you have already submitted: it overstated sales by 5%. What should you do?",
    ["Inform your manager promptly and submit a corrected report","Keep quiet, since nobody noticed","Fix it quietly in next month's report","Blame the data team"],
    "Own the mistake, disclose it early and correct it.","'Fix it next month' — hides the error and misleads decisions.")
emv("A-EMV-10","You are on an interview panel and find that your cousin is one of the candidates. What should you do?",
    ["Disclose the relationship and step away from evaluating that candidate","Evaluate fairly without telling anyone","Give your cousin a slightly lower score to look fair","Ask your cousin to withdraw"],
    "Conflict of interest → disclose it and recuse yourself. Fairness has to be seen, not only intended.","'Evaluate fairly without telling' — undisclosed conflict.",ch="Conflict of Interest")
emv("B-EMV-01","You find a wallet with ₹5,000 and an ID card on a metro train. What should you do?",
    ["Hand it to the metro staff or police, or contact the owner using the ID","Keep the cash and post the ID card back","Leave it where it is","Keep it until someone advertises for it"],
    "Return lost property through an official or direct channel.","'Leave it' — passive; someone else may take it.")
emv("B-EMV-02","A traffic policeman stops you for not wearing a seatbelt and suggests you 'settle it here' for ₹200 instead of a ₹1,000 challan. What should you do?",
    ["Pay the official challan and get a receipt","Pay the ₹200; it's cheaper","Argue that seatbelts are unnecessary","Drive off"],
    "Accept the lawful penalty for your mistake; never bribe, however small the amount.","'₹200 is cheaper' — still a bribe.")
emv("B-EMV-03","As a manager, you find your best-performing employee has been falsifying small travel bills. What should you do?",
    ["Follow company policy consistently: investigate and take proportionate action, regardless of performance","Ignore it because of the good performance","Fire the employee immediately without an inquiry","Quietly ask them to stop, and do nothing else"],
    "Apply the rules equally, with due process and a proportionate response.","'Fire immediately' — skips due process (extreme).")
emv("B-EMV-04","A friend offers you a pirated copy of a paid design software for your freelance project. What should you do?",
    ["Use a licensed version or a free, open-source alternative","Use the pirated copy just for this one project","Use it and buy a licence later if the project pays","Use a cracked trial version"],
    "Software piracy breaks copyright law. There are always legal alternatives.","'Just this once' — still illegal.")
emv("B-EMV-05","In a group project, one member has done no work but asks to be listed as a contributor. What should you do?",
    ["Ask them honestly to contribute now; if they don't, report the contributions accurately to the professor","List them anyway to avoid conflict","Remove their name without telling them","Do their part secretly"],
    "Give them a fair chance first, then report honestly.","'List them anyway' — misrepresents the work.")
emv("B-EMV-06","You notice your factory discharging untreated waste into a river at night. What should you do?",
    ["Raise it with management, and if ignored, report it to the pollution control authority","Ignore it, since your job may be at risk","Post a video online immediately","Stop working at the factory"],
    "Escalate step by step: internally first, then to the regulator.","'Post online immediately' — skips the proper escalation.")
emv("B-EMV-07","During an online test, you receive a message containing the answer key. What should you do?",
    ["Do not use it, and inform the exam authority","Check only to confirm the answers you are unsure of","Forward it to friends so everyone has an equal chance","Ignore it and continue without telling anyone"],
    "Don't use it, and protect the exam's fairness by reporting it.","'Ignore silently' — fair to you, but the leak continues.")
emv("B-EMV-08","A customer was overcharged ₹1,200 by your billing system and did not notice. What should you do?",
    ["Inform the customer and refund the amount","Keep it, since the system made the error","Refund only if the customer complains","Give a discount voucher instead of a refund"],
    "Correct the mistake proactively and refund what isn't yours.","'Refund only if they complain' — passive dishonesty.")
emv("B-EMV-09","Your boss asks you to tell a client the shipment 'has left' when it hasn't, to buy time. What should you do?",
    ["Give the client an honest update with a realistic delivery date, and explain your concern to the boss","Say it has left, as instructed","Avoid the client's calls","Tell the client your boss is lying"],
    "Be honest with the client and respectful to the boss.","'Tell the client your boss is lying' — unprofessional (extreme).")
emv("B-EMV-10","As purchase manager, you must choose between suppliers, and one of them is owned by your spouse. What should you do?",
    ["Disclose the interest to management and recuse yourself from the decision","Choose your spouse's firm if its price is lowest","Reject your spouse's firm to avoid gossip","Decide quietly on merit"],
    "A conflict of interest must be disclosed, and you step aside. Merit alone doesn't fix it.","'Choose if cheapest' — still an undisclosed conflict.",ch="Conflict of Interest")

# ------------------------------------------------------------------ build + verify
def num(s):
    s = s.replace(",", "").replace("₹", "")
    m = re.search(r"-?\d+/\d+", s)
    if m:
        a, b = m.group().split("/"); return Fraction(int(a), int(b))
    m = re.search(r"-?\d+(\.\d+)?", s)
    return Fraction(m.group()) if m else None

errors, out = [], []
for it in Q:
    correct = it["o"][0] if it["keep"] is None else it["o"][it["keep"]]
    if it["chk"] is not None:
        c = it["chk"]
        if isinstance(c, str):
            ok = correct == c
        else:
            v = num(correct); ok = v is not None and abs(float(v) - float(c)) < 0.01
        if not ok: errors.append(f"{it['id']}: option '{correct}' != computed {c}")
    if len(set(it["o"])) != 4: errors.append(f"{it['id']}: options not 4 distinct")
    if len(it["h"]) != 3: errors.append(f"{it['id']}: hints != 3")
    opts = it["o"][:]
    if it["keep"] is None:
        random.Random(it["id"]).shuffle(opts)
        a = opts.index(correct)
    else:
        a = it["keep"]
    out.append({k: it[k] for k in ("id","sec","ch","diff","t","q","h","trick","trap")} | {"o": opts, "a": a, "set": it["id"][0]})

ids = [x["id"] for x in out]
assert len(ids) == len(set(ids)), "duplicate ids"
from collections import Counter
print("by set/section:", sorted(Counter((x["set"], x["sec"]) for x in out).items()))
print("answer position spread:", Counter(x["a"] for x in out))
if errors:
    print("ERRORS:\n" + "\n".join(errors)); sys.exit(1)
json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, separators=(",", ":"))
print("OK", len(out), "questions written")
