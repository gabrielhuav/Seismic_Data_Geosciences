# Why the index returns the parents of the exhaustive search, bit by bit

The statement is about computed numbers, not about real ones: it says that skipping events with the index changes nothing in
the output of the program, rounding included. `fl(x)` is the double nearest to `x`, `u = 2^-53`, and a hat marks a computed value.

## 1. What is computed

Events are sorted by time and numbered from 0. Event `j` has time `t_j`, position `p_j` and weight `f_j = 10^(-w m_j)`; the
weight is computed once and stored. The candidates of a query with time `t` and position `q` are the events with `t_j < t`. The
proximity of candidate `j` is evaluated in this order:

1. `g_j = fl(fl(t - t_j) f_j)`;
2. `c_j = fl(fl(a_x + a_y) + a_z)`, with `a_x = fl(b_x^2)` and `b_x = fl(p_jx - q_x)`, and the same for `y` and `z`;
3. `S(c) = pow(max(r, r_min), d)`, with `r = fl(R 2 asin(min(1, fl(sqrt(c)) / 2)))` for the great circle, or `r = fl(R fl(sqrt(c)))`
   for a straight line;
4. `eta_j = fl(g_j S(c_j))`.

The result is `eta* = min_j eta_j` and the smallest index `j*` that attains it. This is what `scan_definition` returns. Proximities
are assumed finite; a query whose proximities all overflow has no parent.

## 2. What is assumed

**A1.** Sums, differences, products and square roots are correctly rounded, and no product is fused with a sum into one rounding. Then `fl`
is non-decreasing, so for non-negative numbers `x <= x'` and `y <= y'` give `fl(x + y) <= fl(x' + y')` and `fl(x y) <= fl(x' y')`.

**A2.** `asin` and `pow` return the same bits for the same arguments wherever they are evaluated, and `d <= 3`. On the arguments used, their
relative errors are at most `e = 2^-44` (256 units of `2^-52`) whenever the result of `pow` is a normal number.

The arithmetic standard gives only the correct rounding. That nothing is fused is a property of the compiled program:
`experiments/object_code.py` compiles every kernel again and finds fused instructions only in the filter of section 6, which has a margin
for them. Neither the C nor the JavaScript standard requires A2. `experiments/library_errors.py` measures the errors on arguments that cover the
whole range of the search; on our computer they stay below 1 unit in Python and in Node, and the optimised, the baseline and the interpreted
JavaScript return the same bits. The largest errors known for current libraries are below 3 units, and the few much larger ones occur for
exponents above `2^31`.

## 3. Lemmas

**Lemma 1 (distance table).** `T[cell(c)] <= S(c)` for `0 <= c < 8`, and `T[cell(c)]` is non-decreasing in `c`. Accepted coordinates give
`c < 4.2`.

*Proof.* The cell of `c` is a right shift of the bits of a non-negative double, so it is non-decreasing in `c`, and the left edge
of a cell does not exceed any number in it. Let `a <= c`. Square root, halving and `min(1, .)` keep the order exactly. With A2,
`asin` can invert it by at most the factor `(1 + e)/(1 - e)`, the product with `R` by `(1 + u)/(1 - u)`, the maximum with `r_min`
does not increase the factor, and `pow` raises it to `d` and adds `(1 + e)/(1 - e)`. Therefore `S(a) <= (1 + D) S(c)` with
`D < 2d(e + u) + 2e + 2^-80 < 2^-40.9`. Entry `k > 0` of the table is the maximum over the cells `h <= k` of
`fl(S(edge_h) (1 - 2^-40))`, and entry 0 is the same with `r_min^d`, or 0 if `r_min = 0`. As `(1 + D)(1 + u)(1 - 2^-40) < 1`, no entry
exceeds `S(c)`. The running maximum makes the table non-decreasing. If `r_min = 0` a power can underflow only for `c` in cell 0, whose
entry is 0; with `r_min > 0` the lemma asks for `r_min^d >= 2^-1022`. QED

**Lemma 2 (box).** Let the box of a node be the smallest and largest coordinates of its points. If `c_box` is computed from the gaps
`max(fl(lo - q), fl(q - hi), 0)` with the operations of step 2 in the same order, then `c_box <= c_j` for every point `j` of the node.

*Proof.* If `q < lo <= p`, then `0 < fl(lo - q) <= fl(p - q)`. If `q > hi >= p`, then `0 < fl(q - hi) <= fl(q - p) = |fl(p - q)|`. Otherwise
the gap is 0. So each gap is at most the magnitude of the difference of the candidate, and A1 carries the inequality through the squares
and the sums. QED

**Lemma 3 (frontier).** Say that the pairs `(T_e, F_e)` of a node *cover* its active events if every active `j` has a pair with
`T_e >= t_j` and `F_e <= f_j`, and every `T_e` is the time of an active event. Then `min_e fl(fl(t - T_e) F_e) <= g_j` for every
active `j`, for any query later than all the active events.

*Proof.* `0 < t - T_e <= t - t_j` and `0 < F_e <= f_j`; apply A1 twice. QED

**Lemma 4 (updates).** The pairs cover the active events after every update, with `T` non-decreasing and `F` strictly increasing.

*Proof.* A new event `(t', f')` is at least as recent as every pair. The pairs with `F_e >= f'` are removed; whatever they covered is covered
by the new pair. If the list exceeds its capacity, two neighbours `e, e+1` become `(T_{e+1}, F_e)`, which covers what both covered, takes its
time from an active event and keeps the order. When a list is built from the lists of two children, their pairs are inserted in time order and
covering is transitive. QED

## 4. Theorem

*Under A1 and A2, and with `r_min = 0` or `r_min^d >= 2^-1022`, the search returns `eta*` and `j*` for every query.*

*Proof.* The active events are the first `s` of the catalogue, where `s` is the number of events strictly earlier than the query, so they
are exactly its candidates. For a node with at least one active event let `L = fl(min_e fl(fl(t - T_e) F_e) T[cell(c_box)])`. Lemmas
1 to 3 and A1 give `L <= fl(g_j S(c_j)) = eta_j` for every candidate `j` below the node, because `cell(c_box) <= cell(c_j)`. A
candidate has its own bound `l_j = fl(g_j T[cell(c_j)]) <= eta_j`.

The events of a leaf are in time order and are read from the most recent active one backwards. Let `N = T[cell(c_box)]` for the box of the leaf,
and let `m_o` be the smallest weight among its events up to and including `o`. The single pair `(t_o, m_o)` covers the events of the leaf that have
not been read when `o` is next, so Lemma 3 and A1 give `L_o = fl(fl(fl(t - t_o) m_o) N) <= eta_j` for all of them. In the same way
`l'_o = fl(g_o N) <= eta_o`, a bound that needs no distance.

Let `(best, p)` be the current result: the proximity and index of an evaluated candidate, or infinity and none. The search discards a node only if
`L > best`, or if `L = best` and the smallest index in the node is not below `p`. It discards the rest of a leaf only if `L_o > best`, and a
candidate only if `l'_j > best`, or if `l_j > best`, or if `l_j = best` and `j` is not below `p`. It replaces `(best, p)` by an evaluated
`(eta_j, j)` if `eta_j < best`, or if `eta_j = best` and `j < p`.

Suppose that `j*` is discarded, with a node, with the rest of a leaf or by itself, when the current result is `(best, p)`. Then
`best >= eta* = eta_j*`, which is not smaller than the bound that was used. This contradicts every test of the form "bound `> best`". In the tests
with equality `best = eta*`, and `p`, which attains `eta*`, satisfies `p >= j*` by the choice of `j*` and `p <= j*` by the test; so `p = j*` is
already the result. Hence `j*` is evaluated at some moment. From then on the result is `(eta*, j*)`, because nothing is smaller than `eta*` and no
index below `j*` attains it. QED

Nodes without active events have an infinite bound and are skipped. An event excluded on request only shrinks the set of candidates, so
the bounds remain valid.

## 5. Remarks

- **Nothing else matters for exactness.** The shape of the tree, the capacity of the frontier, the pair chosen for a merge, the order of
  visits and the division of the queries among threads change the time and not the result.
- **Capacity.** With one pair per node the frontier is the pair (latest time, largest magnitude). Without a limit the minimum of Lemma 3 is the
  smallest `g_j` of the node.
- **Merge rule.** Replacing `e, e+1` by their corner lowers the bound at time `t` by a factor of at most
  `min(F_{e+1}/F_e, (t - T_e)/(t - T_{e+1}))`. The second term decreases with `t`, so its value at the time of the newest event is the worst
  for all later queries. The pair with the smallest worst factor is merged.
- **Other blocks.** The proof uses a block of events only through a box, or any lower bound of the distance, and a list that covers it. It holds for
  a forest of static trees over blocks of consecutive events and, with the lemma below, for latitude strips. Reading a block backwards in time with
  an early stop comes from the strips of Kasahara (2016); there the smallest weight is that of the largest magnitude of the whole strip, which is
  also a valid `m_o`.
- **Other scores.** Any score `G(lag) P(distance) f_j` with `G` and `P` non-decreasing, positive and evaluated by operations that keep the order, or
  with a known relative error, can replace steps 1 to 4. An event weight that is not a power of ten of the magnitude changes nothing.
- **Cost.** Building takes `O(n log n)` expected time. Activating an event updates one node per level, `O(K log n)`. Memory is `O(n)` for a fixed `K`. A query
  can visit every node in the worst case, so the worst case of the whole search is quadratic. No better bound is claimed; the growth is measured.

### The distance to a latitude strip

The strips do not use a box. `_edge_gap` compares the query with the nearest edge of the strip in a meridian plane: with `rho = fl(sqrt(x^2 + y^2))`
of both, it takes the squared length `X^2` of `(rho_edge - rho, z_edge - z)` and returns `max(0, X^2 (1 - 4e-6) - 1e-23)`. This needs one more
hypothesis, on the baseline only.

**A3.** `sin` and `cos` have relative errors of at most 3 units of `2^-52`. Every computed position is then within `p = 6.5 * 2^-52` of the point of
the unit sphere with its rounded latitude and longitude. (Measured: below 1 unit for the functions and for the distance.)

**Lemma 5 (strips).** Under A1 and A3 the value of `_edge_gap` does not exceed `c_j` for any event `j` of the strip.

*Proof.* The chord between two points of given latitudes is smallest when they share the meridian, and then grows with the difference of
latitudes. Latitudes are ordered in the same way before and after rounding. So the true chord from the query to `j` is at least the true chord
`D` from the query to the edge along a meridian. Each of the two points of the meridian plane is within `p + 2u` of its true place, hence
`X <= D + 2p + 4u`, and the chord between the computed positions of the query and `j` is at least `D - 2p >= X - E` with
`E = 4p + 4u = 28 * 2^-52 < 6.3e-15`. Now `X^2 - max(0, X - E)^2 <= 2 X E <= 3.99e-6 X^2 + E^2 / 3.99e-6 < 3.99e-6 X^2 + 9.95e-24`. The remaining
`1e-8 X^2 + 5e-26` is more than the rounding errors of the two computed squares, which are below `1e-15 X^2`. QED

## 6. The exhaustive reference

`scan_vectorised` evaluates steps 1 to 4 for every candidate that a filter in single precision does not reject. For a positive normal float with bits
`B`, `B / 2^23 - 127 <= log2(x)`, because `log2(1 + m) >= m` for `0 <= m <= 1`. The great-circle arc is at least the chord, so
`log2 eta >= log2 g + (d/2) log2 c + d log2 R`. The filter adds the bits of `g` and `d/2` times those of `c`, and rejects a candidate only if the sum exceeds
the value that corresponds to the current minimum by more than 2048 units. Conversions and the sum in single precision add less than 700 units for
`d <= 3`. Zero and subnormal values have no such bound and are always evaluated. The scan is itself compared with the plain double loop.
