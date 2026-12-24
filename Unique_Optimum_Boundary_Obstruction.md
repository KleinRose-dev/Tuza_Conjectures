# Boundary leakage with a unique optimal cover

## Exact model and a rational obstruction certificate

Fix an optimal fractional cover \(x\). Write \(A=\{e:x_e>0\}\), \(Z_0=E(G)\setminus A\), \(U=\{e:x_e=1\}\), \(R=G-U\), and \(r=\nu(R)\). Let \(\mathcal T_x\) be the triangles of total \(x\)-weight one, and let \(\mathcal B_x\) be those in \(\mathcal T_x\) meeting \(U\). All positive-weight dual triangles are in \(\mathcal T_x\). Every member of \(\mathcal B_x\) uses exactly one unit and two zero edges. The following constraints describe exactly the face of optimal fractional packings: take \(y_T\ge0\) on \(\mathcal T_x\), set the load at every \(e\in A\) to one and the load at every \(e\in Z_0\) to at most one. Necessity is complementary slackness. For sufficiency, summing \(x_e\) times these edge loads yields the primal objective, which is also \(\sum_T y_T\) by tightness of the allowed triangles.

Take binary variables \(h_T\) on all physical triangles of \(R\), with \(\sum_T h_T=r\) and at most one selected triangle at every physical edge. The number \(r\) must first be computed as the exact maximum of the same packing model without the cardinality equality. Let \(z_e=\sum_{T\ni e}h_T\) (zero on edges absent from \(R\)). For \(B\in\mathcal B_x\), let \(b_B\) be binary with \(b_B\ge z_e\) for every \(e\in E(B)\), and \(b_B\le\sum_{e\in E(B)}z_e\). Then \(b_B\) is exactly the blocking indicator, including when the two zero sides are both blocked. Set
\[
0\le w_B\le y_B,\qquad w_B\le b_B,\qquad w_B\ge y_B+b_B-1.
\]
Physical edge capacities imply \(y_B\le1\). The inequalities therefore impose \(w_B=b_By_B\). Minimizing \(\sum_B w_B\) is exactly the stated joint problem. Neither its packing constraints nor its objective counts resource copies.

For fixed \(P\) write \(c_T=1\) on blocked \(\mathcal B_x\)-triangles and zero elsewhere. An exact LP dual certificate for a lower bound on the best possible \(q_y(P)\) uses \(\lambda_e\in\mathbb R\) for \(e\in A\) and \(\mu_e\ge0\) for \(e\in Z_0\), with
\[
\sum_{e\in T\cap A}\lambda_e-\sum_{e\in T\cap Z_0}\mu_e\le c_T
\quad (T\in\mathcal T_x).
\]
Maximize \(\sum_{e\in A}\lambda_e-\sum_{e\in Z_0}\mu_e\). This is ordinary finite LP duality, since the primal optimum is finite and attained. A failed universal choice in a finite graph can be certified by a lower bound for every maximum \(P\), or by one structural argument valid for all \(P\). Strong LP duality here only concerns a fixed \(P\). There is no asserted interchange between the discrete packing choice and a dual maximization.

## The counterexample, with exact graph parameters

Let \(D\) be the graph of 19-bit strings, joined at Hamming distances at least 13. Write \(t=2^{19}=524288\). Its degree is \(d=43796\) and it has a perfect matching by complementation. It is triangle-free: three strings have sum of pairwise distances at most \(2\cdot19=38\), smaller than \(39\). Its independent sets have Hamming diameter at most 12. [Kleitman's diameter theorem](https://arxiv.org/abs/2411.08325) gives
\[
\alpha(D)\le \sum_{i=0}^6 {19\choose i}=43796.
\]
The bound is attained by the ball of radius six, though only the upper bound is used. Let \(F=D\square C_5\). Its vertices are \((v,i)\) for \(v\in V(D)\) and \(i\in\mathbb Z/5\mathbb Z\). Same-column cycle edges form \(t\) disjoint five-cycles; the set \(Z\) of between-column edges consists of five copies of \(E(D)\). The Cartesian product is triangle-free because a length-three walk cannot change both coordinates and return to its start on three distinct vertices unless all three changes are in one coordinate. Thus any triangle would be contained in a factor. Write \(p=|Z|=5td/2=57404293120\).

Orient the edges of each copy of \(D\) so that every vertex has outdegree \(d/2\). An explicit rule pairs the nonzero XOR masks of Hamming weight at least 13 in numerical order. For masks \(a,b\), their edges make disjoint four-cycles on \(v,v\oplus a,v\oplus a\oplus b,v\oplus b\), with \(v\) the smallest integer in the four-set. Orient in that cyclic order. At each vertex cyclically order its outgoing edges by the other endpoint, and for an outgoing \(z=uv\) from \(u\) let \(uw\) be its successor. This is distinct since \(d/2\ge2\).

Build \(G\) by taking the cone over \(F\) with hub \(h\), and for every oriented edge \(z=uv\in Z\) adding a private vertex \(a_z\) adjacent exactly to \(u,v,w\) as above. Distinct private vertices are nonadjacent and none is adjacent to \(h\). There are only cone triangles \(hxy\) on base edges \(xy\), and two pages \(a_zuv,a_zuw\) per private vertex. Indeed any private-vertex triangle must lie at its three listed neighbours, among which only \(uv,uw\) are present by triangle-freeness of \(F\). This is an explicit adjacency specification of a finite simple graph.

Let \(x\) put one half on every spoke, one on every \(a_zu\), and zero elsewhere. Its unit set is \(U=\{a_zu:z\in Z\}\); every unit has two pages. A fractional packing of equal value uses the originally indexed page \(a_zuv\) at weight one for each \(z\), and half on each cone triangle based on a column-cycle edge. The pages have distinct bases in \(Z\), the fractional cone packing uses no edge of \(Z\), and every spoke has load one. Hence \(x\) is optimal and \(\nu^*(G)=p+5t/2\).

Every triangle either uses an edge in \(Z\) or is a column-cycle cone triangle. There are at most \(p\) of the first type in a packing and at most two per column of the second type. Both bounds are attained simultaneously by choosing the indexed pages and two cone triangles per column. To cover the first family it suffices to buy \(Z\), and the second takes three spokes per column. Conversely the \(p\) indexed pages are edge-disjoint and their physical support is disjoint from the support of the column-cycle triangle family. The latter needs three per column, by the five-cycle vertex-cover number (each rim purchase can be replaced by either endpoint's spoke). Therefore
\[
\boxed{(\nu(G),\tau(G),\nu^*(G))=(p+2t,p+3t,p+5t/2)}.
\]
Numerically these are \((57405341696,57405865984,57405603840)\).

In \(R=G-U\), only the cone triangles remain. Its integral packing number is the matching number of \(F\), namely \(5t/2\): complementation gives a perfect matching in each layer. Its covering number is \(\tau_v(F)\), since a purchased base edge can be replaced by one endpoint's spoke. Consequently \(\sigma=\alpha(F)\le5\alpha(D)\le218980\). Every maximum packing corresponds to a perfect matching of \(F\), which uses at most \(2t\) column-cycle edges, so at least \(t/2\) edges of \(Z\). This is attained by taking the complement matching in layer zero and a perfect matching on the four remaining vertices of each column, a path of order four.

Every optimal dual complementary to \(x\) saturates each unit. Every unit page uses exactly one edge of \(Z\), and its total mass over all units is \(p=|Z|\). Thus every edge of \(Z\) has boundary load exactly one. No cross-column cone triangle has positive weight. The only edges on which an integral packing of \(R\) can block unit pages are its chosen base edges from \(Z\), and each unit page uses just one such edge. Hence for every optimal \(y\) and every maximum \(P\), \(q_y(P)\) is exactly the number of selected between-column edges. In particular
\[
\min_{P,y} q_y(P)=t/2=262144>218980+2\ge \sigma+2.
\]
Here \(p>\sigma\). Both parity versions of the leakage threshold fail jointly. Any number of disjoint copies amplifies the additive violation. The one-copy example is already triangle-connected: the masks of weights 19 and 18 generate all coordinates by XOR, so \(D\), \(F\), and the edge-intersection graph of the cone triangles are connected. Every private page shares a base with a cone triangle. Also, \(\nu^*(G)-\nu(G)=t/2\), so a large fractional gap does not prevent this failure.

The positive residual dual triangles, necessarily the column-cycle triangles at weight one half, share no physical edge with any positive page. The residual half weights are forced by the five cyclic spoke equations in each column. In the boundary support the conflicts come from a unit and an edge of \(Z\), since the other side on a private vertex occurs in only one triangle. Before omitting any zero-dual pages, these incidences are disjoint even cycles, one around each cyclic order of outgoing edges. Their line graphs are even cycles. Thus no mixed odd hole in the positive dual support witnesses the joint-selection failure. Physical triangles with dual weight zero are indispensable to the obstruction: every maximum residual packing uses at least \(t/2\) cross-column cone triangles of zero dual weight.

Finally, changing the **primal** optimum rescues this first graph. Put one on each edge of \(Z\), one half on each spoke and zero elsewhere. This has the same objective and is feasible. Now the new residual triangles are just the column-cycle cone triangles. The original fractional packing and any maximum packing on this residual give zero leakage. The first construction by itself only refutes universal joint selection for a fixed arbitrary optimum. The Euler-path modification below addresses the stronger quantifier.

## A self-contained arithmetic variant

In the same construction one can use 22-bit strings joined at distance at least 15. The triangle-free proof is \(3\cdot15>2\cdot22\), and the degree \(280600\) is even. Here is a direct certificate avoiding any diameter theorem. Put
\[
K_j(i)=\sum_a(-1)^a{ i\choose a}{22-i\choose j-a},\quad
F(i)=151437+\sum_{j=1}^{22}b_jK_j(i),
\]
with \(b_j\) as below and other coefficients zero. Pairing indices in the table means assigning the stated value to each index.

| Indices \(j\) | \(b_j\) |
|---|---:|
| 3, 20 | 16473 |
| 4, 19 | 22185 |
| 6, 17 | 20416 |
| 7, 16 | 15741 |
| 8, 15 | 1157 |
| 9, 14 | 28704 |
| 11, 12 | 17985 |

The integer certificate gives \(F(i)\le0\) for every \(1\le i\le14\), and \(F(0)/151437=127008768/353\). For every set \(I\) of strings,
\[
\sum_{x,y\in I}K_j(d(x,y))
=\sum_{\substack{S\subseteq[22]\\ |S|=j}}
\left(\sum_{x\in I}(-1)^{\sum_{a\in S}x_a}\right)^2\ge0.
\]
If \(I\) is independent, the off-diagonal terms in the analogous sum with \(F\) are nonpositive. The constant 151437 term and the nonnegative coefficients therefore give \(151437|I|^2\le F(0)|I|\). In particular \(5\alpha(D)\le1798990<2097152-2=t/2-2\), where the first bound uses the integer floor of \(127008768/353\). All other packing, cover and fractional witnesses above are word for word valid. With \(p=2942304256000\), the exact graph parameters are \((2942312644608,2942316838912,2942314741760)\). No computational search or unchecked numerical optimization is needed to validate the counterexample; the small coefficient table can be checked by integer arithmetic. The table was originally found by exact LP and is verified by the checker.

## Stronger obstruction with a unique optimal primal

Keep the cone over \(D\square C_5\) with the same \(D\) in either dimension. Replace the private vertices above by the following construction. In each of the five layers, \(D\) is connected and even regular. In both dimensions the all-ones mask and the mask with one bit removed are allowed; their XOR generates that bit, proving connectedness. List each layer's \(N=td/2\) edges \(z_0,\ldots,z_{N-1}\) along an Euler circuit, and use this ordering as a path, without the final wraparound pair. For decisiveness the circuit can be obtained by Hierholzer's algorithm starting at zero, always choosing the least unused next vertex. At each consecutive pair \(z_j=uv,z_{j+1}=uw\), add one private vertex adjacent to \(u,v,w\) and declare its side to \(u\) the unit. The other two sides each lie in exactly one triangle, and the two pages use bases \(z_j,z_{j+1}\). Write now \(p=5N-5=|Z|-5\). The triangles are again exactly the cone triangles and listed pages.

Put one on the units and half on the spokes. The optimality and uniqueness certificate assigns half to the five internal cone triangles in each column. At the unit for step \(j\), assign \((N-1-j)/N\) to the page on \(z_j\) and \((j+1)/N\) to the page on \(z_{j+1}\). Each unit load is one. Every \(z\) has page load \((N-1)/N<1\), and every nonunit edge at a private vertex has load strictly below one. The internal base edges have load one half, and spokes have load one. This feasible dual equals the stated primal value. Complementary slackness forces every optimal primal to vanish on all the edges with load strictly below one. All pages get positive weight and therefore force their unit to equal one. All internal cone triangles have positive weight and force the spoke equations on each odd column cycle, which uniquely fix each spoke to one half. This proves uniqueness of the entire primal vector.

For every compatible optimum dual, the total boundary mass is \(p\), concentrated on the \(5N\) different base resources with at most one unit per base. Thus the sum of the deficits of their boundary loads below one is five. Every maximum residual packing uses at least \(t/2\) such edges, so its leakage is at least \(t/2-5\). This bound is attained. Partition the columns into complement pairs and assign each pair a layer, using all five layers. In its assigned layer take the cross edge joining that pair, and in both columns take the perfect matching of the remaining four-vertex path. This gives a perfect matching of \(F\) using \(t/2\) cross edges. In each layer designate one selected cross edge \(z_i\). Assign each unit to the left base in its path for \(j<i\) and to the right base for \(j\ge i\). All cross edges except \(z_i\) then carry exactly one page, and half on each internal cone triangle gives an optimum dual. The lost boundary load on the selected edges is exactly five. Since \(\sigma\le5\alpha(D)\), in either dimension \(t/2-5>\sigma+2\). Thus **even exact optimization over all three choices \(x,P,y\) cannot make the leakage threshold universal**.

The exact graph parameters in this stronger construction are
\[
\boxed{(\nu,\tau,\nu^*)=(p+5+2t,\ p+3t+2,\ p+5t/2)}.
\]
For the integral packing upper bound, at most \(p+5\) triangles can use \(Z\), and at most \(2t\) others pack. To attain both, designate one complement cross edge in each layer with all ten endpoint columns distinct. Assign units to all other cross edges by the path operation just used, take the five cone triangles based on the designated edges, and take two internal cone triangles in every column. In each endpoint column, the internal matching of the four-vertex path avoids the selected spoke. All these purchases use one physical packing.

For the minimum cover, replace any purchased private side other than a unit by the base of its sole page, without increasing cost. In a layer, suppose the set of unbought cross edges is \(W\). Every unit incident to \(W\) along the path must be bought for its corresponding page. If \(W\) is proper, this costs at least \(|W|\): fix a missing path vertex and map each vertex of \(W\) to its distinct path edge on the way toward that vertex. Hence buying bases and units costs at least \(N\) in this layer. If the entire layer is unbought, the cost is \(N-1\) units and its cone triangles require at least \(t-\alpha(D)\) spokes in the layer. If at most three layers are completely unbought, the total base-and-unit expense is at least \(5N-3=p+2\), and the internal wheels independently cost at least \(3t\) on other resources. If at least four layers are completely unbought, the base-and-unit expense is at least \(p\), and the cost for spokes is at least \(4(t-\alpha(D))>3t+2\). For equality, choose three layers forming a vertex cover of \(C_5\). Buy all their units and spokes, along with every cross edge in the other two layers. This costs \(p+3t+2\) and covers every cone triangle and page. The fractional value was certified by the explicit dual and unique primal above.

For 19 bits the new triple is \((57405341696,57405865981,57405603835)\) and the joint leakage is \(262139\). For the self-contained 22-bit variant it is \((2942312644608,2942316838909,2942314741755)\) and the joint leakage is \(2097147\). The unique-primal example still satisfies Tuza. In fact the cruder purchase of all its units plus a minimum integral residual cover is within the budget, since \(\tau(R)\le5t\) and \(p\) exceeds \(t\). The counterexample invalidates the sufficient *leakage test* itself. It does not refute a claim restricted to graphs for which that actual unit purchase exceeds \(2\nu(G)\), in particular to edge-minimal strict graphs.
