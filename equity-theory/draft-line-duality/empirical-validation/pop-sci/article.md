# 38 Milliseconds: The Physics of Why F1 Overtaking Broke

### Inside the mathematical balance that made wheel-to-wheel racing possible, and the regulation change that shattered it

---

*By Dustin Landers*

---

## The Worst Cars Ever Made

Thirty-eight milliseconds. That's the gap between two Formula 1 cars after six hundred meters of straight-line battle and a full 180-degree hairpin. One driver had the aerodynamic advantage on the straight, the other clawed it all back through the corner, and after all that fury, the turbulent air and the ten-thousand-RPM mechanical screaming, they ended up separated by less time than it takes your eye to register a camera flash.

That balance isn't a coincidence. It's a theorem.

For years, the physics of trailing one F1 car behind another produced something bordering on the eerie: a near-perfect equilibrium between straight-line attack and cornering defense, a knife-edge so fine that overtaking came down to human skill, bravery, and the quality of a late-braking lunge. The car behind gained on the straights, the car ahead pulled back in the corners, and the whole violent negotiation hovered around zero-sum.

The 2026 regulations just blew that equilibrium to pieces.

Melbourne, March 2026. The season opener at Albert Park should have been a celebration: new cars, new rules, a new era. Instead, it was a circus. One hundred and twenty overtakes, triple the count from the same race a year earlier. On paper, that sounds spectacular. In practice, roughly half of them came from cars whose batteries simply died, drivers left defenseless on straights as their energy recovery systems flatlined, sitting ducks in two-hundred-mile-per-hour traffic. Max Verstappen's battery gave up on the formation lap. He hadn't even started racing yet.

"Formula E on steroids," Verstappen called the new cars, and the comparison was not a compliment.

Lando Norris was blunter. "We've come from the best cars ever made in Formula 1 and the nicest to drive," he told reporters, "to probably the worst. It sucks."

The regulations had promised better racing. The old Drag Reduction System, the adjustable rear wing flap that had been F1's overtaking crutch since 2011, was gone, replaced by full active aerodynamics and something called Overtake Mode: a push-to-pass system that married movable bodywork to a burst of electrical energy. The idea was elegant. But the physics, it turned out, had other plans.

Here is the question that matters: not whether the racing is entertaining, but whether it's *real*. Whether two drivers of equal skill, in equal cars, one attacking and one defending, actually have a fair fight. Whether the physics gives both of them a chance.

We built a model to find out. We simulated every meaningful variable across a representative straight-and-corner sequence and asked a simple question: when the arithmetic settles, who's ahead, and by how much?

To understand what 2026 destroyed, you first need to understand what existed before it.

---

## Two Advantages, One Corner

Here is the simplest overtake in Formula 1. Two cars, one straight, one hairpin.

The trailing car tucks into the leader's slipstream around the 200-meter mark. At that distance, the leading car punches a hole through the air and the follower slips through behind it, shedding between 20 and 50 percent of its aerodynamic drag. By the end of a 600-meter straight, the leader has accelerated from 290 km/h to roughly 331. The trailer reaches 349. Eighteen kilometers per hour of free speed in the model; in practice, at real racing distances, the drafting advantage alone is closer to 4 km/h, roughly 13 with DRS.

That is the first advantage: **speed**, born from aerodynamics.

Now watch the leader. She knows the pass is coming, so she takes the wide line. The geometric reason is ironclad: a wider arc lets you carry more speed through the apex. Through this hairpin, the leader's sweeping arc allows roughly 77 km/h at the clipping point. The attacker, diving to the inside, is pinched onto a tighter radius. The inside line yields about 68 km/h. Nine kilometers per hour slower, through the same corner, on the same asphalt.

That is the second advantage: **line**, born from geometry.

Two completely different physical phenomena, owned by two different cars, colliding in the space of a single braking zone.

![Two Advantages Collide at the Hairpin](chart1_two_advantages.png)
*The leader's wide arc carries 77 km/h through the apex. The trailer's inside dive manages just 68, but the path is 21 meters shorter.*

On the approach straight, the slipstream does its work. But the moment both drivers stamp on the brakes, the attacker discovers the cost. She is carrying more speed *and* must slow to a lower cornering velocity: a double penalty. She brakes for 364 milliseconds longer than the leader. But here the physics offers a quiet gift: the faster you're going, the less each additional km/h costs you in braking time. A diminishing-returns curve that quietly protects the attacker.

Then the hairpin itself. The inside line is slower, yes. But it is also *shorter*. The leader's wide arc traces roughly 97 meters of tarmac. The attacker's inside dive covers just 76. Twenty-one fewer meters of road. Even at 9 km/h less speed, those 21 meters are worth 524 milliseconds, more than enough to overpower the braking penalty. On exit, the leader's superior corner speed reasserts itself, clawing back 123 milliseconds before the next braking zone.

Add it up. The slipstream gives. The braking zone takes. The short inside line gives back more. The exit takes again. 524 milliseconds gained, 364 lost in braking, 123 lost on exit. Net: 37 milliseconds. Call it 38 with rounding.

After 600 meters of straight-line battle and a full 180-degree hairpin, the two cars are separated by less time than it takes a hummingbird to flap its wings once.

![Just 38 Milliseconds](chart_38ms_context.png)
*Thirty-eight milliseconds: less than a hummingbird's wingbeat, roughly one-seventh of a human blink.*

---

## The Theorem Nobody Expected

Here is where the physics stops being interesting and starts being beautiful.

Imagine a dial. Turn it all the way left: zero slipstream. The trailing car gets no draft whatsoever. The leader wins every time, cornering speed and racing line doing all her work. The time ratio sits below one.

Crank it all the way right: maximum slipstream. The trailing car arrives at the braking zone carrying so much extra velocity that the overtake *gains* time. The ratio climbs above one.

Here is the key. As you sweep that dial from left to right, the time ratio doesn't jump or stutter. It rises smoothly, continuously. And a continuous curve that starts below a line and ends above it must cross that line somewhere.

That's it. The intermediate value theorem, a piece of mathematics so elementary it lives in the first month of calculus. And it proves something no one in motorsport had formally stated before: **for every hairpin geometry, every car, every track width, there exists a slipstream strength at which the overtaking pass neither gains nor loses time.** A perfect balance point. Always. Guaranteed by the logic of smooth curves.

The theorem doesn't care about your track. Monza's Variante del Rettifilo, Bahrain's Turn 1, a hairpin sketched on a napkin: each one has a balance point hiding somewhere along that dial.

What the theorem *cannot* tell you is where real racing lives on that dial. That is an empirical question, one the FIA has been actively engineering toward for decades. To answer it, you need one specific number.

---

## One Number to Rule Them All

We tested everything: straight length, corner radius, track width, speed differential at the braking point, DRS zone length. Every geometric and kinematic variable we could extract from twenty overtaking zones across sixteen Formula 1 circuits, measured from the TUMFTM racetrack database.

One ratio crushed them all.

Take the length of the preceding straight. Divide it by the radius of the corner at the end. L/R. A dimensionless group, the same type of number as Reynolds number (which tells you when fluid flow turns turbulent) or Mach number (which tells you when you've broken the sound barrier). L/R tells you whether an overtake is going to stick.

The correlation: r = 0.91. In a sport shaped by tire strategy, weather, driver aggression, team orders, mechanical failures, and fifty laps of accumulated chaos, a single geometric ratio explains the vast majority of variance in overtaking success.

![The One Ratio That Predicts Every Pass](chart3_lr_ratio.png)
*Each dot is a real F1 overtaking zone. L/R predicts success rates across 20 corners on five continents.*

The logic is physical. A long straight gives the trailing car more time to build a speed advantage. A tight corner demands heavy braking, which opens a wider window for a late dive. Long straight, tight corner: high L/R, high success. Short straight, sweeping bend: low L/R, the defender holds.

Suzuka's hairpin sits at L/R of 8. Success rate: 22 percent. Baku's Turn 1 sits at L/R of 79, success rate 58 percent, because a two-kilometer blast down the Caspian seafront feeds into a tight left-hander where even a cautious dive has room to work.

![Every F1 Braking Zone, Ranked](chart6_circuit_ranking.png)
*All 20 zones ranked by success rate, color-coded by L/R ratio. Warm colors (high L/R) cluster at the top.*

The game theory confirms what the geometry predicts. Model the braking zone as a two-player simultaneous game and the inside dive emerges as the dominant strategy. The data agrees: 90 percent of real-world pass attempts use the inside line. Success rate on the inside: 60 percent. Outside passes in our dataset: zero for six.

The model isn't perfect. It overestimates the slipstream's speed advantage by about 40 percent, and it ignores the dirty-air penalty that costs the trailing car downforce. But the scaling law cuts through that noise. The details are wrong. The structure is right.

The L/R ratio explains the geometry. But geometry alone didn't produce the racing F1 had.

---

## The Machine That Kept the Balance

Physics set the table. The FIA kept the plates from sliding off.

For decades, the FIA operated as a regulatory thermostat, adjusting aero rules, tweaking car weights, lengthening and shortening DRS zones circuit by circuit, all to keep the overtaking game balanced on its knife-edge. The goal was never to eliminate the defender's advantage. It was to keep that advantage *survivable*.

The masterwork was DRS. Introduced in 2011, the Drag Reduction System was breathtakingly simple: a flap in the rear wing that, when opened, cut drag for the trailing car and *only* the trailing car. The leader got nothing. The chaser, already pulling close through the slipstream, got a targeted shove.

Without DRS, drafting gave roughly 4 km/h of extra speed, real but often not enough to complete a pass. With DRS, that jumped to approximately 13 km/h. A near-tripling of the effective straight-line advantage.

![How Much Faster Is the Car Behind?](chart5_drs_speed.png)
*Without DRS, the slipstream gives about 4 km/h. With DRS, that jumps to 13. DRS roughly tripled the effective speed advantage.*

What made DRS elegant was the counterbalance it preserved. The trailing car gained on the straight, yes. But the leading car still owned the corners, where clean air and the geometric privilege of the racing line clawed back time. Attack answered by defense. The ancient duel, recalibrated for the aerodynamic age.

It was also a tacit admission: without artificial help, the leader's aerodynamic advantage was simply too large. The sport needed intervention to breathe. The FIA's introduction of DRS acknowledged this honestly, then tuned it obsessively, circuit by circuit, for over a decade.

And then 2026 threw it all away.

---

## What 2026 Broke

The 2026 regulations changed four things simultaneously. Each one alone would have reshaped how cars pass each other. Together, they dismantled the overtaking equation that had governed Formula 1 for over a decade.

**First: DRS died.** It was replaced by active aerodynamics. Both front and rear wings now feature moveable elements that open and close like Venetian blinds: X-Mode on straights to cut drag, Z-Mode through corners for maximum downforce. The critical difference is that every car runs active aero on every straight, regardless of position. The trailing car no longer gets a tool the leader doesn't have. The asymmetric advantage that powered a generation of passes simply vanished.

**Second: Overtake Mode replaced DRS.** When within one second of the car ahead, a driver can deploy an additional burst of electrical energy, roughly 67 extra horsepower from the MGU-K. This sounds like DRS with a different power source. It is not. DRS was aerodynamic, essentially free, and reset every lap. Overtake Mode draws from a battery the car needs for the remaining corners, the next straight, the rest of the race. Every attack costs something downstream.

**Third: the battery became the car.** The MGU-K's output tripled, from 120 to 350 kilowatts. The electric motor now produces nearly as much power as the combustion engine. And when the battery depletes, cars lose roughly half their total power. Engineers call it "clipping." Spectators see a car that was doing 340 km/h on one lap hitting 290 on the next, visibly decelerating down the same straight, the driver a passenger to thermodynamics.

**Fourth: thirty percent less downforce.** The sculpted ground-effect tunnels of the 2022 era gave way to flatter floors. The upside: less turbulent air behind each car, making close following easier. The cost: substantially less total grip. Late-braking lunges, the currency of the inside-dive pass, became more precarious.

The combined effect produces something that needs a name. Call it the **phantom slipstream**. Under the old rules, the speed differential between leader and trailer was aerodynamic, a predictable function of following distance. Under 2026, the leading car might be harvesting energy and deliberately shedding 50 km/h, while the trailing car deploys full battery power. A closing speed of 30 to 50 km/h that *looks* like a slipstream pass but has nothing to do with aerodynamics.

This is why Melbourne produced 120 overtakes. Many of them were not the two-advantage collision the model describes. They were one car running out of battery while another still had charge.

George Russell's pole lap in the first race of the new era was 3.4 seconds slower than Norris's 2025 pole at the same circuit. The cars are dramatically slower, and the gaps between them are dramatically wider.

![Before vs After 2026](chart_before_after_2026.png)
*Side-by-side comparison of the DRS era vs the 2026 Overtake Mode system.*

But the deepest problem isn't speed differentials or battery depletion. It's that the new rules create a fundamentally different *kind* of overtaking.

---

## Two Kinds of Passing

Strip away the jargon and two fundamentally different kinds of overtaking emerge: two acts that look identical on a timing screen but feel nothing alike from the cockpit, and reward entirely different virtues.

The first is a **grip-limit pass**. The attacker tucks in behind the leading car through a fast corner, fighting turbulent air that wants to rip the front axle loose. They hold on anyway: braking later, committing harder, threading a tighter line into the next bend. They pull alongside under braking, and for a few hundred meters two cars occupy the space that physics would prefer to give to one. The pass is resolved by who has more feel in their fingertips, more trust in their front tires, more willingness to dance at the adhesion limit. Both drivers are tested on the same fundamental skill.

The second is a **battery pass**. The attacker deploys stored electrical energy on a straight. The advantage has nothing to do with aerodynamic proximity, braking precision, or cornering commitment. The leading car's energy depletes, it slows by fifty kilometers per hour, and the trailing car sails past at full power. The pass was over before the braking zone arrived. The attacker didn't need to be brave. They needed to have charge.

The physics doesn't distinguish between these speed advantages. Our model treats both identically. But the *character* of the competition changes completely.

A series dominated by grip-limit passing selects for drivers who can dance at the edge of physics. A series dominated by battery-management passing selects for drivers who can count kilowatt-hours. These produce different champions.

DRS was already a concession in this direction, the trailing car receiving drag reduction for free. But DRS demanded that the attacker earn *proximity* first: you had to get within one second through real driving, through surviving the dirty air, through being genuinely faster. The system rewarded aggression. Overtake Mode compounds the departure by drawing from a consumable budget, shifting the incentive from attack to conservation, from commitment to accounting.

![Two Kinds of Overtaking](chart_epsilon_taxonomy.png)
*Left: grip-limit passes earned through car control at the adhesion limit. Right: battery passes from energy management strategy.*

Before 2026, real circuits clustered near the balance line. Under the new regulations, battery state injects a hidden variable that warps the competitive landscape in ways that shift lap to lap, corner to corner. The elegant geometry of attack and defense dissolves into noise.

The diagnosis is clear. The math also points toward a cure.

---

## The Fix

Three hundred pages of equations, simulations, and race data reduce to a single uncomfortable fact: the physics of overtaking is not broken. It is being bypassed.

**The L/R ratio still governs geometry.** No regulation change alters the circuits themselves. Circuit designers should be targeting L/R values between 20 and 50 in designated overtaking zones. Below 20, the geometry is too tight for any speed advantage to matter. Above 50, the straight is so long that even a modest power surplus makes the pass inevitable. The sweet spot is the contested middle, where the attacker's speed advantage buys proximity but not position, where the pass still has to be completed under braking.

**Energy-related speed differentials need bounds.** The balance framework functions when speed differentials arise from predictable physical mechanisms: slipstream, tire degradation, fuel load, aerodynamic efficiency. It breaks down when differentials emerge from battery state, a resource that is invisible to the trailing driver, discontinuous in its effects, and strategic rather than physical in origin. The data suggests keeping energy-related differentials comparable to the old DRS effect, roughly 10 to 15 km/h. Enough to enable. Not enough to decide.

**Calibration should be circuit-dependent.** DRS zones were already adjusted per circuit. Whatever system replaces them should follow the same logic, and the L/R framework provides the quantitative tools to do it corner by corner.

Lando Norris said the 2026 cars are probably the worst ever made. The framework tells you why he's right, and it tells you exactly which dial needs turning. Keep energy differentials bounded. Target the L/R sweet spot. Restore the asymmetry that DRS provided, where the attacking driver earns the advantage rather than simply deploying it.

These claims are testable. Within a single season, we will know. If the L/R ratio still predicts overtaking success in 2026, the physics is holding. If battery state predicts outcomes better than L/R, the sport has crossed a line. If "highway passes" completed on the straight without a braking-zone contest increase as a fraction of all passes, resource-mediated overtaking is dominating.

The balance point is still out there. It always is: that is what the theorem guarantees. For every corner on every circuit, there exists a configuration where speed and geometry fight to a draw, where the driver who brakes later and commits harder gets rewarded instead of the driver who simply carried more energy down the straight.

The theorem says the balance exists. Finding it is not a physics problem. It is a choice.

---

*This article is based on original research combining point-mass vehicle modeling, game theory, and empirical F1 data analysis. The full technical paper, simulation code, and datasets are available in the racing-explorations research series.*
