# Pykumu - https://github.com/sailuh/pykumu
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Plots for causal analysis results (graph and Markov check histogram)."""

import base64
import os
import random

# colorBlindness::Blue2DarkRed12Steps (from R/palette.R in jianhong/colorBlindness)
BLUE2DARKRED12STEPS = [
    "#290AD8", "#264DFF", "#3FA0FF", "#72D9FF", "#AAF7FF", "#E0FFFF",
    "#FFFFBF", "#FFE099", "#FFAD72", "#F76D5E", "#D82632", "#A50021",
]


def color_nodes(nodes, node_colors=None, prefix_colors=None, default=2):
    """Set each node's color from the config, using the palette above.

    :param nodes: DataFrame with a ``node`` column.
    :param node_colors: Dict of variable name to palette index (0-11). The
        variable's ``2`` copy gets the same color.
    :param prefix_colors: Dict of name prefix (e.g. ``b_``) to palette index.
    :param default: Palette index for nodes not listed.
    :returns: Copy of ``nodes`` with a ``color`` column.
    """
    nodes = nodes.copy()
    nodes["color"] = BLUE2DARKRED12STEPS[default]
    for name, i in (node_colors or {}).items():
        nodes.loc[nodes["node"].isin([name, name + "2"]), "color"] = BLUE2DARKRED12STEPS[i]
    for prefix, i in (prefix_colors or {}).items():
        nodes.loc[nodes["node"].str.startswith(prefix), "color"] = BLUE2DARKRED12STEPS[i]
    return nodes


def vis_igraph(nodes, edges, output_path, seed=1, show=True):
    """Draw a causal graph as an interactive HTML page (like R's ``visIgraph``).

    :param nodes: DataFrame with columns ``node`` and ``color``.
    :param edges: DataFrame with columns ``from``, ``to``, ``color`` and ``weight``.
    :param output_path: Where to save the HTML file.
    :param seed: Random seed for the layout.
    :param show: If True, also display the graph in the notebook.
    :returns: ``output_path``.
    """
    import igraph as ig
    from pyvis.network import Network

    names = list(nodes["node"])
    idx = {n: i for i, n in enumerate(names)}
    pairs = [(idx[f], idx[t]) for f, t in zip(edges["from"], edges["to"])
             if f in idx and t in idx]

    g = ig.Graph(n=len(names), edges=pairs, directed=True)
    random.seed(seed)
    ig.set_random_number_generator(random)
    coords = g.layout_fruchterman_reingold(niter=500).coords
    pos = {names[i]: (x * 200, -y * 200) for i, (x, y) in enumerate(coords)}

    net = Network(height="700px", width="100%", directed=True, notebook=True,
                  cdn_resources="in_line")
    for _, r in nodes.iterrows():
        x, y = pos[r["node"]]
        net.add_node(r["node"], label=r["node"], color=r["color"], title=r["node"],
                     size=40, x=x, y=y, physics=False)
    for f, t, color, weight in zip(edges["from"], edges["to"], edges["color"], edges["weight"]):
        net.add_edge(f, t, color=color, title=f"p={weight:.3f}", arrows="to")
    net.set_options('{"physics": {"enabled": false}, '
                    '"interaction": {"navigationButtons": true, "keyboard": true, "hover": true}, '
                    '"edges": {"smooth": false, "arrowStrikethrough": false}}')

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    html = net.generate_html()
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    if show:
        from IPython.display import HTML, display
        encoded = base64.b64encode(html.encode()).decode()
        display(HTML(f'<iframe src="data:text/html;base64,{encoded}" '
                     f'width="100%" height="700" frameborder="0"></iframe>'))
    return output_path


def plot_markov_pvalues(mc, output_path=None, bins=10):
    """Plot the Markov check p-values as a histogram, like Tetrad's Markov checker.

    :param mc: Result of ``api.graph.markov_check``.
    :param output_path: Optional path to save the figure.
    :param bins: Number of bars between 0 and 1.
    :returns: The matplotlib Figure.
    """
    import matplotlib.pyplot as plt

    p = mc["results"]["p_value"]
    s = mc["summary"]

    fig = plt.figure(figsize=(6, 4))
    plt.hist(p, bins=bins, range=(0, 1), color="#6FA8DC", edgecolor="white")
    plt.title("Uniformity of p-values under H0")
    plt.xlabel("p-value")
    plt.ylabel("number of tests")
    fig.text(0.99, 0.01,
             f"tests = {s['num_tests_independent']:.0f}   "
             f"fraction dependent = {s['fraction_dependent_independent']:.4f}   "
             f"AD p = {s['ad_p_independent']:.4f}   KS p = {s['ks_p_independent']:.4f}",
             ha="right", fontsize=8)
    plt.tight_layout()
    if output_path:
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        fig.savefig(output_path, dpi=150)
    return fig
