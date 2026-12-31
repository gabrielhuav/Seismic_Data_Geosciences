Resource: 1 Proof that the search returns the parents of the exhaustive evaluation

# Statement

Can the index skip the earlier event that the exhaustive search would choose as the parent? We compare the two searches on the same stored inputs, including every rounding in the evaluation of a candidate. Write $\fl(x)$ for rounding to the nearest binary64 number, with ties to even. Put $u=2^{-53}$ and let $ν=2^{-1074}$ be the smallest positive binary64 number.

## What is computed

We order events by time. Event $j$ is a candidate for $i$ precisely when $t_j<t_i$. In the study, times are integer microseconds from the first event. The span is less than $2^{53}$ microseconds (about 285 years), so the times and their differences are exactly representable in binary64. We store each positive finite weight $f_j=10^{-w M_j}$ once. Distances, the radius $R_E=6367300$ and the floor $r_{\min}$ are in metres.

At latitude $\beta$ and longitude $\lambda$ in radians, we compute $(\cos\beta\cos\lambda,\cos\beta\sin\lambda,\sin\beta)$, taking −180° as 180°. For epicentres we store this triple. For hypocentres we first multiply it by one minus the depth in metres divided by $R_E$. In either case $(x_j,y_j,z_j)$ denotes the stored point. Boxes, queries and exhaustive evaluation use the same stored points. At zero floor, equivalent geographical coordinates can yield a small positive distance after trigonometric conversion. The main comparisons use epicentres. JavaScript implements the index and the plain double loop for epicentres only. Each implementation computes a candidate’s proximity in the following order.

1. $g_{ij} = \fl\left( \fl(t_i - t_j)\, f_j \right)$.
2. $c_{ij} = \fl\left( \fl(a_x + a_y) + a_z \right)$, where $a_x = \fl(b_x^2)$ and $b_x = \fl(x_j - x_i)$, and the same for $y$ and $z$.
3. $S(c)$ is the computed power $\max(r, r_{\min})^{d}$. For epicentres, $r$ is the product, rounded, of $R_E$ and twice the computed arcsine of $\min\left(1, \fl(\sqrt{c}) / 2\right)$. For a straight line between hypocentres, $r = \fl\left( R_E\, \fl(\sqrt{c}) \right)$.
4. $\eta_{ij} = \fl\left( g_{ij}\, S(c_{ij}) \right)$.

The reference is a double loop without a filter. It keeps the smallest computed proximity $\eta^{*}$ and the first catalogue index $j^{*}$ attaining it. If there is no earlier event, it returns $(+\infty,-1)$ in proximity–index order. The code also returns this pair if all final products overflow. The theorem below assumes finite proximities. Both searches convert microseconds to seconds by multiplying by $10^{-6}$ after choosing the parent.

## What is assumed

**Assumption 1.** In the index, the reference, the strip baseline and the evaluation of survivors, sums, differences, products and square roots are correctly rounded in binary64 with gradual underflow. Operations follow the stated order without fused multiply-adds. We take zero distances as positive zero and require finite stored coordinates and finite $g_{ij}$. Rounding preserves order. In particular, a sum or product of two non-negative numbers cannot decrease when either input increases.

**Assumption 2.** Let $0<d\le3$ and $e=2^{-44}$. Within an implementation, the arcsine and the distance power return the same bits for the same arguments throughout the table and the search, including at cell edges. Both return positive zero at zero. The arcsine has relative error at most $e$ at positive arguments. The computed distance powers are finite and non-negative, with relative error at most $e$ whenever the exact power of the computed base is in the normal binary64 range. Sine and cosine preserve zeros and have relative errors below $10^{-3}$ elsewhere.

In the machine code examined for the search and its baselines, fused operations appeared only in the filter discussed below. On the arguments tested in Python and Node, the largest relative error of the arcsine and power was below {{library.largest}} units of $2^{-52}$. Neither our tests nor the measurements of @gladman2026 establish uniform bounds for our arguments and exponents. The theorem is conditional on the stated assumptions.

Callers must check the domain. The programs enforce only some assumptions. Both refuse $d$ outside $(0,3]$, a negative floor and stored times out of order. JavaScript refuses a span of $2^{53}$ time units or more, and Python checks the span only if NumPy infers an integer array. To preserve large time stamps, subtract the first in integer arithmetic before converting to binary64. Both programs accept fractional times. Python stores these as binary64 values. JavaScript first subtracts the first time, with rounding, so that distinct times can become equal and its parents can differ from those of Python. It tests the order after this subtraction, so that a small inversion can be rounded to equality and accepted. In each program the index and the definition use the same stored times. The proof needs only those stored times; that they are integers, as the proposition of the article assumes, makes their differences exact. Both programs also accept any finite floor $r_{\min}\ge0$, also where $r_{\min}^d$ is zero, subnormal or infinite. We compared index and definition {{domain.comparisons}} times on {{domain.catalogues}} small catalogues with {{domain.events}} events in all ({{domain.searches}} searches for a parent), made to have ties, equal times and shared epicentres, with integer and non-integer times, nine floors inside and outside the range of the theorem, and trees that are a single leaf or have one event per leaf (added; domain_checks.py). In Python and in JavaScript every parent and every bit of $\eta$ agreed. With the floor whose power is infinite neither search finds a parent, so that this case tests little. Where the assumptions do not hold this is an observation and proves nothing about other catalogues.

# Proof

## Lemmas

**Lemma 1 (distance table).** Let $r_{\min} = 0$ or $2^{-1022} \le r_{\min}^{d} \le 2^{1023}$. For $0 \le c < 8$, $T[\cell(c)] \le S(c)$, and $T[\cell(c)]$ does not decrease when $c$ grows. The program accepts latitudes up to 90° and longitudes up to 360° in absolute value, and depths from −100 to 1000 km; with Assumption 2 they give $c < 4.2$.

*Proof.* Non-negative binary64 values are ordered by their unsigned bit patterns. Above and including $2^{-80}$ the exponent and the first six fraction bits identify the cell. Cell 0 collects smaller values. A right shift and the grouping of small values preserve order. If $a_m$ is the left edge of cell $m$, with $a_0=0$, the entries satisfy

$$T[k]=\max_{0\le m\le k}\fl\left((1-2^{-40})S(a_m)\right)$$

The coordinate scale is at most 1.016 for the allowed depths. With the trigonometric errors and rounding, each point has norm below $1.016\times1.003$, so every computed squared chord is below 4.2. Take $m\le k=\cell(c)$ and $a=a_m\le c$. If $a=r_{\min}=0$, this term of the maximum is zero. Otherwise both exact powers are in the normal range. With a positive floor this follows from the bounds on $r_{\min}^d$ and the fact that the unfloored distance is below $3\times10^7$ m. Without a floor, $c\ge a\ge2^{-80}$ and each distance exceeds $2^{-18}$ m, so its power exceeds $2^{-54}$.

Put $A=(1+e)/(1-e)$ and $U=(1+u)/(1-u)$. Taking the square root, halving and clipping at 1 preserve order. The arcsine can reverse it by a factor at most $A$, and multiplication by the radius adds a factor at most $U$. Thus $r(a)\le AU\,r(c)$, also for straight lines. Taking the maximum with the floor preserves this inequality. Allowing for the power gives $S(a)\le A(AU)^d S(c)\le A^4 U^3 S(c)$. Now

$$A^{-4}U^{-3}\ge(1-2e)^4(1-2u)^3\ge1-8e-6u>1-2^{-40}$$

Hence $(1-2^{-40})S(a)\le S(c)$. Rounding the left side cannot take it above the representable number $S(c)$, even for a subnormal product. The running maximum proves both assertions. ∎

**Lemma 2 (box).** Let $l$ and $h$ be the smallest and largest stored coordinates of a group along each axis, after depth scaling when used. For each stored coordinate $q$ of event $i$, form the gap $\max\left(\fl(l-q),\fl(q-h),0\right)$. Let $c_v$ be the sum of their squares computed in the order of step 2. Then $c_v\le c_{ij}$ for every event $j$ of the group.

*Proof.* Let $p$ be the coordinate of $j$ that step 2 uses; as the box is made with the same numbers, $l \le p \le h$. If $q < l \le p$, then $0 < \fl(l - q) \le \fl(p - q)$. If $q > h \ge p$, then $0 < \fl(q - h) \le \fl(q - p)$, which is the magnitude of $\fl(p - q)$. Otherwise the gap is 0. Each gap is thus at most the magnitude of the corresponding difference, and Assumption 1 carries the inequality through the squares and the sums. ∎

**Lemma 3 (list of pairs).** The pairs $(T_e,F_e)$ of a group *cover* its active events if each active event $j$ has a pair with $T_e\ge t_j$ and $F_e\le f_j$, each $F_e$ is positive and finite, and each $T_e$ is the time of an active event. Whenever all active events are earlier than $i$, such a list satisfies $\min_e\fl\left(\fl(t_i-T_e)\,F_e\right)\le g_{ij}$ for every active event $j$.

*Proof.* $0 < t_i - T_e \le t_i - t_j$ and $0 < F_e \le f_j$. Apply Assumption 1 twice. ∎

**Lemma 4 (updates).** The pairs cover the active events after every update, with $T$ non-decreasing and $F$ strictly increasing along the list.

*Proof.* Start with the empty list. A new event with time $t'$ and weight $f'$ is at least as recent as all the pairs. Removing the suffix with $F_e\ge f'$ and appending $(t',f')$ preserves coverage and order. If the list exceeds its capacity $K\ge1$, two neighbours $e$ and $e+1$ become $(T_{e+1},F_e)$. This pair covers everything the two covered, takes its time from an active event and keeps the order. When a group is built from its two halves, the pairs are inserted in time order and coverage is transitive. ∎

## Theorem

**Theorem.** Under Assumptions 1 and 2, with $r_{\min} = 0$ or $2^{-1022} \le r_{\min}^{d} \le 2^{1023}$, and if all the proximities are finite, the search returns $\eta^{*}$ and $j^{*}$ for every event that has candidates, and the index −1 and an infinite proximity for the others.

*Proof.* The search activates exactly the prefix with $t_j<t_i$. A block of simultaneous events therefore shares the same active prefix. An empty prefix leaves the initial result unchanged. Otherwise $j^{*}$ exists. For any group $v$ with an active event, let

$$L_v = \fl\left( \min_{e} \fl\left( \fl(t_i - T_e)\, F_e \right) T[\cell(c_v)] \right)$$

Lemmas 1 to 4 and Assumption 1 give $L_v \le \fl\left( g_{ij}\, S(c_{ij}) \right) = \eta_{ij}$ for every candidate $j$ of $v$, because $\cell(c_v) \le \cell(c_{ij})$. A candidate has its own bound, $\fl\left( g_{ij}\, T[\cell(c_{ij})] \right) \le \eta_{ij}$.

A leaf preserves catalogue order and is read backwards from its last active row. Let $F^{*}_o$ be the minimum weight through row $o$ of that leaf. This prefix includes preceding rows tied in time with $o$. All are strictly earlier than the query. The single pair $(t_o, F^{*}_o)$ covers the events of the leaf that have not been read when $o$ is next. Lemma 3 and Assumption 1 then give

$$\fl\left( \fl\left( \fl(t_i - t_o)\, F^{*}_o \right) T[\cell(c_v)] \right) \le \eta_{ij}$$

for all of them. In the same way, $\fl\left( g_{ij}\, T[\cell(c_v)] \right) \le \eta_{ij}$ is a bound of candidate $j$ that needs no distance. The root is opened without a test; if it is itself a leaf, it is read with $c_v = 0$.

Write $(b,p)$ for the best proximity and index so far, initially $(+\infty,-1)$. A group can be skipped if its bound exceeds $b$, or if it equals a finite $b$ and the smallest catalogue index in the group is at least $p$. The leaf tail and the test before computing an individual distance use strict inequality only. Once $c_{ij}$ is known, equality also allows a skip if $j\ge p$. A finite candidate replaces the current result if its proximity is smaller, or if it ties and has a smaller index.

Consider the first point at which a test could discard $j^{*}$. The bound used is at most $\eta^{*}$, which in turn is at most $b$. Strict inequality cannot discard it. A discard on equality would imply that $b=\eta^{*}$ and $p\le j^{*}$. Since $p$ attains the minimum, $j^{*}\le p$ by definition. The correct result would therefore already be stored. Otherwise the search evaluates $j^{*}$ and keeps it, since no later comparison can improve either member of the pair. The final conversion to seconds is identical in both searches. ∎

Empty groups are skipped. Excluding an event on request preserves every lower bound for the remaining candidates. The code also omits that event before updating the result.

# Remarks

**Order and capacity.** The proof works for any tree shape, list capacity $K\ge1$, choice of neighbours to merge and order of visits. Threads handle complete queries and build the active prefix for each block. With one pair the list holds the latest time and the smallest stored weight. With no capacity limit every retained pair belongs to an event and covers itself and any events it displaced. Thus the minimum of Lemma 3 is the minimum over the group.

**Choice of neighbours.** In real arithmetic, the smaller of two adjacent temporal terms divided by the merged term $(t-T_{e+1})F_e$ equals

$$\min\left(\frac{F_{e+1}}{F_e},\frac{t-T_e}{t-T_{e+1}}\right)$$

The second ratio decreases or stays constant as $t$ increases above $T_{e+1}$. The program scores a merge at the insertion time $s$, using both ratios if $s>T_{e+1}$ and only the weight ratio otherwise. It keeps the smallest computed score. Ties favour the last pair with the new entry, then the earliest such pair in the old list. This heuristic affects the amount of work. Lemma 4 requires no bound on the ratio of rounded products.

**Other groups.** The proof applies to a forest of static trees on consecutive blocks if every group has a distance bound, a covering list and a lower bound on its catalogue indices for ties. For latitude strips we use Lemma 5 below. Our version of the strips of @kasahara2016 uses the smallest stored weight in the whole strip to bound the unread prefix. The improved strips use the prefix minimum itself. For $w=0$ they also test the smaller of the two pending edge bounds, multiplied by the lag to the latest earlier event and the least catalogue weight in the order of steps 1 and 4. If this exceeds $b$, Lemma 5 allows the scan to stop on both sides.

**Other scores.** The index argument extends to

$$\eta_{ij}=\fl\left(\fl\left(G(t_i-t_j)\, f_j\right)\,P(r_{ij})\right)$$ {#eq:score}

when the computed $G$ is positive and non-decreasing, the distance factor is non-negative and its table bounds the computed composite function of $c$ as in Lemma 1. The bounds must use the same order of multiplication and the same finiteness assumptions. In @eq:score any positive finite weights suffice. A filter for this score would need its own justification.

# Latitude strips

This baseline uses only epicentres. The strip containing $i$ has $c_v=0$. For any other strip, its near edge is the stored event at its nearest latitude. Sorting by latitude puts that edge between $i$ and every event of the strip and of all farther strips on the same side. Conversion to radians preserves this order. For the query and the edge the code forms $\rho=\fl\left(\sqrt{\fl(\fl(x^2)+\fl(y^2))}\right)$. Write $X$ for the exact distance between the stored planar pairs $(\rho,z)$ and $Y$ for the exact distance between the stored triples of $i$ and $j$. Let $Q_X$ and $Q_Y$ be their squared distances computed as in step 2. With $A_s=\fl(1-\fl(4\times10^{-6}))$ and $B_s=\fl(10^{-23})$, the program uses

$$c_v=\max\left(0,\fl\left(\fl(A_s Q_X)-B_s\right)\right)$$

**Assumption 3.** At the rounded angles, sine and cosine preserve zeros and have relative errors of at most $6u$ elsewhere. The rounded latitudes lie between $-\pi/2$ and $\pi/2$.

**Lemma 5 (strips).** Under Assumptions 1 and 3, $c_v\le c_{ij}$ for every event $j$ in the strip and all farther strips on the same side.

*Proof.* For the strip of $i$ the claim follows from non-negativity. For the other strips use $|\fl(s)-s|\le u|s|+ν$ for finite results. Applying the relative factors to the components of a unit vector bounds the norm of the error of each stored triple by $(1+6u)^2(1+u)-1+2ν<q=13.1u$. Put $r_0=\sqrt{x^2+y^2}$ in exact arithmetic. The rounded sum of squares lies between $(1-u)^2 r_0^2-4ν$ and $(1+u)^2 r_0^2+4ν$. Taking the square root and rounding gives $|\rho-r_0|\le(2u+u^2)(1+q)+3\sqrt{ν}<2.1u$.

Projection by taking the horizontal norm cannot increase distance. Each planar pair is within $q+2.1u$ of its ideal position. At fixed latitudes the chord is shortest on a common meridian, where it grows with the latitude difference. For the ideal meridional chord $D$ to the edge, $X\le D+2q+4.2u$ and $Y\ge D-2q\ge X-E$, where $E=4q+4.2u=56.6u$. With $a=3.99\times10^{-6}$, the inequality $2XE\le aX^2+E^2/a$ gives

$$Y^2\ge\max(0,X-E)^2\ge(1-a)X^2-E^2/a>(1-a)X^2-9.95\times10^{-24}$$

We bound each rounding error on its own scale, since $Y$ may greatly exceed $X$. For $Z=X,Y$, $|Q_Z-Z^2|\le6uZ^2+6ν$. A subnormal difference is exact. Each term has at most five rounding factors, counting the difference twice, its square and up to two additions. The additive errors of the squares and additions total at most $5(1+u)^2ν$. Hence

$$c_{ij}=Q_Y\ge(1-a-6u)X^2-9.95\times10^{-24}-6ν$$

If $c_v>0$, the rounded product and subtraction give

$$c_v\le(1+u)^2 A_s((1+6u)X^2+6ν)-(1-u)B_s+3ν$$

Using $A_s\le1-4\times10^{-6}+2u$ and $B_s\ge(1-u)10^{-23}$, this is at most

$$(1-4\times10^{-6}+12u)X^2-(1-2u)10^{-23}+10ν$$

Subtracting gives $c_{ij}-c_v\ge(10^{-8}-18u)X^2+5\times10^{-26}-2u\,10^{-23}-16ν>0$. For $c_v=0$ use $c_{ij}\ge0$. ∎

# Exhaustive scan

The processor scan in scan.py reads earlier events in descending catalogue order. Its filter can skip a candidate or a block. Survivors are evaluated in binary64 by steps 1 to 4. In the unrestricted scan a finite tie replaces the current result, so the earliest minimizer wins. The index itself does not use this filter.

Write $g=g_{ij}$, $c=c_{ij}$, $a=d/2$, $N=2^{23}$ and $v=2^{-24}$. For a positive normal binary32 number $x$, let $B(x)$ be its bit pattern read as an integer. Concavity gives $\log_2(1+s)\ge s$ for $0\le s\le1$, hence

$$\frac{B(x)}{N}-127\le\log_2 x$$ {#eq:bits}

The positive infinity pattern has value $255N$. For @eq:bits we assign it the surrogate $2^{128}$, giving equality. The filter forms the weighted lag and squared chord and converts them to binary32, giving $\gamma$ and $\kappa$. If either conversion is zero or subnormal, the candidate always reaches the double-precision evaluation. Otherwise put $G=B(\gamma)$ and $C=B(\kappa)$. The score $P$ is formed by converting $G$, $C$ and $a$ numerically to binary32, then multiplying and adding in that format to approximate $G+aC$.

The initial threshold is infinite. For a finite current minimum $b>0$, the program evaluates the following expression in binary64 and adds 2048 in the same precision, with ordinary rounding.

$$H(b)=N\left(\log_2 b-d\log_2 R_E+127(1+a)\right)$$

The filter rejects only when $P$ exceeds the resulting threshold. With $b=0$ it rejects every candidate except those marked for unconditional evaluation. A block is skipped only if its least score exceeds the threshold and it contains no such mark.

**Lemma 6 (processor filter).** Assume the conditions of the theorem and a relative error at most $e$ for the binary logarithms, with zero exact. Assume rounding to nearest with gradual underflow for the filter’s binary64 and binary32 arithmetic and conversions, including any fused operations and the stated treatment of overflow. The compiled filter must preserve the coordinate differences and the product of the time difference and weight. It may regroup the squared terms and fuse their products and additions, and it may fuse the score multiplication and addition. Then the scan never rejects a candidate with $\eta_{ij}\le b$.

*Proof.* It suffices to consider candidates without an unconditional mark. Let $D$ be the exact sum of squares of the rounded coordinate differences, and $c_f$ the filter’s squared chord before conversion to binary32. For both $c$ and $c_f$ the absolute difference from $D$ is at most $4uD+6ν$. Each squared term undergoes at most three roundings, with fewer for fused operations. Since $c_f>2^{-127}$, eliminating $D$ gives $c\ge(1-9u)c_f$. Rounding to binary32 gives $c_f\ge(1-v)\kappa$ and $g\ge(1-v)\gamma$, including the smallest normal value. The latter inequality also holds with $\gamma=2^{128}$ at overflow, since the rounding boundary is $(1-2^{-25})2^{128}$.

Both $c$ and $g$ exceed $2^{-127}$. Since $\arcsin x\ge x$ on $[0,1]$ and $\pi>\sqrt{8}$ when clipping occurs, either distance is at least $(1-u)^2(1-e)R_E\sqrt{c}>2^{-42}$ m. The exact power then exceeds $2^{-126}$ and the final product cannot underflow. Thus candidates rejected when $b=0$ have positive proximity. With an infinite $b$ none is rejected.

For $0<b<+\infty$ we need a bound that includes rounding. The unadjusted chord bound can fail. For example, $g=2^{34}+1$, $c=2^{-60}$, $d=1$ and $r_{\min}=0$ gave a proximity $2^{-28}$ below the exact chord product. Accounting for both conversions, the chord, the root, the arc, the two products and the power gives

$$\eta_{ij}\ge\gamma(R_E\sqrt{\kappa})^d J$$

$$J=(1-v)^{1+a}(1-9u)^a(1-u)^{2d+1}(1-e)^{d+1}$$

The loss is largest at $d=3$. Using $-\ln(1-x)\le x/(1-x)$ and $\ln 2>2/3$,

$$-N\log_2 J\le\frac{3N}{2}\left(\frac{2.5v}{1-v}+\frac{13.5u}{1-9u}+\frac{7u}{1-u}+\frac{4e}{1-e}\right)<1.9$$

By @eq:bits, $\eta_{ij}\le b$ implies $G+aC\le H(b)+1.9$. Now $G\le255N$, $C\le130N$ and $a\le1.5$. The two integer conversions cost at most 64 units each, and converting $a$ costs at most $2^{-24}$. The product stays below $2^{31}$ and the sum below $2^{32}$, giving rounding errors at most 64 and 128. A fused operation omits the product rounding. In either case

$$|P-(G+aC)|\le64+1.5\times64+130N\,2^{-24}+64+128=417$$

Finally $|\log_2 b|\le1074$ and $\log_2 R_E<23$. The logarithm errors contribute at most $1143Ne$. The remaining arithmetic contributes less than $12000Nu$ since the unscaled terms have total magnitude below 1500, each path has at most six roundings and scaling by $N$ is exact. Together these errors are below one unit. The total possible excess is therefore less than $1.9+417+1<420$ units. This tightens the estimate of 700 in the comment in scan.py. The margin of 2048 preserves every candidate that can tie or improve the current minimum, even when blocks are skipped. The last minimizer visited is $j^{*}$. ∎

In {{proof.filter.pairs}} test pairs, including values close to powers of two, the largest measured excess of the compiled filter was below {{proof.filter.largest}} units (added). We also compared the scan with the unfiltered double loop.

**Graphics card.** The card has a different filter with a margin of $2^{-5}$ in the binary logarithm, or 262,144 units. The processor re-evaluates the shortlisted candidates and repeats the scan if more than four are listed for an event. The algorithm and its assumptions are in experiments/card.py. Each of the {{load.card.of}} recorded runs on the five catalogues matched the processor scan in both parents and proximity bits. This is an empirical comparison. Lemma 6 covers the processor filter only.
