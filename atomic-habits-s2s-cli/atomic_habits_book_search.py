"""
Book Search Module for Atomic Habits Voice Agent

This module provides comprehensive content management and search functionality
for the Atomic Habits book, including:
- Detailed chapter summaries
- Searchable stories and examples
- Topic summaries from the mindmap
"""

import yaml
from pathlib import Path
from typing import Optional


# =============================================================================
# STORIES DATABASE - All stories and examples from Atomic Habits
# =============================================================================

STORIES = {
    "british_cycling": {
        "title": "British Cycling and the Aggregation of Marginal Gains",
        "characters": ["Dave Brailsford"],
        "chapter": "1",
        "summary": """In 2003, British Cycling hired Dave Brailsford as performance director. British cyclists had been
mediocre for nearly a century - they had won just one gold medal in 100 years. Brailsford believed in 'the
aggregation of marginal gains' - improving everything by just 1 percent. His team redesigned bike seats, rubbed
alcohol on tires for better grip, tested different massage gels for faster muscle recovery, and even painted the
inside of the team truck white to spot dust that might compromise bike performance. They tested different fabrics
in wind tunnels and had riders wear electrically heated shorts to maintain ideal muscle temperature. Within five
years, British cyclists dominated the road and track at the 2008 Olympics, winning 60% of gold medals. At the
2012 London Olympics, they set 9 Olympic records and 7 world records. That same year, Bradley Wiggins became the
first British cyclist to win the Tour de France.""",
        "lesson": "Small improvements in many areas compound into remarkable results over time.",
        "concepts": ["compound effect", "marginal gains", "1% improvement", "systems"]
    },

    "james_clear_injury": {
        "title": "James Clear's Baseball Injury and Recovery",
        "characters": ["James Clear"],
        "chapter": "introduction",
        "summary": """As a sophomore in high school, James Clear was hit in the face with a baseball bat when a teammate
took a full swing that connected with his nose. The impact was severe - his brain swelled, he had multiple
skull fractures, and his nose was shattered. He was placed in a medically induced coma. His recovery took years.
When he finally returned to baseball in college, he started at the bottom as a benchwarmer. Rather than trying
to make dramatic changes, he focused on tiny improvements: going to bed a little earlier, keeping his room clean,
lifting weights consistently. By his senior year, he was selected as the top male athlete at Denison University
and named to the ESPN Academic All-America Team. This experience taught him the power of small habits.""",
        "lesson": "Consistent small habits can lead to remarkable transformations over time.",
        "concepts": ["compound effect", "small habits", "consistency", "recovery"]
    },

    "vietnam_heroin": {
        "title": "Vietnam War Heroin Addiction",
        "characters": ["Lee Robins"],
        "chapter": "7",
        "summary": """During the Vietnam War, heroin use among U.S. soldiers reached epidemic proportions - an estimated
35% of service members had tried heroin and 20% were addicted. Congressman Robert Steele and researcher Lee
Robins were sent to investigate. Everyone expected the soldiers to remain addicts when they returned home. But
when Robins followed up, she found something remarkable: only 5% of addicts relapsed within a year of returning
to the US, and only 12% relapsed within three years. This was dramatically lower than typical relapse rates of
90%. The radical change in environment - leaving Vietnam where drugs were everywhere for suburban America where
they weren't - made quitting much easier. The cues and context that triggered drug use were simply absent.""",
        "lesson": "Environment dramatically influences behavior. Changing your environment can make breaking bad habits much easier.",
        "concepts": ["environment design", "cue removal", "self-control", "context"]
    },

    "photography_class": {
        "title": "The Photography Class Quantity vs Quality Experiment",
        "characters": ["Jerry Uelsmann"],
        "chapter": "11",
        "summary": """Professor Jerry Uelsmann at the University of Florida divided his film photography students into
two groups. The 'quantity' group would be graded solely on the number of photos they produced - 100 photos for
an A, 90 for a B, and so on. The 'quality' group only needed to submit one photo, but it had to be nearly
perfect. At the end of the semester, something surprising happened: the best photos were all produced by the
quantity group. While the quality group sat around theorizing about perfection and debating the best approach,
the quantity group was busy taking photos, experimenting, learning from mistakes, and honing their skills through
practice. They were in motion vs just in action.""",
        "lesson": "Action beats perfection. The best way to learn is through repetition and practice, not theorizing.",
        "concepts": ["motion vs action", "practice", "repetition", "learning"]
    },

    "cat_escape_puzzle": {
        "title": "Thorndike's Cat Puzzle Box Experiment",
        "characters": ["Edward Thorndike"],
        "chapter": "3",
        "summary": """Psychologist Edward Thorndike conducted famous experiments in the 1890s where he placed cats inside
a puzzle box. The cats could escape by performing a specific action like pressing a lever or pulling a loop.
Initially, cats would scratch and claw randomly until accidentally triggering the escape mechanism. But with
each trial, cats escaped faster. After 20-30 attempts, the behavior became automatic - cats would immediately
perform the correct action upon being placed in the box. Thorndike described this as the Law of Effect: behaviors
followed by satisfying consequences tend to be repeated, while behaviors followed by unpleasant consequences
tend to diminish. This became the foundation for understanding how habits form.""",
        "lesson": "Behaviors that are rewarded get repeated. This is the basis of the habit loop.",
        "concepts": ["habit loop", "reward", "law of effect", "reinforcement"]
    },

    "los_angeles_lakers": {
        "title": "Pat Riley and the Los Angeles Lakers CBE Method",
        "characters": ["Pat Riley", "Magic Johnson"],
        "chapter": "20",
        "summary": """Pat Riley coached the Los Angeles Lakers to multiple NBA championships. After winning the 1986
championship, the team started the next season poorly. Riley introduced the Career Best Effort (CBE) program.
He tracked statistics for each player - not just points, but rebounds, assists, steals, and more. Each player
was asked to improve by just 1% over their career best in at least one statistic. It seems like such a tiny
amount, but when each player improved just slightly, the cumulative effect was enormous. The Lakers went on to
win back-to-back championships in 1987 and 1988. Riley later said, 'Sustaining an effort is the most important
thing for any enterprise.'""",
        "lesson": "Small, consistent improvements across a team (or system) compound into championship-level performance.",
        "concepts": ["CBE method", "1% improvement", "measurement", "reflection", "compound effect"]
    },

    "hospital_cafeteria": {
        "title": "Massachusetts General Hospital Cafeteria Redesign",
        "characters": ["Anne Thorndike"],
        "chapter": "6",
        "summary": """Anne Thorndike, a physician at Massachusetts General Hospital, wanted to improve the eating habits
of thousands of hospital employees and visitors without changing their willpower. Instead of educating people
about nutrition, she redesigned the cafeteria environment. Water was placed in baskets near the food stations
and by every cash register. Over the next three months, soda sales dropped by 11.4% while water sales increased
by 25.8%. Nobody was told to drink more water - the environment simply made it the obvious choice. The six
primary food and drink stations were redesigned to include more healthy options at eye level. Healthy food sales
increased while unhealthy food sales decreased.""",
        "lesson": "Environment design is more powerful than motivation. Make the healthy choice the obvious choice.",
        "concepts": ["environment design", "choice architecture", "visual cues", "obvious"]
    },

    "paper_clip_strategy": {
        "title": "Trent Dyrsmid's Paper Clip Strategy",
        "characters": ["Trent Dyrsmid"],
        "chapter": "16",
        "summary": """In 1993, Trent Dyrsmid was a stockbroker in a suburb of Vancouver. He began each morning with two
jars on his desk. One contained 120 paper clips, the other was empty. Each time he made a sales call, he moved
one paper clip from the full jar to the empty jar. He wouldn't stop until all 120 clips had been moved. Within
18 months, Dyrsmid was bringing in $5 million to his firm. Eventually he was making over $75,000 per year - a
significant sum in his early twenties. The visual measurement of his progress kept him motivated and on track.""",
        "lesson": "Visual progress measurement makes habits satisfying and helps maintain consistency.",
        "concepts": ["habit tracking", "visual progress", "measurement", "satisfying"]
    },

    "victor_hugo_deadline": {
        "title": "Victor Hugo and The Hunchback of Notre Dame Deadline",
        "characters": ["Victor Hugo"],
        "chapter": "14",
        "summary": """In the summer of 1830, Victor Hugo was struggling to write The Hunchback of Notre Dame. His
publisher had set a deadline of February 1831, but Hugo had spent the year entertaining guests and pursuing
other projects. With the deadline looming, Hugo devised a strange plan: he collected all of his clothes and
had his assistant lock them away. Left with nothing to wear except a large shawl, Hugo couldn't leave the house
and had no choice but to write. The strategy worked - The Hunchback of Notre Dame was published two weeks early
on January 14, 1831. This is an example of a commitment device: a choice you make in the present that locks in
better behavior in the future.""",
        "lesson": "Commitment devices can lock in good behavior by making bad habits impossible.",
        "concepts": ["commitment device", "friction", "make it difficult", "automation"]
    },

    "seinfeld_dont_break_chain": {
        "title": "Jerry Seinfeld's Don't Break the Chain Method",
        "characters": ["Jerry Seinfeld"],
        "chapter": "16",
        "summary": """A young comedian once asked Jerry Seinfeld for advice on how to become a better comic. Seinfeld
said the way to become a better comic is to write better jokes, and to write better jokes, you have to write
every day. He advised getting a big wall calendar and a red marker. For each day you write jokes, you put a big
red X over that day. 'After a few days you'll have a chain. Just keep at it and the chain will grow longer
every day. You'll like seeing that chain, especially when you get a few weeks under your belt. Your only job
next is to not break the chain.'""",
        "lesson": "Visual tracking creates momentum. The desire to maintain a streak becomes its own motivation.",
        "concepts": ["habit tracking", "streak", "visual progress", "never miss twice"]
    },

    "twyla_tharp_ritual": {
        "title": "Twyla Tharp's Morning Ritual",
        "characters": ["Twyla Tharp"],
        "chapter": "13",
        "summary": """Twyla Tharp, one of the greatest dancers and choreographers of the modern era, has a simple morning
ritual. Every day at 5:30 AM, she wakes up, puts on her workout clothes, walks out of her Manhattan apartment,
hails a cab, and tells the driver to take her to the Pumping Iron gym. The ride is her ritual. The moment she
tells the cabbie where to go, the workout has started. The ritual removes the need for motivation. She doesn't
have to decide whether to exercise - she just has to get in the cab. The routine automates the beginning of her
workout.""",
        "lesson": "Starting rituals reduce the friction of beginning a habit. Make starting automatic.",
        "concepts": ["ritual", "gateway habit", "make it easy", "starting"]
    },

    "asch_conformity": {
        "title": "Solomon Asch's Conformity Experiments",
        "characters": ["Solomon Asch"],
        "chapter": "9",
        "summary": """In the 1950s, psychologist Solomon Asch invited subjects into a room with a group of people who
were secretly actors. They were shown a card with one line on it, then a second card with three lines. They
had to say which line on the second card matched the first - an obvious answer. The actors would sometimes
unanimously give the wrong answer. Faced with group pressure, subjects went along with the incorrect answer
37% of the time. Some conformed to fit in while privately disagreeing, while others actually began doubting
their own perception. The experiments showed how powerfully social environment shapes our behavior.""",
        "lesson": "We naturally imitate the habits of our social group. Join cultures where your desired behavior is normal.",
        "concepts": ["social norms", "imitation", "tribe", "belonging", "culture"]
    },

    "polgar_sisters": {
        "title": "The Polgar Sisters Chess Prodigies",
        "characters": ["Laszlo Polgar", "Susan Polgar", "Sofia Polgar", "Judit Polgar"],
        "chapter": "9",
        "summary": """Laszlo Polgar, a Hungarian educational psychologist, believed geniuses are made, not born. Before
having children, he and his wife agreed to raise their children with intensive training in a single subject.
They chose chess. From an early age, all three daughters were immersed in chess. Their home was filled with
chess books, they studied chess for hours daily, and chess was treated as the normal activity of their household.
The results were extraordinary: Susan became a grandmaster at 15, Sofia achieved International Master status,
and Judit became the youngest grandmaster ever at age 15 and is considered the strongest female chess player
in history. The family environment made chess excellence the expected norm.""",
        "lesson": "Culture and environment dramatically shape what we consider normal and achievable.",
        "concepts": ["culture", "environment", "social norms", "family influence", "mastery"]
    },

    "steve_martin_comedy": {
        "title": "Steve Martin's 10-Year Comedy Journey",
        "characters": ["Steve Martin"],
        "chapter": "19",
        "summary": """Steve Martin began doing comedy in his teens. For years, he struggled in small clubs with tiny
audiences. He refined his act night after night, year after year. He performed in bars, at theme parks, anywhere
that would have him. He wasn't an overnight success - he was a 'ten-year overnight success.' Martin later wrote
that it took him 10 years to discover his comedic voice. What looked like sudden fame was actually the result of
thousands of hours of practice. The breakthrough happened gradually, then suddenly. He stuck with it through the
boring middle period when progress felt invisible.""",
        "lesson": "Mastery requires years of practice through the boring plateau when progress seems invisible.",
        "concepts": ["Goldilocks Rule", "boredom", "mastery", "plateau of latent potential", "persistence"]
    },

    "chris_rock_testing": {
        "title": "Chris Rock Testing Material in Small Clubs",
        "characters": ["Chris Rock"],
        "chapter": "20",
        "summary": """Before major performances, comedian Chris Rock visits small comedy clubs 40-50 times to test new
material. He stands on stage with a yellow legal pad, trying jokes and observing reactions. Most jokes don't
work. He keeps a notepad where he writes down which bits get laughs. Through dozens of small performances, he
discovers what works and refines his act. By the time he performs on a big stage, the material has been tested
and polished through continuous feedback and iteration. What audiences see as brilliance is actually the product
of systematic improvement.""",
        "lesson": "Excellence comes from continuous iteration and reflection, not one-time effort.",
        "concepts": ["deliberate practice", "reflection", "iteration", "feedback", "mastery"]
    },

    "eliud_kipchoge_journal": {
        "title": "Eliud Kipchoge's Training Journal",
        "characters": ["Eliud Kipchoge"],
        "chapter": "20",
        "summary": """Eliud Kipchoge, considered the greatest marathoner in history, keeps detailed notes of every
training session. After each run, he writes down his times, how he felt, and any observations. His journals
span decades. This practice allows him to learn from his past performances, identify patterns, and make small
adjustments. When Kipchoge broke the two-hour marathon barrier, it wasn't just physical ability - it was the
accumulation of years of systematic reflection and improvement documented in his journals.""",
        "lesson": "Systematic reflection and record-keeping enable continuous improvement over time.",
        "concepts": ["reflection", "habit tracking", "measurement", "deliberate practice"]
    },

    "michael_phelps_visualization": {
        "title": "Michael Phelps and Hicham El Guerrouj - Genetic Advantages",
        "characters": ["Michael Phelps", "Hicham El Guerrouj"],
        "chapter": "18",
        "summary": """Michael Phelps has the ideal body for swimming: long torso, relatively short legs, size 14 feet
that act like flippers, and a wingspan wider than his height. Hicham El Guerrouj, the world record holder in
the mile and 1500 meters, has the ideal body for running: tall, thin, extremely long legs relative to his torso.
If they switched sports, neither would excel. Phelps's body would be terrible for running; El Guerrouj's would
be inefficient for swimming. Both athletes found the arena that suited their genetic strengths. Success came
from matching their natural abilities to the right opportunity, not from fighting their nature.""",
        "lesson": "Choose habits and pursuits that align with your natural abilities. Genes don't determine destiny, but they do influence what works for you.",
        "concepts": ["genes", "natural abilities", "explore vs exploit", "personality"]
    },

    "cash_register_invention": {
        "title": "The Cash Register and Eliminating Employee Theft",
        "characters": ["James Ritty", "John Henry Patterson"],
        "chapter": "14",
        "summary": """James Ritty owned a saloon in Dayton, Ohio in the 1870s and was losing money because employees
were stealing from the till. On a boat to Europe, he observed a device that counted propeller rotations. This
inspired him to create a machine that would record each transaction. His 'Incorruptible Cashier' made it impossible
for employees to steal without detection. John Henry Patterson later bought Ritty's company and built it into
NCR. The lesson: rather than relying on willpower or trust, design systems that automate good behavior and make
bad behavior impossible.""",
        "lesson": "Technology and systems can automate good behavior and eliminate the opportunity for bad behavior.",
        "concepts": ["automation", "commitment device", "make it difficult", "one-time choices"]
    },

    "japanese_manufacturing": {
        "title": "Japanese Lean Manufacturing and Eliminating Waste",
        "characters": [],
        "chapter": "12",
        "summary": """Japanese manufacturers revolutionized production by obsessively eliminating unnecessary steps. They
call it 'lean production' - removing every form of waste, or 'muda.' Toyota factories are famous for this approach.
Workers continually look for ways to reduce the time and effort needed for each task. Even small improvements -
like repositioning a bin to save two seconds of reaching - compound across thousands of repetitions. The lesson
applies to habits: reduce the number of steps between you and your good habits, increase the steps between you
and bad habits.""",
        "lesson": "Reduce friction for good behaviors by eliminating unnecessary steps.",
        "concepts": ["friction", "make it easy", "least effort", "environment design"]
    },

    "supernormal_stimuli": {
        "title": "Supernormal Stimuli and Greylag Geese",
        "characters": ["Niko Tinbergen"],
        "chapter": "8",
        "summary": """Biologist Niko Tinbergen discovered that animals respond to exaggerated versions of natural stimuli.
Female greylag geese will try to roll giant artificial eggs - larger than any they'd naturally lay - back to
their nests, ignoring their own eggs. The bigger the egg, the more attractive it becomes. He called these
'supernormal stimuli.' Modern humans face similar challenges: junk food is a supernormal stimulus for calorie-
seeking instincts, social media is a supernormal stimulus for connection-seeking instincts, and pornography is
a supernormal stimulus for sexual instincts. These engineered versions of rewards hijack our natural response
systems.""",
        "lesson": "Modern environments often contain supernormal stimuli that hijack our ancient reward systems.",
        "concepts": ["attractive", "dopamine", "cravings", "junk food", "social media"]
    },

    "safeguard_soap": {
        "title": "Safeguard Soap in Pakistan",
        "characters": ["Stephen Luby"],
        "chapter": "15",
        "summary": """In the 1990s, health researcher Stephen Luby wanted to improve handwashing habits in Karachi,
Pakistan. He partnered with Procter & Gamble to distribute Safeguard soap. The soap wasn't more effective than
regular soap at killing germs, but it had a premium feel - it lathered well and smelled pleasant. The satisfying
sensory experience made handwashing feel rewarding. Over the following years, the rate of diarrhea and pneumonia
in participating neighborhoods dropped dramatically. The key wasn't education about germs - it was making the
behavior feel satisfying.""",
        "lesson": "Making a habit feel satisfying increases the likelihood it will be repeated. Add immediate pleasure to behaviors with delayed benefits.",
        "concepts": ["satisfying", "immediate reward", "sensory experience", "reinforcement"]
    },

    "habit_contract_bryan": {
        "title": "Bryan Harris's Habit Contract for Weight Loss",
        "characters": ["Bryan Harris"],
        "chapter": "17",
        "summary": """Entrepreneur Bryan Harris wanted to lose weight and used a habit contract to hold himself
accountable. He committed to tracking his food intake and weighing himself daily. The contract specified penalties:
if he missed a day, he'd pay his trainer. If he missed a weigh-in, he'd pay his wife. If he failed to reach his
target weight by a certain date, he'd pay both. The social accountability made the cost of failure immediate and
tangible. With this system in place, Bryan succeeded in losing the weight.""",
        "lesson": "Habit contracts with real consequences create immediate accountability that helps maintain commitment.",
        "concepts": ["accountability partner", "habit contract", "consequences", "social cost"]
    },

    "pointing_and_calling": {
        "title": "Japanese Railway Pointing-and-Calling Safety System",
        "characters": [],
        "chapter": "4",
        "summary": """Japanese rail workers use a system called 'pointing-and-calling' - when performing a task, they
point at what they're checking and call out the status: 'Signal is green!' Studies show this reduces errors by
up to 85%. The practice raises behavior from unconscious to conscious. The MTA in New York adopted a modified
version: requiring conductors to point at an indicator sign each time the train reaches a station. Pointing
at the sign forces awareness of the behavior. This illustrates how raising awareness of a habit can help control it.""",
        "lesson": "Pointing-and-calling raises unconscious behavior to conscious awareness, reducing mistakes.",
        "concepts": ["awareness", "pointing-and-calling", "habits scorecard", "automatic behavior"]
    },

    "ronan_byrne_bike": {
        "title": "Ronan Byrne's Netflix Exercise Bike",
        "characters": ["Ronan Byrne"],
        "chapter": "8",
        "summary": """Engineering student Ronan Byrne loved watching Netflix but knew he should exercise more. He
connected his exercise bike to a computer program that would only let Netflix run while he was cycling. If he
stopped pedaling, the show would pause. He had to cycle to keep watching. This is temptation bundling in action:
linking an action you want to do (watch Netflix) with an action you need to do (exercise). Byrne transformed
exercise from a chore into the price of admission for entertainment.""",
        "lesson": "Temptation bundling pairs a behavior you need to do with one you want to do, making necessary habits more attractive.",
        "concepts": ["temptation bundling", "attractive", "bundling", "motivation"]
    },

    "nerd_fitness": {
        "title": "Nerd Fitness Community Culture",
        "characters": ["Steve Kamb"],
        "chapter": "9",
        "summary": """Steve Kamb created Nerd Fitness, a fitness community specifically for self-proclaimed nerds and
geeks. Members bond over their love of video games, movies, and comics while supporting each other's fitness
goals. The genius is that it creates a tribe where being a nerd AND being fit is the normal identity. Rather
than joining a gym culture where they feel like outsiders, members find a community where their existing identity
is celebrated alongside their health goals. The behavior they want (exercising) becomes tied to the tribe they
want to join.""",
        "lesson": "Join a culture where your desired behavior is the normal behavior. The tribe reinforces the identity.",
        "concepts": ["tribe", "culture", "social norms", "identity", "belonging"]
    },

    "ice_cube_melting": {
        "title": "The Ice Cube Melting Analogy",
        "characters": [],
        "chapter": "1",
        "summary": """Imagine a room at 25 degrees. An ice cube sits on the table. You raise the temperature one
degree at a time: 26, 27, 28... nothing visible happens. Then at 32 degrees, the ice begins to melt. The one-
degree shift that caused melting was no different from the previous shifts - but it was the breakthrough moment.
This is how habits work. Progress is often invisible as it accumulates. Then suddenly, a threshold is crossed
and previous work compounds into visible results. We expect progress to be linear, but it's often exponential -
requiring patience through the 'plateau of latent potential.'""",
        "lesson": "Progress compounds invisibly until a breakthrough threshold is crossed. Be patient during the plateau of latent potential.",
        "concepts": ["compound effect", "plateau of latent potential", "breakthrough", "patience"]
    },

    "two_minute_examples": {
        "title": "Two-Minute Rule Examples",
        "characters": [],
        "chapter": "13",
        "summary": """The Two-Minute Rule states that when you start a new habit, it should take less than two minutes
to do. Examples: 'Read before bed each night' becomes 'Read one page.' 'Do thirty minutes of yoga' becomes
'Take out my yoga mat.' 'Study for class' becomes 'Open my notes.' 'Fold the laundry' becomes 'Fold one pair
of socks.' 'Run three miles' becomes 'Tie my running shoes.' The idea is that a habit must be established before
it can be improved. Master the art of showing up. The goal is to make starting so easy you can't say no, then
trust that the right thing will happen once you begin.""",
        "lesson": "Scale any habit down to a two-minute starter version. Master showing up before optimizing.",
        "concepts": ["two-minute rule", "gateway habit", "showing up", "make it easy"]
    }
}


# =============================================================================
# DETAILED CHAPTER SUMMARIES
# =============================================================================

CHAPTER_SUMMARIES = {
    "introduction": {
        "title": "Introduction: My Story",
        "detailed_summary": """James Clear opens with his personal story of transformation. As a high school sophomore,
he was hit in the face with a baseball bat, suffering severe brain swelling and multiple skull fractures. His
recovery took years. When he finally returned to baseball in college, he was a benchwarmer with no special
prospects. Rather than making dramatic changes, he focused on tiny improvements: better sleep, keeping his
room organized, consistent weight training. These small habits accumulated. By senior year, he was named to
ESPN's Academic All-America Team and selected as the top male athlete at his university.

This experience taught Clear that small habits, done consistently, lead to remarkable results over time. The
central thesis emerges: we overestimate what we can achieve in a moment and underestimate what we can achieve
through consistent small actions. The book promises to explain the science of how habits work and provide a
practical framework for building better habits in any area of life.""",
        "key_takeaways": [
            "Small habits compound into remarkable results over time",
            "Consistency matters more than intensity",
            "Your current trajectory matters more than your current position"
        ],
        "related_stories": ["james_clear_injury", "ice_cube_melting"]
    },

    "1": {
        "title": "The Surprising Power of Atomic Habits",
        "detailed_summary": """This chapter introduces the core philosophy of atomic habits: tiny changes that compound
into remarkable results. Clear uses the British Cycling team example - under Dave Brailsford, they made hundreds
of 1% improvements and went from near-total obscurity to dominating the Olympics and Tour de France.

The math is compelling: if you get 1% better each day for a year, you'll be 37 times better by year's end.
Conversely, getting 1% worse compounds into nearly zero. This is the compound interest of self-improvement.

Clear introduces the 'Plateau of Latent Potential' - the frustrating period when you're putting in effort but
not seeing results. Like an ice cube that doesn't melt until 32 degrees, habits often don't show visible
results until a critical threshold is crossed. Most people give up during this plateau, not realizing that
breakthrough is near.

The chapter critiques goal-setting. Goals are useful for setting direction but problematic for making progress
because: winners and losers have the same goals; achieving a goal is a momentary change; goals restrict happiness
to the future; and goals create a yo-yo effect. Instead, Clear advocates focusing on systems - the processes
that lead to results - rather than goals themselves. 'You do not rise to the level of your goals. You fall to
the level of your systems.'""",
        "key_takeaways": [
            "Habits are the compound interest of self-improvement",
            "1% better every day = 37x better in a year",
            "Focus on systems, not goals",
            "Breakthrough comes after the plateau of latent potential",
            "Small changes appear to make no difference until you cross a critical threshold"
        ],
        "related_stories": ["british_cycling", "ice_cube_melting"]
    },

    "2": {
        "title": "How Your Habits Shape Your Identity (and Vice Versa)",
        "detailed_summary": """This chapter revolutionizes how we think about behavior change by introducing three
layers of change: outcomes (what you get), processes (what you do), and identity (what you believe). Most
people focus on outcomes - losing weight, publishing a book, winning a championship. But the most effective
change starts with identity.

The difference between 'I'm trying to quit smoking' and 'I'm not a smoker' is profound. The first is outcome-
based; the second is identity-based. When your behavior and identity align, you're no longer pursuing change -
you're simply acting like the person you already believe yourself to be.

Identity emerges from habits through a two-step process: (1) Decide the type of person you want to be, and
(2) Prove it to yourself with small wins. Every action is a vote for the type of person you want to become.
No single vote determines the election, but as votes accumulate, a new identity forms.

The key insight: you don't have to be the person you've always been. Your habits can be designed to shape
whatever identity you choose. This shift from 'I want this outcome' to 'I am this type of person' makes habit
change feel natural rather than forced.""",
        "key_takeaways": [
            "True behavior change is identity change",
            "Three layers: outcomes, processes, identity",
            "Every action is a vote for your identity",
            "Ask 'Who is the type of person who could get this outcome?'",
            "Decide who you want to be, then prove it with small wins"
        ],
        "related_stories": []
    },

    "3": {
        "title": "How to Build Better Habits in 4 Simple Steps",
        "detailed_summary": """This chapter introduces the habit loop - the neurological feedback loop behind every
habit. Clear references Edward Thorndike's cat experiments: behaviors followed by satisfying consequences tend
to be repeated. From this emerges the four-stage habit loop: Cue → Craving → Response → Reward.

The CUE triggers your brain to initiate a behavior, noticing an opportunity for reward. The CRAVING is the
motivational force - not the habit itself, but the change in state it delivers. The RESPONSE is the actual
habit you perform. The REWARD satisfies the craving and teaches the brain which actions are worth remembering.

From this loop, Clear derives the Four Laws of Behavior Change:
- 1st Law (Cue): Make it obvious
- 2nd Law (Craving): Make it attractive
- 3rd Law (Response): Make it easy
- 4th Law (Reward): Make it satisfying

To break bad habits, invert the laws: make it invisible, unattractive, difficult, and unsatisfying.

The chapter positions these four laws as a simple framework that applies to any habit. The remainder of the
book explores each law in depth, providing specific strategies for implementation.""",
        "key_takeaways": [
            "All habits follow the same loop: cue → craving → response → reward",
            "The Four Laws: Make it obvious, attractive, easy, satisfying",
            "To break bad habits, invert the laws",
            "Habits are solutions to recurring problems",
            "The habit loop creates a neurological feedback pattern"
        ],
        "related_stories": ["cat_escape_puzzle"]
    },

    "4": {
        "title": "The Man Who Didn't Look Right",
        "detailed_summary": """This chapter opens with a story about a paramedic's wife who looked at her father-in-
law at a family gathering and said, 'I don't like the way Jim looks.' She couldn't explain why, but something
seemed off. She convinced him to go to the hospital, where doctors discovered a blocked artery. She had
unconsciously noticed subtle changes that indicated a heart problem.

This illustrates how habits become automatic and invisible. We pick up cues without conscious awareness. The
problem is that we can't change habits we don't notice. Clear introduces the Habits Scorecard - listing all
daily behaviors and marking each as positive, negative, or neutral. This raises unconscious behaviors to
conscious awareness.

The Japanese railway system's Pointing-and-Calling method demonstrates this principle: by pointing and calling
out observations, workers reduce errors by 85%. The act raises awareness from automatic to deliberate.

The key insight: behavior change starts with awareness. Before you can optimize your habits, you must first
see them. The Habits Scorecard makes the invisible visible, creating the foundation for intentional change.""",
        "key_takeaways": [
            "Habits become invisible as they become automatic",
            "You can't change habits you don't notice",
            "The Habits Scorecard raises awareness",
            "Pointing-and-calling reduces errors by 85%",
            "Awareness precedes behavior change"
        ],
        "related_stories": ["pointing_and_calling"]
    },

    "5": {
        "title": "The Best Way to Start a New Habit",
        "detailed_summary": """This chapter introduces implementation intentions - one of the most effective strategies
for building new habits. Research shows that people who make specific plans for when and where they will
perform a new behavior are significantly more likely to follow through.

The formula: 'I will [BEHAVIOR] at [TIME] in [LOCATION].' Rather than 'I will exercise more,' try 'I will
exercise for 30 minutes at 6:00 AM in my home gym.' Being specific eliminates the vague hopes that often fail.

Clear then introduces habit stacking - linking a new habit to an existing one. The formula: 'After [CURRENT
HABIT], I will [NEW HABIT].' For example: 'After I pour my morning coffee, I will meditate for one minute.'

This works because your current habits are already encoded in your brain. By linking new behaviors to old
ones, you create a natural reminder. The Diderot Effect shows how one purchase leads to another; habit
stacking uses the same principle positively.

The chapter provides guidance on selecting the right cue for habit stacking: choose habits that happen at the
right frequency and are specific about timing and location.""",
        "key_takeaways": [
            "Implementation intentions: 'I will [BEHAVIOR] at [TIME] in [LOCATION]'",
            "Habit stacking: 'After [CURRENT HABIT], I will [NEW HABIT]'",
            "Specificity increases follow-through",
            "Link new habits to established habits",
            "Choose cues that match your desired frequency"
        ],
        "related_stories": []
    },

    "6": {
        "title": "Motivation Is Overrated; Environment Often Matters More",
        "detailed_summary": """This chapter argues that environment shapes behavior more than motivation. Anne
Thorndike's hospital cafeteria experiment demonstrated this: by making water more visible and accessible,
water sales increased 25% without any educational intervention.

Clear explains that we are constantly shaped by environmental cues we don't consciously notice. Visual cues
are especially powerful because the brain has more neurons dedicated to vision than any other sense. Making
good habits obvious increases the likelihood of following through.

The chapter provides specific strategies: place your guitar in the middle of the living room if you want to
practice. Put fruit on the counter if you want to eat healthier. Lay out workout clothes the night before.
Make the cues of good habits visible.

Context also matters. Habits become associated with specific locations. The couch becomes associated with
watching TV; the bed with sleep (or insomnia). Creating designated spaces for different activities helps - a
chair for reading, a desk for work, a spot for exercise. When contexts are mixed, habits become mixed.

The key insight: design your environment for success. Don't rely on willpower when you can redesign your space
to make good habits the path of least resistance.""",
        "key_takeaways": [
            "Environment shapes behavior more than motivation",
            "Make cues of good habits visible",
            "Visual cues are especially powerful",
            "Create designated spaces for different activities",
            "Design your environment for success"
        ],
        "related_stories": ["hospital_cafeteria"]
    },

    "7": {
        "title": "The Secret to Self-Control",
        "detailed_summary": """This chapter challenges the common belief that successful people have superior willpower.
The Vietnam War heroin study reveals a stunning truth: when soldiers returned from Vietnam, where 20% had
become addicted to heroin, only 5% relapsed within a year - far below typical relapse rates. Why? The
environment had changed completely. The cues that triggered drug use were absent.

Clear argues that people with high self-control don't actually resist temptation better - they simply face
fewer temptations. They structure their lives to avoid situations that require willpower. 'Disciplined' people
are better at structuring their environment to minimize exposure to temptation.

The strategy for breaking bad habits is to invert the 1st Law: make it invisible. Reduce exposure to the cue.
If you can't get work done with your phone nearby, leave it in another room. If you eat too much junk food,
don't keep it in the house. If you watch too much TV, unplug it after each use.

Self-control is a short-term strategy, not a long-term one. It takes energy and eventually depletes. Instead
of relying on willpower, optimize your environment to make bad habits difficult and good habits automatic.""",
        "key_takeaways": [
            "People with 'self-control' face fewer temptations, not more willpower",
            "Environment change is more powerful than willpower",
            "Invert the 1st Law: make bad habits invisible",
            "Reduce exposure to cues that trigger bad habits",
            "Self-control is a short-term strategy"
        ],
        "related_stories": ["vietnam_heroin"]
    },

    "8": {
        "title": "How to Make a Habit Irresistible",
        "detailed_summary": """This chapter explores the neurological basis of craving. Dopamine, the brain's
'motivation molecule,' is released not just when we experience pleasure but when we anticipate it. The
anticipation of reward can be more motivating than the reward itself.

Clear explains the dopamine spike that occurs when a reward is possible but uncertain - this is why slot
machines and social media are so addictive. The brain has evolved to crave uncertainty because unpredictable
rewards are more motivating than guaranteed ones.

Modern products exploit this with 'supernormal stimuli' - exaggerated versions of natural rewards. Junk food
is a supernormal stimulus for calorie-seeking; social media for social connection; pornography for sexual
desire. These engineered versions hijack our natural reward systems.

The chapter introduces temptation bundling - pairing an action you want to do with one you need to do. Ronan
Byrne's Netflix-exercise bike is the perfect example. The formula: 'After [HABIT I NEED], I will [HABIT I
WANT].' Combined with habit stacking: 'After [CURRENT HABIT], I will [HABIT I NEED]. After [HABIT I NEED],
I will [HABIT I WANT].'""",
        "key_takeaways": [
            "Dopamine is released in anticipation, not just experience, of reward",
            "Make habits attractive by linking them with positive feelings",
            "Temptation bundling: pair what you need with what you want",
            "Modern environments contain supernormal stimuli",
            "Anticipation often motivates more than the reward itself"
        ],
        "related_stories": ["supernormal_stimuli", "ronan_byrne_bike"]
    },

    "9": {
        "title": "The Role of Family and Friends in Shaping Your Habits",
        "detailed_summary": """This chapter explores how social environment shapes our habits. Humans are wired to
imitate others - it was essential for survival in ancestral environments. We imitate the habits of three groups:

1. THE CLOSE: We absorb habits from family and friends. The Polgar sisters became chess prodigies partly
because chess was the norm in their household. We pick up habits from those we spend the most time with.

2. THE MANY: Solomon Asch's conformity experiments showed that people will give obviously wrong answers to
conform with a group. We prefer to fit in over being right. Group norms powerfully shape individual behavior.

3. THE POWERFUL: We imitate high-status individuals because status once meant survival. We copy the habits
of successful people in hopes of achieving similar results.

The strategy: join a culture where your desired behavior is the normal behavior. Steve Kamb's Nerd Fitness
community succeeds because fitness becomes part of 'nerd identity.' When belonging and behavior align, habit
change becomes natural.

The chapter warns that the downside of social influence is that we may conform to behaviors that don't serve
us. Choose your tribe carefully - you will become like them.""",
        "key_takeaways": [
            "We imitate the close, the many, and the powerful",
            "Join a culture where your desired behavior is normal",
            "Belonging to a tribe reinforces behavior",
            "Social conformity can work for or against you",
            "The tribe you join shapes who you become"
        ],
        "related_stories": ["asch_conformity", "polgar_sisters", "nerd_fitness"]
    },

    "10": {
        "title": "How to Find and Fix the Causes of Your Bad Habits",
        "detailed_summary": """This chapter examines the deeper motives beneath surface-level cravings. Every behavior
has a surface-level craving and an underlying motive. Smoking might satisfy a surface craving for nicotine,
but the underlying motive could be stress reduction or social connection.

Clear lists the fundamental underlying motives: conserve energy, obtain food and water, find love and reproduce,
connect and bond with others, win social acceptance and approval, reduce uncertainty, achieve status and
prestige. Our habits are modern solutions to ancient desires.

The insight: your current habits are not necessarily the best solutions to your underlying motives. Smoking
reduces stress, but so does exercise. Both address the same underlying need differently. This opens the
possibility of habit substitution - finding healthier behaviors that satisfy the same underlying motives.

The chapter introduces reframing as a powerful tool. Rather than viewing exercise as 'something I have to do,'
reframe it as 'something I get to do.' A wheelchair user might say, 'I don't have to exercise, I get to train
my body.' Changing 'have to' to 'get to' shifts the emotional association.

Motivation rituals can also prime behavior - doing something you enjoy immediately before a difficult habit
can change how you feel about it.""",
        "key_takeaways": [
            "Every behavior has a surface craving and underlying motive",
            "Current habits aren't always the best solutions to underlying needs",
            "Reframe habits to highlight benefits: 'have to' → 'get to'",
            "Motivation rituals can prime positive emotions",
            "Find better solutions for the same underlying motives"
        ],
        "related_stories": []
    },

    "11": {
        "title": "Walk Slowly, but Never Backward",
        "detailed_summary": """This chapter distinguishes between being in motion and taking action. Motion is
planning, strategizing, learning - it feels like progress but produces no results. Action is the behavior that
delivers outcomes. You can plan a diet forever (motion), but only eating differently (action) produces results.

The photography class experiment illustrates this perfectly: students graded on quantity produced better work
than those graded on quality. The quantity group practiced and improved; the quality group theorized without
practicing. Motion is useful but can become a form of procrastination.

Clear explains the neuroscience: habits form through repetition, not time. Performing a behavior once strengthens
the neural pathway slightly. With enough repetitions, the pathway becomes automatic - this is 'automaticity.'
The habit line is the threshold of repetitions where a behavior becomes automatic.

The key insight: if you want to master a habit, start with repetition, not perfection. The frequency of
practice matters more than the duration. The question is not 'How long does it take to build a habit?' but
'How many repetitions does it take?'""",
        "key_takeaways": [
            "Motion vs action: planning is not doing",
            "Habits form through repetition, not time",
            "Automaticity comes from crossing the habit line",
            "Frequency matters more than duration",
            "The quantity group beats the quality group"
        ],
        "related_stories": ["photography_class"]
    },

    "12": {
        "title": "The Law of Least Effort",
        "detailed_summary": """This chapter reveals a fundamental principle: given two options, we naturally gravitate
toward the one requiring less effort. Agriculture spread not because it was healthier but because it required
less energy than hunting. This 'law of least effort' shapes all behavior.

The strategy: reduce friction for good habits, increase friction for bad ones. Japanese manufacturers perfected
this with 'lean production' - eliminating every unnecessary step. The same applies to habits.

Prime your environment for future actions: lay out workout clothes the night before, prep vegetables after
buying groceries, unplug the TV after watching. These actions reduce friction for your next behavior.

Addition by subtraction means removing obstacles rather than adding features. Clear shares personal examples:
he doesn't own a television (removing the option to watch), stores his phone in a different room while working
(increasing friction), and keeps a water bottle on his desk (decreasing friction for hydration).

The insight: habits are easier to change when they fit the flow of your environment. Make good habits the path
of least resistance, and bad habits the path of most resistance.""",
        "key_takeaways": [
            "We naturally choose the path of least effort",
            "Reduce friction for good habits",
            "Increase friction for bad habits",
            "Prime your environment for future actions",
            "Addition by subtraction: remove obstacles"
        ],
        "related_stories": ["japanese_manufacturing"]
    },

    "13": {
        "title": "How to Stop Procrastinating by Using the Two-Minute Rule",
        "detailed_summary": """This chapter introduces the Two-Minute Rule: when you start a new habit, it should
take less than two minutes to do. 'Read before bed' becomes 'Read one page.' 'Run three miles' becomes 'Tie my
running shoes.' 'Study for class' becomes 'Open my notes.'

The principle: a habit must be established before it can be improved. Showing up is more important than the
full routine. If you can't become consistent with a two-minute behavior, you won't be consistent with a twenty-
minute one. Standardize before you optimize.

Clear uses Twyla Tharp as an example - her ritual isn't the workout, it's getting in the cab. Once she's in
the cab, the workout is effectively begun. These 'gateway habits' lead naturally to more productive behaviors.

Habit shaping takes this further: start with the easiest version and gradually build up. A person wanting to
become a morning exerciser might start by just putting on workout clothes. Then walking to the gym. Then
working out for five minutes. Each phase builds on the previous until the full habit is automatic.

The insight: stop trying to create perfect habits. Create small, easy habits that you can actually do, then
let them grow naturally.""",
        "key_takeaways": [
            "The Two-Minute Rule: scale habits down to two minutes",
            "Standardize before you optimize",
            "Master the art of showing up",
            "Gateway habits lead to productive routines",
            "Habit shaping: start easy, build gradually"
        ],
        "related_stories": ["twyla_tharp_ritual", "two_minute_examples"]
    },

    "14": {
        "title": "How to Make Good Habits Inevitable and Bad Habits Impossible",
        "detailed_summary": """This chapter explores commitment devices - choices made in the present that lock in
better behavior in the future. Victor Hugo locking away his clothes to force himself to write is a dramatic
example. The key is making a single decision that automatically controls future behaviors.

The cash register, invented to prevent employee theft, is another example. By recording every transaction
automatically, it removed the opportunity for stealing. Technology can serve as a commitment device.

Clear lists one-time actions that lock in good habits: buying a better mattress (sleep), setting up automatic
savings (finances), getting blackout curtains (sleep quality), buying smaller plates (eating less), using a
website blocker (focus), getting a dog (walking regularly), removing social media from phone (screen time).

The chapter explores automation through technology: scheduling bill payments, meal delivery subscriptions,
prescription auto-refills. These eliminate the need for ongoing decisions. The ultimate form of habit lock-in
is making the behavior automatic or the alternative impossible.

The insight: the best way to maintain good habits is to create an environment where maintaining them requires
no willpower at all.""",
        "key_takeaways": [
            "Commitment devices lock in future behavior",
            "One-time choices can automate good habits",
            "Technology can serve as a commitment device",
            "Make bad habits impossible when possible",
            "The best habits require no ongoing decisions"
        ],
        "related_stories": ["victor_hugo_deadline", "cash_register_invention"]
    },

    "15": {
        "title": "The Cardinal Rule of Behavior Change",
        "detailed_summary": """This chapter establishes the Cardinal Rule: what is immediately rewarded is repeated;
what is immediately punished is avoided. This creates a problem because many good habits have delayed rewards
(exercise, saving money, eating healthy) while many bad habits have immediate rewards (junk food, spending,
procrastinating).

Humans evolved in an immediate-return environment where actions had quick consequences. The modern world is a
delayed-return environment, creating a 'time inconsistency' - our brains still prefer immediate gratification.

The solution: add immediate satisfaction to habits with delayed benefits. The Safeguard soap study in Pakistan
demonstrated this - the pleasant lather and scent made handwashing immediately rewarding, leading to sustained
behavior change.

Clear suggests choosing rewards that reinforce identity. Saving money? Transfer a small amount to a 'trip
savings' account each time you skip an unnecessary purchase. The immediate reward aligns with the long-term
benefit.

The chapter warns against rewards that conflict with the habit's purpose - rewarding exercise with ice cream
undermines the goal. Choose rewards that reinforce the identity you're building.""",
        "key_takeaways": [
            "What is immediately rewarded is repeated",
            "Add immediate satisfaction to habits with delayed benefits",
            "Modern habits often have delayed rewards - add immediate ones",
            "Choose rewards that reinforce your desired identity",
            "Avoid rewards that conflict with the habit's purpose"
        ],
        "related_stories": ["safeguard_soap"]
    },

    "16": {
        "title": "How to Stick with Good Habits Every Day",
        "detailed_summary": """This chapter introduces habit tracking as a tool for making progress visible and
satisfying. Trent Dyrsmid's paper clip strategy transformed his sales career - moving clips from one jar to
another made each call visible and satisfying.

Habit tracking provides multiple benefits: it creates a visual cue (the tracker reminds you to act), it's
motivating (you don't want to break the streak), and it's satisfying (recording success feels good). Jerry
Seinfeld's 'don't break the chain' method uses this principle.

Clear advocates the rule of 'never miss twice.' Missing one day happens - life interrupts. But missing twice
starts a new habit of not doing the behavior. The first mistake is never the one that ruins you; it's the
spiral of repeated mistakes that follows.

The chapter also warns against Goodhart's Law: when a measure becomes a target, it ceases to be a good measure.
Optimizing for easy-to-track metrics can lead to gaming the system rather than achieving the real goal. Track
the right things, and use tracking as a tool rather than an obsession.

'Nonscale victories' matter - someone losing weight might track energy levels or clothing fit rather than just
pounds. Choose measurements that reflect true progress.""",
        "key_takeaways": [
            "Habit tracking makes progress visible and satisfying",
            "Don't break the chain - but never miss twice",
            "The first mistake doesn't ruin you; repeated mistakes do",
            "Beware of Goodhart's Law: gaming metrics",
            "Track meaningful measures, not just easy ones"
        ],
        "related_stories": ["paper_clip_strategy", "seinfeld_dont_break_chain"]
    },

    "17": {
        "title": "How an Accountability Partner Can Change Everything",
        "detailed_summary": """This chapter explores how social accountability adds immediate consequences to behavior.
Bryan Harris used a habit contract with financial penalties to lose weight - missing a check-in cost him money.
The threat of social or financial cost created immediate stakes.

A habit contract makes the consequences of violating your commitment explicit and public. It works because humans
deeply care about what others think. We want to be seen as reliable and consistent. The social cost of breaking
a public commitment is more immediate than the abstract cost of an unhealthy behavior.

The chapter notes that accountability partners should be carefully chosen - someone who cares about you but
will hold you accountable. Regular check-ins create consistent social pressure. The relationship itself can
become rewarding - you don't want to let your partner down.

Clear explains how governments use this principle: seat belt laws don't make seat belts more effective, but
the immediate threat of a fine creates consequences that motivate compliance.

The insight: we often need external pressure to overcome internal resistance. Accountability partners and
contracts create that pressure by making consequences immediate and social.""",
        "key_takeaways": [
            "Accountability partners add immediate social consequences",
            "Habit contracts make commitments explicit and public",
            "We care deeply about how others perceive us",
            "Choose accountability partners who will actually hold you accountable",
            "Immediate social cost outweighs abstract future benefits"
        ],
        "related_stories": ["habit_contract_bryan"]
    },

    "18": {
        "title": "The Truth About Talent (When Genes Matter and When They Don't)",
        "detailed_summary": """This chapter addresses the role of genetics in habit formation. Michael Phelps's body
is ideal for swimming; Hicham El Guerrouj's for running. Neither would excel if they switched sports. Genes
don't determine destiny, but they do influence what comes naturally.

Clear explains the 'Big Five' personality traits: openness, conscientiousness, extraversion, agreeableness, and
neuroticism. These are partly genetic and influence which habits feel natural. An extrovert might thrive with
team exercise; an introvert might prefer solo activities.

The explore/exploit trade-off helps navigate this: early in life (or a new field), explore different options.
Once you find something that suits you, exploit that advantage. The goal is to find the game where the odds are
in your favor.

Questions to identify your strengths: What feels like fun to me but work to others? What makes me lose track of
time? Where do I get greater returns than the average person? What comes naturally to me?

The chapter advises combining skills to create a unique niche. Scott Adams (Dilbert creator) wasn't the best
artist or the funniest writer, but his combination of skills was rare. When you can't win by being better, win
by being different.""",
        "key_takeaways": [
            "Genes influence what comes naturally, not what's possible",
            "Choose habits that align with your natural inclinations",
            "Use the explore/exploit trade-off to find your strengths",
            "Combine skills to create unique advantages",
            "When you can't win by being better, win by being different"
        ],
        "related_stories": ["michael_phelps_visualization"]
    },

    "19": {
        "title": "The Goldilocks Rule: How to Stay Motivated in Life and Work",
        "detailed_summary": """This chapter addresses the challenge of staying motivated once habits become routine.
The Goldilocks Rule states that humans experience peak motivation when working on tasks of just manageable
difficulty - not too hard, not too easy, but just right. Research suggests this sweet spot is about 4% beyond
current ability.

This creates flow states - the experience of being fully absorbed in an activity. Athletes, musicians, and
writers describe this as being 'in the zone.' The conditions for flow include a clear goal, immediate feedback,
and a challenge that matches your skills.

But even flow gets boring eventually. The greatest threat to success is not failure but boredom. We get bored
with habits because they stop providing novelty. Steve Martin's comedy career required years of performing to
small crowds, handling boredom night after night. The successful stick with it anyway.

The chapter distinguishes professionals from amateurs: professionals stick to the schedule regardless of how
they feel. They show up even when it's boring, inconvenient, or discouraging. 'The only way to become excellent
is to be endlessly fascinated by doing the same thing over and over.'""",
        "key_takeaways": [
            "Peak motivation occurs at ~4% beyond current ability",
            "Flow states require clear goals, immediate feedback, and appropriate challenge",
            "The greatest threat to success is boredom, not failure",
            "Professionals stick to the schedule; amateurs let feelings dictate action",
            "Fall in love with boredom"
        ],
        "related_stories": ["steve_martin_comedy"]
    },

    "20": {
        "title": "The Downside of Creating Good Habits",
        "detailed_summary": """This chapter examines the paradox of habits: they enable mastery but can also lead to
complacency. Once a habit becomes automatic, we stop paying attention to small errors. We stop improving.
Performance drifts downward without deliberate attention.

The solution is combining habits with deliberate practice. Habits are necessary for mastery - they free up
mental resources. But habits must be paired with ongoing reflection and improvement. Pat Riley's Career Best
Effort program kept the Lakers improving by tracking everything and demanding 1% improvement. Chris Rock's
process of testing material in small clubs enables continuous refinement.

Clear introduces his Annual Review and Integrity Report - structured reflection on what went well, what didn't,
and what he learned. Eliud Kipchoge and Katie Ledecky keep detailed training journals. Reflection and review
enable continuous improvement.

The chapter also warns about identity becoming too rigid. 'I'm an athlete' becomes a trap when injury ends the
athletic career. Paul Graham advises keeping identity small - attach to the underlying principles rather than
specific manifestations. 'I'm the type of person who builds things' is more flexible than 'I'm a programmer.'

The insight: habits + deliberate practice + reflection = mastery. Each component is necessary.""",
        "key_takeaways": [
            "Habits can lead to complacency without deliberate practice",
            "Combine habits with reflection and review",
            "Keep identity flexible - attach to principles, not specific roles",
            "Annual reviews enable continuous improvement",
            "Mastery = habits + deliberate practice + reflection"
        ],
        "related_stories": ["los_angeles_lakers", "chris_rock_testing", "eliud_kipchoge_journal"]
    },

    "conclusion": {
        "title": "Conclusion: The Secret to Results That Last",
        "detailed_summary": """The conclusion ties together all the themes with the Sorites Paradox: one coin doesn't
make a person rich, and removing one coin doesn't make them poor. Yet at some point, one coin does make the
difference. Similarly, one habit change might seem insignificant, but it shifts the trajectory. Habits don't
add up - they compound.

Clear revisits the Four Laws one final time: Make it obvious, attractive, easy, and satisfying. To break bad
habits, make them invisible, unattractive, hard, and unsatisfying. This simple framework applies to any behavior.

The final insight returns to identity: success is not a goal to reach but a system to improve. It's not about
achieving a single accomplishment but about becoming the type of person who can achieve many things. 'Every
action you take is a vote for the type of person you want to become.'

The book ends with encouragement: small habits might not seem like much on any given day, but over months and
years they can compound into something remarkable. The work isn't always exciting, but if you can just manage
to stick with it, the results will come. 'The secret to getting results that last is to never stop making
improvements.'""",
        "key_takeaways": [
            "Small habits compound over time",
            "The Sorites Paradox: single changes shift trajectories",
            "Success is a system to improve, not a goal to reach",
            "Every action is a vote for who you want to become",
            "Never stop making improvements"
        ],
        "related_stories": ["ice_cube_melting"]
    }
}


# =============================================================================
# TOPIC SUMMARIES - Detailed explanations for each concept
# =============================================================================

TOPIC_SUMMARIES = {
    "compound_effect": {
        "name": "The Compound Effect / 1% Improvement",
        "detailed_explanation": """The compound effect is the principle that small, consistent improvements accumulate
into remarkable results over time. Just as compound interest grows money exponentially, small habits compound
into extraordinary outcomes.

The math: improving 1% each day means you'll be 37 times better after a year (1.01^365 = 37.78). Conversely,
getting 1% worse compounds into nearly zero (0.99^365 = 0.03). This asymmetry explains why small choices matter
so much - the trajectory matters more than the current position.

The British Cycling team exemplifies this. Under Dave Brailsford, they made tiny improvements to everything:
bike seats, tire grip, massage gels, pillow firmness, even handwashing (to prevent illness). Individually
trivial, together these changes produced Olympic dominance.

The challenge is that compound effects are invisible early on. You might exercise for weeks without visible
change. This 'plateau of latent potential' causes many to quit just before breakthrough. Understanding
compound growth requires faith that today's small actions will eventually produce visible results.""",
        "key_strategies": [
            "Focus on getting 1% better each day",
            "Trust the process during the plateau of latent potential",
            "Remember: trajectory matters more than current position",
            "Small improvements compound; small declines compound too"
        ],
        "related_concepts": ["plateau of latent potential", "systems vs goals", "atomic habits"],
        "chapter_reference": "1"
    },

    "identity_based_habits": {
        "name": "Identity-Based Habits",
        "detailed_explanation": """Identity-based habits are the most powerful form of behavior change because they
work from the inside out. Rather than focusing on what you want to achieve (outcomes) or what you want to do
(processes), you focus on who you want to become (identity).

The difference is profound. 'I'm trying to quit smoking' is outcome-based - it implies struggle against your
nature. 'I'm not a smoker' is identity-based - the behavior simply doesn't match who you are. When your
behavior and identity align, you're not forcing change; you're being yourself.

Identity emerges from habits through a two-step process:
1. Decide the type of person you want to be
2. Prove it to yourself with small wins

Every action is a vote for the type of person you want to become. Each vote builds evidence. Over time, the
votes accumulate into an identity. You don't have to be the person you've always been - identity is not fixed.

To apply this, ask: 'What would a healthy person do?' 'What would a productive person do?' Then do that thing.
Each time you do, you cast a vote for that identity.""",
        "key_strategies": [
            "Ask 'Who is the type of person who could get this outcome?'",
            "Focus on being that person rather than achieving outcomes",
            "Prove your identity to yourself with small wins",
            "Every action is a vote for who you're becoming"
        ],
        "related_concepts": ["three layers of behavior change", "voting for identity", "becoming"],
        "chapter_reference": "2"
    },

    "habit_loop": {
        "name": "The Habit Loop",
        "detailed_explanation": """Every habit follows the same four-stage loop: Cue → Craving → Response → Reward.

CUE: The cue triggers your brain to initiate a behavior. It's a bit of information that predicts a reward.
Your brain is constantly scanning for cues that predict pleasure, success, or satisfaction.

CRAVING: The craving is the motivational force behind every habit. Without desire, there's no reason to act.
What you crave is not the habit itself but the change in state it delivers: you don't crave smoking, you
crave the relief it provides.

RESPONSE: The response is the actual habit you perform - a thought or action. Whether you respond depends on
how motivated you are and how much friction is associated with the behavior.

REWARD: Rewards are the end goal. They satisfy cravings and teach us which behaviors are worth remembering.
If a behavior is insufficient in any of the four stages, it will not become a habit.

This loop creates a neurological feedback pattern. The cue triggers a craving, which motivates a response,
which provides a reward, which satisfies the craving and associates with the cue. The brain learns to repeat
behaviors that lead to rewards.""",
        "key_strategies": [
            "Identify all four stages of your current habits",
            "To build habits, make each stage easier/more attractive",
            "To break habits, disrupt one or more stages",
            "The reward teaches the brain what to remember"
        ],
        "related_concepts": ["four laws of behavior change", "cue", "craving", "response", "reward"],
        "chapter_reference": "3"
    },

    "four_laws": {
        "name": "The Four Laws of Behavior Change",
        "detailed_explanation": """The Four Laws provide a simple framework for building any habit. Each law
corresponds to one stage of the habit loop:

1ST LAW (CUE): MAKE IT OBVIOUS
- Use implementation intentions: 'I will [BEHAVIOR] at [TIME] in [LOCATION]'
- Use habit stacking: 'After [CURRENT HABIT], I will [NEW HABIT]'
- Design your environment to make cues visible

2ND LAW (CRAVING): MAKE IT ATTRACTIVE
- Use temptation bundling: pair what you need to do with what you want to do
- Join a culture where your desired behavior is normal
- Reframe your mindset to highlight the benefits

3RD LAW (RESPONSE): MAKE IT EASY
- Reduce friction for good habits
- Use the Two-Minute Rule: scale down to starter habits
- Automate habits with technology and one-time choices

4TH LAW (REWARD): MAKE IT SATISFYING
- Use immediate rewards for habits with delayed benefits
- Use habit tracking to make progress visible
- Create accountability with a partner or contract

To break bad habits, invert each law: Make it invisible, unattractive, difficult, and unsatisfying.""",
        "key_strategies": [
            "Apply all four laws for maximum effectiveness",
            "Identify which law is weakest for your habit",
            "Invert the laws to break bad habits",
            "Each law targets one stage of the habit loop"
        ],
        "related_concepts": ["habit loop", "implementation intentions", "habit stacking", "two-minute rule"],
        "chapter_reference": "3"
    },

    "implementation_intentions": {
        "name": "Implementation Intentions",
        "detailed_explanation": """Implementation intentions are specific plans for when and where you will perform a
behavior. Research shows that people who specify when and where they will act are significantly more likely
to follow through.

The formula: 'I will [BEHAVIOR] at [TIME] in [LOCATION].'

Examples:
- Instead of 'I will exercise more': 'I will exercise for 30 minutes at 6:00 AM in my home gym'
- Instead of 'I will read more': 'I will read for 20 minutes at 9:00 PM in my bedroom'
- Instead of 'I will meditate': 'I will meditate for 5 minutes at 7:00 AM in my kitchen after making coffee'

Why it works: Being specific eliminates the need for decision-making. You've already decided when and where -
you just have to execute. Vague intentions leave room for rationalization and delay. Specific plans create
a clear cue that triggers the behavior.

Implementation intentions also leverage the planning fallacy in your favor. We're often overconfident about
future intentions - implementation intentions channel that optimism into specific commitments.""",
        "key_strategies": [
            "Be specific: include behavior, time, and location",
            "The more specific, the more likely you'll follow through",
            "Eliminate decision-making by pre-committing",
            "Write down your implementation intentions"
        ],
        "related_concepts": ["habit stacking", "make it obvious", "cue"],
        "chapter_reference": "5"
    },

    "habit_stacking": {
        "name": "Habit Stacking",
        "detailed_explanation": """Habit stacking links a new habit to an existing one, using the established habit
as a cue for the new behavior. Your current habits are already encoded in your brain - habit stacking
leverages that existing wiring.

The formula: 'After [CURRENT HABIT], I will [NEW HABIT].'

Examples:
- 'After I pour my morning coffee, I will meditate for one minute'
- 'After I sit down at my desk, I will write down my three priorities for the day'
- 'After I take off my work shoes, I will immediately put on my workout clothes'
- 'After I turn off the lights, I will put my phone on the charger in another room'

You can chain multiple habits together:
- 'After I wake up, I will make my bed. After I make my bed, I will put on workout clothes. After I put on
workout clothes, I will drink a glass of water.'

Tips for effective habit stacking:
1. Choose an anchor habit you already do consistently
2. Match the frequency (daily habits stack with daily habits)
3. Be specific about the cue and the behavior
4. The new habit should fit naturally in the sequence""",
        "key_strategies": [
            "Identify habits you do consistently as anchors",
            "Link new habits to the end of existing routines",
            "Chain multiple habits for powerful stacks",
            "Match the frequency of anchor and new habits"
        ],
        "related_concepts": ["implementation intentions", "cue", "make it obvious", "Diderot Effect"],
        "chapter_reference": "5"
    },

    "environment_design": {
        "name": "Environment Design",
        "detailed_explanation": """Environment design is the practice of structuring your surroundings to make good
habits easier and bad habits harder. It recognizes that motivation is unreliable, but environment is consistent.

The principle: don't rely on willpower when you can redesign your space. Make the cues of good habits obvious
and the cues of bad habits invisible.

For good habits:
- Want to eat fruit? Put it on the counter at eye level
- Want to read more? Leave a book on your pillow
- Want to exercise? Lay out workout clothes the night before
- Want to drink water? Keep a bottle on your desk

For bad habits:
- Struggling with phone addiction? Keep it in another room
- Eating too much junk food? Don't keep it in the house
- Watching too much TV? Unplug it after each use
- Spending too much time on social media? Delete the apps

Context matters too. Different locations become associated with different behaviors. Your office is for work;
your bedroom is for sleep. When contexts get mixed (working from bed), habits get confused. Create dedicated
spaces for different activities when possible.""",
        "key_strategies": [
            "Make cues of good habits visible",
            "Remove cues of bad habits from your environment",
            "Create dedicated spaces for different activities",
            "Prime your environment for future actions"
        ],
        "related_concepts": ["make it obvious", "visual cues", "context", "self-control"],
        "chapter_reference": "6"
    },

    "temptation_bundling": {
        "name": "Temptation Bundling",
        "detailed_explanation": """Temptation bundling pairs an action you want to do with an action you need to do.
It makes necessary behaviors more attractive by linking them to enjoyable activities.

The formula: 'After [HABIT I NEED], I will [HABIT I WANT].'
Or combined with habit stacking: 'After [CURRENT HABIT], I will [HABIT I NEED]. After [HABIT I NEED], I will
[HABIT I WANT].'

Examples:
- Only watch your favorite show while exercising
- Only listen to audiobooks/podcasts while commuting or doing chores
- Only get a pedicure while processing overdue work emails
- Only eat at your favorite restaurant when meeting a difficult client

Ronan Byrne's Netflix exercise bike is the perfect example: he modified his bike so Netflix would only play
while he was pedaling. Exercise became the price of admission for entertainment.

Temptation bundling works because it harnesses the anticipation of pleasure. Dopamine is released not just
when we experience rewards but when we anticipate them. By linking difficult tasks to enjoyable ones, we
transfer some of that anticipatory pleasure to the necessary behavior.""",
        "key_strategies": [
            "Identify what you really want to do (the temptation)",
            "Pair it with something you need to do but avoid",
            "Make the temptation contingent on the necessary behavior",
            "Combine with habit stacking for a powerful routine"
        ],
        "related_concepts": ["make it attractive", "dopamine", "Premack's Principle", "habit stacking"],
        "chapter_reference": "8"
    },

    "two_minute_rule": {
        "name": "The Two-Minute Rule",
        "detailed_explanation": """The Two-Minute Rule states that when you start a new habit, it should take less
than two minutes to do. This is about establishing the habit, not achieving the outcome.

Examples of downscaling:
- 'Read before bed each night' → 'Read one page'
- 'Do thirty minutes of yoga' → 'Take out my yoga mat'
- 'Study for class' → 'Open my notes'
- 'Run three miles' → 'Put on my running shoes'
- 'Fold the laundry' → 'Fold one pair of socks'

The principle: A habit must be established before it can be improved. If you can't be consistent with a two-
minute behavior, you won't be consistent with a two-hour one. Standardize before you optimize.

Why it works:
1. Starting is often the hardest part - the two-minute version makes starting easy
2. Once you begin, you often continue - showing up beats planning
3. It builds identity - even small actions are votes for who you're becoming
4. It creates momentum - success breeds success

The goal is not to stay at two minutes forever. It's to establish the ritual of starting. Once showing up
becomes automatic, you can expand the habit. But trying to do too much too soon leads to burnout and failure.""",
        "key_strategies": [
            "Scale any habit down to two minutes",
            "Focus on establishing the habit, not the outcome",
            "Master the art of showing up",
            "Expand gradually once the starter habit is solid"
        ],
        "related_concepts": ["gateway habit", "make it easy", "habit shaping", "showing up"],
        "chapter_reference": "13"
    },

    "habit_tracking": {
        "name": "Habit Tracking",
        "detailed_explanation": """Habit tracking is the practice of measuring whether you perform a habit. The most
common form is crossing off days on a calendar - each X represents success.

Benefits of habit tracking:
1. CREATES A VISUAL CUE - The tracker itself reminds you to act
2. INHERENTLY MOTIVATING - You don't want to break the streak
3. SATISFYING - Recording success feels good and provides immediate reward

The paper clip strategy shows tracking in action: Trent Dyrsmid moved paper clips from one jar to another for
each sales call. The visual progress motivated him to keep going. Jerry Seinfeld's 'don't break the chain'
method uses calendar tracking to maintain writing consistency.

The 'never miss twice' rule is crucial. Missing one day happens - life intervenes. But missing twice starts a
new habit of not doing the behavior. One miss is an accident; two is the start of a new pattern. Get back on
track immediately.

Warning about Goodhart's Law: When a measure becomes a target, it ceases to be a good measure. Don't optimize
for tracking at the expense of actual progress. If tracking becomes a burden, simplify or change what you track.""",
        "key_strategies": [
            "Use visual tracking to make progress obvious",
            "Never miss twice - get back on track immediately",
            "Track meaningful metrics, not just easy ones",
            "Don't let tracking become more important than the habit"
        ],
        "related_concepts": ["make it satisfying", "visual progress", "never miss twice", "Goodhart's Law"],
        "chapter_reference": "16"
    },

    "accountability_partner": {
        "name": "Accountability Partner / Habit Contract",
        "detailed_explanation": """An accountability partner adds immediate social consequences to your habits. We
care deeply about how others perceive us - making commitments public leverages this social motivation.

A habit contract goes further by making consequences explicit. It has three parts:
1. A clear statement of your commitment
2. The consequences for failing to follow through
3. Signature(s) of you and your accountability partner(s)

Bryan Harris's weight loss contract specified: track food intake daily, weigh in weekly, penalties for missing
either. The immediate social and financial cost made maintaining the habit easier than breaking the commitment.

Why accountability works:
- Social cost is immediate (unlike many habit benefits)
- We want to be seen as reliable and consistent
- The relationship itself provides motivation
- Regular check-ins create consistent pressure

Tips for effective accountability:
1. Choose someone who will actually hold you accountable
2. Make the commitment public and specific
3. Define clear, meaningful consequences
4. Schedule regular check-ins""",
        "key_strategies": [
            "Choose an accountability partner who will hold you to it",
            "Create explicit habit contracts with consequences",
            "Make commitments public",
            "Schedule regular check-ins"
        ],
        "related_concepts": ["make it unsatisfying", "habit contract", "social cost", "immediate consequences"],
        "chapter_reference": "17"
    },

    "goldilocks_rule": {
        "name": "The Goldilocks Rule",
        "detailed_explanation": """The Goldilocks Rule states that humans experience peak motivation when working on
tasks of just manageable difficulty - not too hard, not too easy, but just right. Research suggests this
sweet spot is about 4% beyond your current ability.

When tasks are too easy, we get bored. When they're too hard, we get discouraged. In the middle, we enter
flow states - the experience of being fully absorbed in an activity.

Conditions for flow:
1. Clear goals
2. Immediate feedback
3. Challenge that stretches but doesn't exceed your abilities

The greatest threat to success is not failure but boredom. We get bored with habits because they stop
providing novelty. Steve Martin performed to small crowds for years, handling boredom night after night.
The successful stick with it anyway.

The difference between professionals and amateurs: Professionals stick to the schedule regardless of how
they feel. They show up even when it's boring, inconvenient, or discouraging. Amateurs let motivation
dictate their actions. 'The only way to become excellent is to be endlessly fascinated by doing the same
thing over and over.'""",
        "key_strategies": [
            "Seek challenges about 4% beyond current ability",
            "Create conditions for flow: clear goals, immediate feedback",
            "Fall in love with boredom",
            "Stick to the schedule like a professional"
        ],
        "related_concepts": ["flow state", "boredom", "motivation", "mastery", "deliberate practice"],
        "chapter_reference": "19"
    },

    "reflection_and_review": {
        "name": "Reflection and Review",
        "detailed_explanation": """Reflection and review is the practice of examining your habits and performance
regularly to enable continuous improvement. Without reflection, habits can lead to complacency.

The paradox of habits: they enable mastery by freeing up mental resources, but they can also cause
performance to drift as we stop paying attention. The solution is combining automatic habits with deliberate
reflection.

Examples of reflection practices:
- Pat Riley's Career Best Effort program: tracking every statistic and demanding 1% improvement
- Chris Rock testing material in small clubs: continuous refinement through feedback
- Eliud Kipchoge's training journals: decades of notes on every session
- Katie Ledecky's training reviews with her coach

James Clear's personal practices:
- ANNUAL REVIEW: What went well? What didn't go well? What did I learn?
- INTEGRITY REPORT: What are my core values? Am I living according to them? How can I improve?

The key insight: Habits + Deliberate Practice + Reflection = Mastery. Each component is necessary. Habits
provide the foundation, deliberate practice challenges you to improve, and reflection helps you identify
what to work on next.""",
        "key_strategies": [
            "Schedule regular reviews (weekly, monthly, annually)",
            "Ask: What went well? What didn't? What did I learn?",
            "Keep records that enable reflection",
            "Combine habits with deliberate practice"
        ],
        "related_concepts": ["CBE method", "deliberate practice", "mastery", "annual review"],
        "chapter_reference": "20"
    },

    "breaking_bad_habits": {
        "name": "Breaking Bad Habits",
        "detailed_explanation": """To break bad habits, invert the Four Laws of Behavior Change. Each law has an
opposite that makes unwanted behaviors less likely:

1ST LAW INVERTED: MAKE IT INVISIBLE
Remove cues that trigger bad habits from your environment. Out of sight, out of mind.
- Leave your phone in another room
- Unplug the TV after watching
- Don't keep junk food in the house

2ND LAW INVERTED: MAKE IT UNATTRACTIVE
Reframe your mindset to highlight the negative aspects of the bad habit.
- Associate smoking with cancer rather than stress relief
- Remind yourself how you feel AFTER eating junk food
- Highlight the costs, not the benefits

3RD LAW INVERTED: MAKE IT DIFFICULT
Increase friction so the behavior requires more effort.
- Use website blockers for distracting sites
- Leave your wallet at home to avoid impulse purchases
- Make it physically harder to perform the behavior

4TH LAW INVERTED: MAKE IT UNSATISFYING
Add immediate negative consequences.
- Get an accountability partner
- Create a habit contract with penalties
- Make failure public

The most effective approach often combines multiple inversions. The Vietnam heroin study shows the power of
environment change: soldiers who returned to completely different environments had dramatically lower relapse
rates than those who received treatment but returned to the same triggers.""",
        "key_strategies": [
            "Remove cues (make it invisible)",
            "Reframe the habit negatively (make it unattractive)",
            "Increase friction (make it difficult)",
            "Add immediate consequences (make it unsatisfying)"
        ],
        "related_concepts": ["environment design", "self-control", "accountability", "habit contract"],
        "chapter_reference": "7, 10, 14, 17"
    },

    "plateau_of_latent_potential": {
        "name": "Plateau of Latent Potential",
        "detailed_explanation": """The Plateau of Latent Potential is the frustrating period when you're putting in
effort but not seeing visible results. Like an ice cube that doesn't melt until 32 degrees, habits often
don't show visible results until a critical threshold is crossed.

This is where most people give up. They expect linear progress - work in, results out. But compound growth
doesn't work that way. Initial efforts seem to disappear into a void. You're 'storing potential' that will
be released all at once when you cross the threshold.

The ice cube analogy: Imagine a room at 25 degrees. You raise the temperature one degree at a time. At 26,
27, 28, 29, 30, 31... nothing visible happens. Then at 32 degrees, the ice begins to melt. The breakthrough
wasn't caused by that one degree - it was caused by everything that came before.

Strategies for persisting through the plateau:
1. Focus on the process, not outcomes
2. Trust that your efforts are being stored
3. Measure progress in actions taken, not results achieved
4. Remember that breakthrough often follows breakdown
5. Use commitment devices to keep going through doubt""",
        "key_strategies": [
            "Understand that results lag behind effort",
            "Focus on process and consistency, not outcomes",
            "Trust the compound effect",
            "Breakthrough often follows longest period of apparent stagnation"
        ],
        "related_concepts": ["compound effect", "systems vs goals", "patience", "consistency"],
        "chapter_reference": "1"
    }
}


# =============================================================================
# ENHANCED TABLE OF CONTENTS
# =============================================================================

TABLE_OF_CONTENTS = {
    "introduction": {
        "title": "Introduction: My Story",
        "summary": "James Clear's personal story of recovery from a baseball injury and how it led to his interest in habits.",
        "key_concepts": ["1% improvements", "compound growth", "trajectory vs position"]
    },
    "fundamentals": {
        "title": "The Fundamentals: Why Tiny Changes Make a Big Difference",
        "chapters": {
            "1": {
                "title": "The Surprising Power of Atomic Habits",
                "summary": "Why small habits compound over time. The plateau of latent potential. Focus on systems, not goals.",
                "key_concepts": ["atomic habits", "compound effect", "plateau of latent potential", "systems vs goals", "1% better every day"]
            },
            "2": {
                "title": "How Your Habits Shape Your Identity (and Vice Versa)",
                "summary": "The three layers of behavior change. Why identity-based habits are more lasting than outcome-based habits.",
                "key_concepts": ["identity-based habits", "outcome-based habits", "two-step process", "voting for your identity"]
            },
            "3": {
                "title": "How to Build Better Habits in 4 Simple Steps",
                "summary": "The habit loop: cue, craving, response, reward. Introduction to the Four Laws of Behavior Change.",
                "key_concepts": ["habit loop", "cue", "craving", "response", "reward", "four laws of behavior change"]
            }
        }
    },
    "law_1": {
        "title": "The 1st Law: Make It Obvious",
        "chapters": {
            "4": {
                "title": "The Man Who Didn't Look Right",
                "summary": "How habits become automatic and invisible. The Habits Scorecard for building awareness.",
                "key_concepts": ["pointing-and-calling", "habits scorecard", "awareness", "automatic behavior"]
            },
            "5": {
                "title": "The Best Way to Start a New Habit",
                "summary": "Implementation intentions and habit stacking. Being specific about when and where.",
                "key_concepts": ["implementation intentions", "habit stacking", "time and location"]
            },
            "6": {
                "title": "Motivation Is Overrated; Environment Often Matters More",
                "summary": "How to design your environment to make good habits easier. Visual cues and context.",
                "key_concepts": ["environment design", "visual cues", "context", "choice architecture"]
            },
            "7": {
                "title": "The Secret to Self-Control",
                "summary": "Why willpower is unreliable. Make bad habits invisible by removing cues.",
                "key_concepts": ["self-control", "cue reduction", "removing temptation"]
            }
        }
    },
    "law_2": {
        "title": "The 2nd Law: Make It Attractive",
        "chapters": {
            "8": {
                "title": "How to Make a Habit Irresistible",
                "summary": "The dopamine-driven feedback loop. Temptation bundling.",
                "key_concepts": ["dopamine", "temptation bundling", "anticipation", "desire"]
            },
            "9": {
                "title": "The Role of Family and Friends in Shaping Your Habits",
                "summary": "We imitate the close, the many, and the powerful. Join a culture where your desired behavior is normal.",
                "key_concepts": ["social norms", "tribe", "belonging", "imitation", "culture"]
            },
            "10": {
                "title": "How to Find and Fix the Causes of Your Bad Habits",
                "summary": "Surface cravings vs underlying motives. Reframe habits to highlight benefits.",
                "key_concepts": ["underlying motives", "reframing", "motivation ritual"]
            }
        }
    },
    "law_3": {
        "title": "The 3rd Law: Make It Easy",
        "chapters": {
            "11": {
                "title": "Walk Slowly, but Never Backward",
                "summary": "Motion vs action. Focus on repetition, not perfection.",
                "key_concepts": ["motion vs action", "repetition", "automaticity", "practice"]
            },
            "12": {
                "title": "The Law of Least Effort",
                "summary": "Reduce friction for good habits, increase for bad ones. Prime your environment.",
                "key_concepts": ["friction", "least effort", "priming environment", "addition by subtraction"]
            },
            "13": {
                "title": "How to Stop Procrastinating by Using the Two-Minute Rule",
                "summary": "Scale any habit to two minutes. Master the art of showing up.",
                "key_concepts": ["two-minute rule", "gateway habit", "showing up", "standardize before optimize"]
            },
            "14": {
                "title": "How to Make Good Habits Inevitable and Bad Habits Impossible",
                "summary": "Commitment devices and one-time choices. Technology and automation.",
                "key_concepts": ["commitment device", "one-time choices", "automation"]
            }
        }
    },
    "law_4": {
        "title": "The 4th Law: Make It Satisfying",
        "chapters": {
            "15": {
                "title": "The Cardinal Rule of Behavior Change",
                "summary": "What is rewarded is repeated. The importance of immediate rewards.",
                "key_concepts": ["cardinal rule", "immediate reward", "delayed reward", "reinforcement"]
            },
            "16": {
                "title": "How to Stick with Good Habits Every Day",
                "summary": "Habit tracking and visual progress. Never miss twice.",
                "key_concepts": ["habit tracking", "paper clip strategy", "visual progress", "never miss twice"]
            },
            "17": {
                "title": "How an Accountability Partner Can Change Everything",
                "summary": "Habit contracts and social accountability.",
                "key_concepts": ["accountability partner", "habit contract", "social cost"]
            }
        }
    },
    "advanced": {
        "title": "Advanced Tactics: How to Go from Being Merely Good to Being Truly Great",
        "chapters": {
            "18": {
                "title": "The Truth About Talent (When Genes Matter and When They Don't)",
                "summary": "Choose habits that suit your natural abilities. The explore/exploit trade-off.",
                "key_concepts": ["genes", "personality", "explore vs exploit", "natural abilities"]
            },
            "19": {
                "title": "The Goldilocks Rule: How to Stay Motivated in Life and Work",
                "summary": "Work on challenges of just manageable difficulty. The sweet spot of motivation.",
                "key_concepts": ["Goldilocks Rule", "flow state", "boredom", "motivation"]
            },
            "20": {
                "title": "The Downside of Creating Good Habits",
                "summary": "Habits can lead to mastery but also complacency. The importance of reflection and review.",
                "key_concepts": ["mastery", "deliberate practice", "reflection", "annual review", "CBE method"]
            }
        }
    },
    "conclusion": {
        "title": "Conclusion: The Secret to Results That Last",
        "summary": "Small habits don't add up, they compound. Success is not a goal but a system to improve.",
        "key_concepts": ["compound effect", "continuous improvement", "identity", "systems"]
    }
}


# =============================================================================
# CONTENT MANAGER CLASS
# =============================================================================

class ContentManager:
    """Manages book content, stories, summaries, and mindmap for searching."""

    def __init__(self, book_path: str, mindmap_path: str):
        self.book_path = Path(book_path)
        self.mindmap_path = Path(mindmap_path)
        self.book_content = ""
        self.mindmap = {}
        self.paragraphs = []

        self._load_content()

    def _load_content(self):
        """Load book and mindmap content."""
        if self.book_path.exists():
            self.book_content = self.book_path.read_text(encoding='utf-8')
            self.paragraphs = [p.strip() for p in self.book_content.split('\n\n') if p.strip()]
            print(f"Loaded book: {len(self.paragraphs)} paragraphs")
        else:
            print(f"Warning: Book not found at {self.book_path}")

        if self.mindmap_path.exists():
            with open(self.mindmap_path, 'r', encoding='utf-8') as f:
                self.mindmap = yaml.safe_load(f)
            print(f"Loaded mindmap")
        else:
            print(f"Warning: Mindmap not found at {self.mindmap_path}")

    # =========================================================================
    # TABLE OF CONTENTS METHODS
    # =========================================================================

    def get_table_of_contents(self) -> str:
        """Get a formatted overview of the book's structure."""
        lines = ["ATOMIC HABITS - Table of Contents\n"]

        for section_key, section in TABLE_OF_CONTENTS.items():
            lines.append(f"\n{section['title']}")

            if 'chapters' in section:
                for ch_num, chapter in section['chapters'].items():
                    lines.append(f"  Chapter {ch_num}: {chapter['title']}")
            elif 'summary' in section:
                lines.append(f"  {section['summary'][:100]}...")

        return '\n'.join(lines)

    def get_chapter_info(self, chapter_num: str) -> dict:
        """Get detailed information about a specific chapter."""
        chapter_num = str(chapter_num).strip()

        # Check for detailed summary first
        if chapter_num in CHAPTER_SUMMARIES:
            summary = CHAPTER_SUMMARIES[chapter_num]
            return {
                "chapter": chapter_num,
                "title": summary['title'],
                "detailed_summary": summary['detailed_summary'],
                "key_takeaways": summary['key_takeaways'],
                "related_stories": summary.get('related_stories', [])
            }

        # Fall back to basic TOC info
        for section_key, section in TABLE_OF_CONTENTS.items():
            if 'chapters' in section:
                if chapter_num in section['chapters']:
                    chapter = section['chapters'][chapter_num]
                    return {
                        "chapter": chapter_num,
                        "title": chapter['title'],
                        "section": section['title'],
                        "summary": chapter['summary'],
                        "key_concepts": chapter['key_concepts']
                    }

        return {"error": f"Chapter {chapter_num} not found"}

    def search_chapters(self, query: str) -> list:
        """Search chapters by topic, concept, or keyword."""
        query_lower = query.lower()
        results = []

        for section_key, section in TABLE_OF_CONTENTS.items():
            if query_lower in section['title'].lower():
                results.append({
                    "type": "section",
                    "title": section['title'],
                    "summary": section.get('summary', '')
                })

            if 'chapters' in section:
                for ch_num, chapter in section['chapters'].items():
                    score = 0

                    if query_lower in chapter['title'].lower():
                        score += 10
                    if query_lower in chapter['summary'].lower():
                        score += 5
                    for concept in chapter['key_concepts']:
                        if query_lower in concept.lower():
                            score += 8

                    if score > 0:
                        results.append({
                            "type": "chapter",
                            "chapter": ch_num,
                            "title": chapter['title'],
                            "section": section['title'],
                            "summary": chapter['summary'],
                            "score": score
                        })

        results.sort(key=lambda x: x.get('score', 0), reverse=True)
        return results[:5]

    def get_chapters_for_problem(self, problem: str) -> list:
        """Recommend chapters based on a user's problem or goal."""
        problem_lower = problem.lower()

        recommendations = {
            "start": ["5", "13"],
            "begin": ["5", "13"],
            "procrastin": ["13", "11"],
            "lazy": ["2", "13"],
            "motivat": ["8", "19"],
            "forget": ["4", "6"],
            "environment": ["6", "7"],
            "break": ["7", "10"],
            "bad habit": ["7", "10"],
            "quit": ["7", "10"],
            "stop": ["7", "10"],
            "stick": ["15", "16"],
            "consistent": ["16", "17"],
            "track": ["16"],
            "reward": ["15"],
            "boring": ["19"],
            "plateau": ["1", "19"],
            "results": ["1", "20"],
            "identity": ["2"],
            "who": ["2"],
            "believe": ["2"],
            "willpower": ["7"],
            "self-control": ["7"],
            "social": ["9"],
            "friends": ["9"],
            "family": ["9"],
        }

        recommended_chapters = set()
        for keyword, chapters in recommendations.items():
            if keyword in problem_lower:
                recommended_chapters.update(chapters)

        results = []
        for ch_num in recommended_chapters:
            info = self.get_chapter_info(ch_num)
            if 'error' not in info:
                results.append(info)

        if not results:
            return [
                self.get_chapter_info("2"),
                self.get_chapter_info("13"),
                self.get_chapter_info("6"),
            ]

        return results[:4]

    # =========================================================================
    # STORY METHODS
    # =========================================================================

    def get_all_stories(self) -> list:
        """Get a list of all available stories."""
        return [
            {
                "id": story_id,
                "title": story["title"],
                "chapter": story["chapter"],
                "characters": story.get("characters", [])
            }
            for story_id, story in STORIES.items()
        ]

    def get_story(self, story_id: str) -> dict:
        """Get a specific story by ID."""
        story_id = story_id.lower().replace(" ", "_").replace("-", "_")

        if story_id in STORIES:
            return STORIES[story_id]

        # Try to find by partial match
        for sid, story in STORIES.items():
            if story_id in sid or story_id in story['title'].lower():
                return story

        return {"error": f"Story '{story_id}' not found"}

    def search_stories(self, query: str) -> list:
        """Search stories by keyword, character, or concept."""
        query_lower = query.lower()
        results = []

        for story_id, story in STORIES.items():
            score = 0

            # Title match
            if query_lower in story['title'].lower():
                score += 10

            # Character match
            for char in story.get('characters', []):
                if query_lower in char.lower():
                    score += 8

            # Summary match
            if query_lower in story['summary'].lower():
                score += 5

            # Lesson match
            if query_lower in story.get('lesson', '').lower():
                score += 6

            # Concept match
            for concept in story.get('concepts', []):
                if query_lower in concept.lower():
                    score += 4

            if score > 0:
                results.append({
                    "story_id": story_id,
                    "title": story['title'],
                    "chapter": story['chapter'],
                    "lesson": story.get('lesson', ''),
                    "score": score
                })

        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:5]

    def get_stories_for_concept(self, concept: str) -> list:
        """Get stories that illustrate a specific concept."""
        concept_lower = concept.lower()
        results = []

        for story_id, story in STORIES.items():
            for story_concept in story.get('concepts', []):
                if concept_lower in story_concept.lower() or story_concept.lower() in concept_lower:
                    results.append({
                        "story_id": story_id,
                        "title": story['title'],
                        "lesson": story.get('lesson', ''),
                        "summary": story['summary'][:200] + "..."
                    })
                    break

        return results[:3]

    # =========================================================================
    # TOPIC SUMMARY METHODS
    # =========================================================================

    def get_topic_summary(self, topic: str) -> dict:
        """Get a detailed explanation of a concept/topic."""
        topic_lower = topic.lower().replace("-", "_").replace(" ", "_")

        # Direct match
        if topic_lower in TOPIC_SUMMARIES:
            return TOPIC_SUMMARIES[topic_lower]

        # Search by name or related concepts
        for topic_id, summary in TOPIC_SUMMARIES.items():
            if topic_lower in summary['name'].lower():
                return summary
            for related in summary.get('related_concepts', []):
                if topic_lower in related.lower():
                    return summary

        # Fuzzy search
        for topic_id, summary in TOPIC_SUMMARIES.items():
            if topic_lower in topic_id or topic_id in topic_lower:
                return summary
            if topic_lower in summary.get('detailed_explanation', '').lower()[:500]:
                return summary

        return {"error": f"Topic '{topic}' not found. Available topics: " +
                ", ".join(TOPIC_SUMMARIES.keys())}

    def list_topics(self) -> list:
        """List all available topic summaries."""
        return [
            {
                "id": topic_id,
                "name": summary['name'],
                "chapter": summary.get('chapter_reference', '')
            }
            for topic_id, summary in TOPIC_SUMMARIES.items()
        ]

    def search_topics(self, query: str) -> list:
        """Search topic summaries by keyword."""
        query_lower = query.lower()
        results = []

        for topic_id, summary in TOPIC_SUMMARIES.items():
            score = 0

            if query_lower in summary['name'].lower():
                score += 10

            if query_lower in summary.get('detailed_explanation', '').lower():
                score += 5

            for strategy in summary.get('key_strategies', []):
                if query_lower in strategy.lower():
                    score += 3

            for related in summary.get('related_concepts', []):
                if query_lower in related.lower():
                    score += 2

            if score > 0:
                results.append({
                    "topic_id": topic_id,
                    "name": summary['name'],
                    "chapter": summary.get('chapter_reference', ''),
                    "score": score
                })

        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:5]

    # =========================================================================
    # BOOK SEARCH METHOD
    # =========================================================================

    def search_book(self, query: str, max_chars: int = 2000) -> str:
        """Search the book for relevant passages."""
        if not self.paragraphs:
            return "Book content not available."

        query_lower = query.lower()
        query_words = query_lower.split()

        scored_paragraphs = []

        for para in self.paragraphs:
            if len(para) < 50:
                continue

            para_lower = para.lower()
            score = 0

            if query_lower in para_lower:
                score += 10

            for word in query_words:
                if word in para_lower:
                    score += 1
                    score += para_lower.count(word) * 0.5

            key_terms = ['habit', 'cue', 'craving', 'response', 'reward',
                        'identity', 'system', 'goal', 'environment', 'obvious',
                        'attractive', 'easy', 'satisfying', 'compound', 'atomic']
            for term in key_terms:
                if term in query_lower and term in para_lower:
                    score += 2

            if score > 0:
                scored_paragraphs.append((score, para))

        scored_paragraphs.sort(key=lambda x: x[0], reverse=True)

        result = []
        total_chars = 0

        for score, para in scored_paragraphs[:5]:
            if total_chars + len(para) > max_chars:
                break
            result.append(para)
            total_chars += len(para)

        if result:
            return '\n\n'.join(result)
        return f"No relevant content found for: {query}"

    # =========================================================================
    # MINDMAP METHODS
    # =========================================================================

    def get_mindmap_topic(self, topic: str) -> dict:
        """Get structured information about a topic from the mindmap."""
        if not self.mindmap:
            return {"error": "Mindmap not available"}

        topic_paths = {
            "two minute rule": ["four_laws_of_behavior_change", "law_3_make_it_easy", "strategies", "two_minute_rule"],
            "habit stacking": ["four_laws_of_behavior_change", "law_1_make_it_obvious", "strategies", "habit_stacking"],
            "identity": ["why_habits_matter", "identity_based_habits"],
            "environment": ["four_laws_of_behavior_change", "law_1_make_it_obvious", "strategies", "environment_design"],
            "temptation bundling": ["four_laws_of_behavior_change", "law_2_make_it_attractive", "strategies", "temptation_bundling"],
            "habit tracking": ["four_laws_of_behavior_change", "law_4_make_it_satisfying", "strategies", "habit_tracking"],
            "four laws": ["four_laws_of_behavior_change"],
            "habit loop": ["why_habits_matter", "habit_loop"],
            "breaking bad habits": ["breaking_bad_habits"],
        }

        topic_lower = topic.lower().strip()

        for key, path in topic_paths.items():
            if key in topic_lower or topic_lower in key:
                return self._get_nested(path)

        result = self._search_mindmap(self.mindmap.get('atomic_habits', {}), topic_lower)
        if result:
            return result

        return {"info": f"Topic '{topic}' not found. Try: four laws, habit stacking, two minute rule, identity, environment"}

    def _get_nested(self, path: list) -> dict:
        """Get nested value from mindmap using path list."""
        data = self.mindmap.get('atomic_habits', {})
        for key in path:
            if isinstance(data, dict) and key in data:
                data = data[key]
            else:
                return {"error": f"Path not found: {'/'.join(path)}"}
        return data if isinstance(data, dict) else {"value": data}

    def _search_mindmap(self, data: dict, query: str, depth: int = 0) -> dict:
        """Recursively search mindmap for a query."""
        if depth > 5 or not isinstance(data, dict):
            return None

        for key, value in data.items():
            if query in key.lower():
                return {key: value}
            if isinstance(value, dict):
                result = self._search_mindmap(value, query, depth + 1)
                if result:
                    return result
            elif isinstance(value, str) and query in value.lower():
                return {key: value}
        return None

    def suggest_topics(self, current_topic: str) -> list:
        """Suggest related topics based on current discussion."""
        topic_lower = current_topic.lower()

        relationships = {
            "obvious": ["implementation intentions", "habit stacking", "environment design", "pointing and calling"],
            "attractive": ["temptation bundling", "social environment", "reframe mindset"],
            "easy": ["two minute rule", "reduce friction", "automation", "commitment devices"],
            "satisfying": ["habit tracking", "accountability partner", "immediate rewards"],
            "identity": ["beliefs", "small wins", "voting for identity"],
            "habit loop": ["cue", "craving", "response", "reward"],
            "breaking": ["make it invisible", "make it unattractive", "make it difficult", "make it unsatisfying"],
            "two minute": ["habit shaping", "showing up", "gateway habits"],
            "stacking": ["implementation intentions", "anchoring"],
            "compound": ["1% improvement", "plateau of latent potential", "systems vs goals"],
            "environment": ["choice architecture", "context", "visual cues"],
        }

        for key, related in relationships.items():
            if key in topic_lower:
                return related

        return ["four laws of behavior change", "identity-based habits", "habit stacking", "two minute rule"]

    # =========================================================================
    # COMPREHENSIVE SEARCH
    # =========================================================================

    def comprehensive_search(self, query: str) -> dict:
        """Search across all content types and return consolidated results."""
        return {
            "chapters": self.search_chapters(query),
            "stories": self.search_stories(query),
            "topics": self.search_topics(query),
            "book_passages": self.search_book(query, max_chars=500)
        }
